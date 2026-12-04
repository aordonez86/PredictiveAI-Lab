"""Spatial segmentation and nominal-only patch anomaly benchmark."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import zipfile
from pathlib import Path

import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.linear_model import LogisticRegression

from prisma import ROOT, SIZE, MD5, load, confusion, dice, image_score, audit

SEED=123
EPOCHS=3
BATCH=32
GRID=14


class UNet(nn.Module):
    def __init__(self):
        super().__init__()
        def block(a,b):
            return nn.Sequential(nn.Conv2d(a,b,3,padding=1),nn.ReLU(),
                                 nn.Conv2d(b,b,3,padding=1),nn.ReLU())
        self.e1=block(3,8)
        self.e2=block(8,16)
        self.bridge=nn.Sequential(block(16,24),nn.Dropout2d(.2))
        self.d2=block(40,16)
        self.d1=block(24,8)
        self.out=nn.Conv2d(8,1,1)

    def forward(self,x):
        a=self.e1(x)
        b=self.e2(F.max_pool2d(a,2))
        c=self.bridge(F.max_pool2d(b,2))
        d=self.d2(torch.cat([F.interpolate(c,size=b.shape[-2:],mode="bilinear",align_corners=False),b],1))
        e=self.d1(torch.cat([F.interpolate(d,size=a.shape[-2:],mode="bilinear",align_corners=False),a],1))
        return self.out(e)


def loss(logits,target):
    p=logits.sigmoid()
    overlap=(2*(p*target).sum()+1)/(p.sum()+target.sum()+1)
    return F.binary_cross_entropy_with_logits(logits,target,pos_weight=torch.tensor(8.,device=logits.device))+1-overlap


def arrays(z,manifest,split):
    rows=[m for m in manifest if m["split"]==split]
    x=np.empty((len(rows),3,SIZE,SIZE),dtype=np.uint8)
    y=np.empty((len(rows),1,SIZE,SIZE),dtype=np.uint8)
    for i,m in enumerate(rows):
        rgb,target=load(z,m)
        x[i]=np.round(rgb.transpose(2,0,1)*255).astype(np.uint8)
        y[i,0]=target
    return x,y,rows


def batches(x,y,indices):
    for start in range(0,len(indices),BATCH):
        idx=indices[start:start+BATCH]
        yield torch.from_numpy(x[idx]).float()/255,torch.from_numpy(y[idx]).float()


def choose_threshold(scores,targets):
    candidates=np.linspace(.05,.95,19)
    return float(max(candidates,key=lambda t:dice(confusion(targets,scores>=t))))


def evaluate(scores,targets,rows,threshold):
    labels=np.array([bool(m["class"]) for m in rows])
    rank=np.array([image_score(s) for s in scores])
    c=confusion(targets,scores>=threshold)
    tp,fp,fn,_=c
    defect=[dice(confusion(t,s>=threshold)) for t,s,label in zip(targets,scores,labels,strict=True) if label]
    return {"threshold":threshold,"pixel_dice":dice(c),"pixel_iou":float(tp/(tp+fp+fn)),
            "defect_image_mean_dice":float(np.mean(defect)),
            "image_auroc":float(roc_auc_score(labels,rank)),"image_ap":float(average_precision_score(labels,rank)),
            "confusion":c.tolist()}


@torch.no_grad()
def predict(model,x,passes=1):
    model.eval()
    if passes>1:
        for layer in model.modules():
            if isinstance(layer,nn.Dropout2d):layer.train()
    mean,variance=[],[]
    for start in range(0,len(x),BATCH):
        inp=torch.from_numpy(x[start:start+BATCH]).float()/255
        p=torch.stack([model(inp).sigmoid()[:,0] for _ in range(passes)])
        mean.append(p.mean(0).numpy())
        variance.append(p.var(0,unbiased=False).numpy())
    model.eval()
    return np.concatenate(mean),np.concatenate(variance)


def patch_features(x):
    a=x.astype(np.float32)/255
    a=a.reshape(3,GRID,SIZE//GRID,GRID,SIZE//GRID)
    mean=a.mean(axis=(2,4))
    std=a.std(axis=(2,4))
    return np.concatenate([mean,std],axis=0).transpose(1,2,0).reshape(-1,6)


def patch_fit(x,rows):
    rng=np.random.default_rng(SEED)
    bank=np.concatenate([patch_features(im) for im,r in zip(x,rows,strict=True) if r["class"]==0])
    bank=bank[rng.choice(len(bank),min(4000,len(bank)),replace=False)]
    center=bank.mean(0);scale=np.maximum(bank.std(0),1e-6)
    return cKDTree((bank-center)/scale),center,scale


def patch_predict(x,fit):
    tree,center,scale=fit
    result=[]
    for im in x:
        d=tree.query((patch_features(im)-center)/scale,k=1)[0].reshape(GRID,GRID)
        # Bounded anomaly score, not a probability.
        result.append(np.repeat(np.repeat(d/(1+d),SIZE//GRID,0),SIZE//GRID,1))
    return np.array(result,dtype=np.float32)


def run(archive,manifest_path):
    torch.manual_seed(SEED);torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    rng=np.random.default_rng(SEED)
    with zipfile.ZipFile(archive) as z:
        if manifest_path.exists():
            manifest=json.loads(manifest_path.read_text())
        else:
            manifest,_=audit(z)
            manifest_path.write_text(json.dumps(manifest))
        train_x,train_y,train_rows=arrays(z,manifest,"train")
        val_x,val_y,val_rows=arrays(z,manifest,"val")
        test_x,test_y,test_rows=arrays(z,manifest,"test")
    # Freeze a disjoint calibration subset before fitting. No test tuning.
    perm=rng.permutation(len(val_x));v_idx,c_idx=perm[:len(perm)//2],perm[len(perm)//2:]
    model=UNet();optimizer=torch.optim.Adam(model.parameters(),lr=.002)
    history=[];best=None;best_loss=float("inf")
    started=time.perf_counter()
    for epoch in range(EPOCHS):
        model.train(); losses=[]
        for x,y in batches(train_x,train_y,rng.permutation(len(train_x))):
            optimizer.zero_grad();l=loss(model(x),y);l.backward();optimizer.step();losses.append(float(l.detach()))
        model.eval();vl=[]
        with torch.no_grad():
            for x,y in batches(val_x,val_y,v_idx):vl.append(float(loss(model(x),y)))
        metric=float(np.mean(vl));history.append({"epoch":epoch+1,"train_loss":float(np.mean(losses)),"validation_loss":metric})
        if metric<best_loss:
            best_loss=metric;best={k:v.clone() for k,v in model.state_dict().items()}
        print(history[-1],flush=True)
    model.load_state_dict(best)
    print("Training seconds",time.perf_counter()-started,flush=True)
    val_score,_=predict(model,val_x[v_idx])
    test_score,_=predict(model,test_x)
    target=test_y[:,0].astype(bool)
    t=choose_threshold(val_score,val_y[v_idx,0].astype(bool))
    result={"unet":evaluate(test_score,target,test_rows,t)}
    fit=patch_fit(train_x,train_rows)
    pv=patch_predict(val_x[v_idx],fit);pt=patch_predict(test_x,fit)
    result["patch_knn"]=evaluate(pt,target,test_rows,choose_threshold(pv,val_y[v_idx,0].astype(bool)))
    print("Phase 2",result,flush=True)
    # Calibration on held-apart validation images, then fixed test evaluation.
    cal_score,_=predict(model,val_x[c_idx])
    cal_rank=np.array([image_score(s) for s in cal_score])
    cal_labels=np.array([bool(val_rows[i]["class"]) for i in c_idx])
    calibrator=LogisticRegression().fit(cal_rank[:,None],cal_labels)
    test_labels=np.array([bool(m["class"]) for m in test_rows])
    test_rank=np.array([image_score(s) for s in test_score])
    cp=calibrator.predict_proba(cal_rank[:,None])[:,1]
    tp=calibrator.predict_proba(test_rank[:,None])[:,1]
    # A fixed, seeded test subset for robustness and MC dropout; no selection by outcomes.
    subset=rng.choice(len(test_x),256,replace=False)
    base=test_x[subset];subrows=[test_rows[i] for i in subset];subtarget=target[subset]
    stress={}
    for name,modified in (("clean",base),("dark",np.round(base*.65).astype(np.uint8)),
                          ("blur",np.round(gaussian_filter(base.astype(np.float32),sigma=(0,0,1.5,1.5))).astype(np.uint8))):
        s,_=predict(model,modified)
        stress[name]=evaluate(s,subtarget,subrows,t)
    torch.manual_seed(SEED)
    mc,var=predict(model,base,passes=5)
    unc=var.mean(axis=(1,2))
    err=np.array([1-dice(confusion(y,s>=t)) for y,s in zip(subtarget,mc,strict=True)])
    order=np.argsort(unc)
    risk=[{"coverage":f,"mean_dice_loss":float(err[order[:max(1,round(f*len(order)))]].mean())} for f in (.25,.5,.75,1.)]
    phase3={"calibration_n":len(c_idx),"test_n":len(test_labels),"brier":float(np.mean((tp-test_labels)**2)),
            "prevalence_baseline_brier":float(np.mean((cal_labels.mean()-test_labels)**2)),
            "stress_n":len(subset),"stress":stress,"mc_passes":5,"risk_coverage":risk}
    # Publish aggregated outputs only. Individual scores remain local, no source images/weights.
    from calibration import calibration_summary
    phase3["calibration_summary"]=calibration_summary(tp,test_labels)
    from economics import evaluate_costs
    np.savez_compressed(ROOT/"local_scores.npz",cal_prob=cp,cal_labels=cal_labels,test_prob=tp,test_labels=test_labels)
    phase4=evaluate_costs(cp,cal_labels,tp,test_labels)
    return {"source":"StitchingNet-Seg v5","resolution":SIZE,"train_n":len(train_x),
            "validation_n":len(v_idx),"calibration_n":len(c_idx),"test_n":len(test_x),
            "epochs":history,"models":result,"uncertainty":phase3,"economics":phase4}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("archive",type=Path)
    parser.add_argument("--manifest",type=Path,default=ROOT/"manifest.json")
    args=parser.parse_args()
    h=hashlib.md5()
    with args.archive.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    if h.hexdigest()!=MD5:raise ValueError("Archive checksum mismatch")
    r=run(args.archive,args.manifest)
    (ROOT/"public/advanced.json").write_text(json.dumps(r,indent=2)+"\n")
    print(json.dumps(r,indent=2))
