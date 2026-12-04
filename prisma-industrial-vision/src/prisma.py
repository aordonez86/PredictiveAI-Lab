"""Reproducible offline stitch inspection benchmark."""
from __future__ import annotations

import argparse
import collections
import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, sobel
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT=Path(__file__).resolve().parents[1]
SIZE=112
MD5="4a72707e58069a793ebd85287c4e81e9"
CLASSES={0,1,2,3,4,5,7,10}


def decode(raw,mask_raw,cls):
    with Image.open(io.BytesIO(raw)) as im, Image.open(io.BytesIO(mask_raw)) as mask:
        if im.size!=mask.size:
            raise ValueError("Image/mask dimensions differ")
        original=np.asarray(mask.convert("L"))
        if set(np.unique(original)) - {0,cls}:
            raise ValueError("Unexpected mask labels")
        if bool(original.any()) != bool(cls):
            raise ValueError("Label/mask inconsistency")
        rgb=np.asarray(im.convert("RGB").resize((SIZE,SIZE),Image.Resampling.BILINEAR))/255.
        target=np.asarray(mask.convert("L").resize((SIZE,SIZE),Image.Resampling.NEAREST))>0
        return rgb,target


def dhash(raw):
    with Image.open(io.BytesIO(raw)) as im:
        a=np.asarray(im.convert("L").resize((9,8),Image.Resampling.BILINEAR))
    return np.packbits(a[:,1:]>a[:,:-1]).tobytes().hex()


def audit(z):
    """Audit every official split record; exclude collisions across partitions."""
    paths={}
    for name in z.namelist():
        if "/image/" in name and name.lower().endswith((".jpg",".png")):
            key=Path(name).stem
            if key in paths:
                raise ValueError("Duplicate image ID")
            paths[key]=name
    manifest=[]
    failures=[]
    for split in ("train","val","test"):
        for key in z.read(f"splits/{split}.txt").decode().splitlines():
            name=paths[key]
            cls=int(name.split("/")[2].split(".")[0])
            if cls not in CLASSES:
                raise ValueError("Unknown class")
            mask=name.replace("/image/","/mask/").rsplit(".",1)[0]+".png"
            try:
                raw,mr=z.read(name),z.read(mask)
                _,target=decode(raw,mr,cls)
                if cls and not target.any():
                    failures.append({"id":key,"reason":"defect lost at 112px"})
                    continue
                manifest.append({"id":key,"split":split,"image":name,"mask":mask,"class":cls,
                                 "fabric":name.split("/")[1],"sha256":hashlib.sha256(raw).hexdigest(),
                                 "mask_sha256":hashlib.sha256(mr).hexdigest(),"dhash":dhash(raw)})
            except (ValueError,OSError,KeyError) as e:
                failures.append({"id":key,"reason":str(e)})
    if len({m["id"] for m in manifest})!=len(manifest):
        raise ValueError("Split IDs overlap")
    collisions=set()
    for field in ("sha256","dhash"):
        groups=collections.defaultdict(list)
        for m in manifest: groups[m[field]].append(m)
        for group in groups.values():
            if len({m["split"] for m in group})>1:
                collisions.update(m["id"] for m in group)
    kept=[m for m in manifest if m["id"] not in collisions]
    return kept,{"archive_images":len(paths),"decoded":len(manifest),"excluded_invalid":failures,
                 "cross_split_hash_excluded":len(collisions),
                 "counts":dict(collections.Counter(m["split"] for m in kept)),
                 "class_counts":{s:dict(collections.Counter(str(m["class"]) for m in kept if m["split"]==s)) for s in ("train","val","test")}}


def features(rgb):
    gray=rgb.mean(axis=2)
    smooth=gaussian_filter(gray,2)
    residual=np.abs(gray-smooth)
    local=np.sqrt(np.maximum(0,gaussian_filter(gray**2,3)-gaussian_filter(gray,3)**2))
    gradient=np.hypot(sobel(gray,axis=0),sobel(gray,axis=1))/8
    return np.stack([gray,residual,local,gradient, rgb.max(axis=2)-rgb.min(axis=2),
                     np.abs(gray-gaussian_filter(gray,6))],axis=-1)


def confusion(target,pred):
    return np.array([np.sum(target&pred),np.sum(~target&pred),np.sum(target&~pred),np.sum(~target&~pred)],dtype=np.int64)


def dice(c):
    tp,fp,fn,_=c
    return float(2*tp/(2*tp+fp+fn)) if 2*tp+fp+fn else 1.


def image_score(score):
    return float(np.quantile(score,.99))


def load(z,m):
    return decode(z.read(m["image"]),z.read(m["mask"]),m["class"])


def benchmark(z,manifest):
    rng=np.random.default_rng(123)
    x,y=[],[]
    for m in manifest:
        if m["split"]!="train":continue
        rgb,target=load(z,m)
        f=features(rgb).reshape(-1,6);t=target.ravel()
        for label in (False,True):
            indices=np.flatnonzero(t==label)
            if len(indices):
                selected=rng.choice(indices,min(100,len(indices)),replace=False)
                x.append(f[selected]);y.append(t[selected])
    model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=200,random_state=123))
    model.fit(np.concatenate(x),np.concatenate(y))
    def scores(rgb):
        f=features(rgb)
        return {"residual":f[:,:,1],"logistic":model.predict_proba(f.reshape(-1,6))[:,1].reshape(SIZE,SIZE)}
    thresholds={"residual":np.linspace(.01,.25,25),"logistic":np.linspace(.05,.95,19)}
    validation={k:np.zeros((len(v),4),dtype=np.int64) for k,v in thresholds.items()}
    for m in manifest:
        if m["split"]!="val":continue
        rgb,target=load(z,m)
        for name,score in scores(rgb).items():
            for i,t in enumerate(thresholds[name]):validation[name][i]+=confusion(target,score>=t)
    chosen={k:float(thresholds[k][max(range(len(v)),key=lambda i:dice(v[i]))]) for k,v in validation.items()}
    totals={k:np.zeros(4,dtype=np.int64) for k in chosen}
    defects={k:[] for k in chosen};image_scores={k:[] for k in chosen}
    labels=[];per_fabric={k:collections.defaultdict(list) for k in chosen}
    for m in manifest:
        if m["split"]!="test": continue
        rgb,target=load(z,m); labels.append(bool(m["class"]))
        for name,score in scores(rgb).items():
            c=confusion(target,score>=chosen[name]);totals[name]+=c
            if m["class"]:
                defects[name].append(dice(c));per_fabric[name][m["fabric"]].append(dice(c))
            image_scores[name].append(image_score(score))
    return {k:{"threshold":chosen[k],"pixel_confusion_tp_fp_fn_tn":totals[k].tolist(),
               "pixel_dice":dice(totals[k]),"defect_image_mean_dice":float(np.mean(defects[k])),
               "image_auroc":float(roc_auc_score(labels,image_scores[k])),
               "image_ap":float(average_precision_score(labels,image_scores[k])),
               "per_fabric_defect_dice":{f:{"n":len(v),"dice":float(np.mean(v))} for f,v in per_fabric[k].items()}}
            for k in chosen}


def enrich(report):
    counts=report["audit"]["class_counts"]["test"]
    report["test_defect_prevalence"]=1-counts.get("0",0)/report["audit"]["counts"]["test"]
    for m in report["models"].values():
        tp,fp,fn,_=m["pixel_confusion_tp_fp_fn_tn"]
        m["pixel_iou"]=tp/(tp+fp+fn) if tp+fp+fn else 1.
        m["pixel_precision"]=tp/(tp+fp) if tp+fp else None
        m["pixel_recall"]=tp/(tp+fn) if tp+fn else None
    return report


def main():
    p=argparse.ArgumentParser()
    p.add_argument("archive",type=Path)
    p.add_argument("--manifest",type=Path,default=ROOT/"manifest.json")
    args=p.parse_args()
    h=hashlib.md5()
    with args.archive.open("rb") as file:
        for chunk in iter(lambda:file.read(1024*1024),b""):h.update(chunk)
    if h.hexdigest()!=MD5:raise ValueError("Archive checksum mismatch")
    with zipfile.ZipFile(args.archive) as z:
        manifest,quality=audit(z)
        args.manifest.write_text(json.dumps(manifest,indent=2))
        print("Audit",quality,flush=True)
        result=benchmark(z,manifest)
    report={"source":"StitchingNet-Seg v5","archive_md5":MD5,"size":SIZE,"audit":quality,"models":result}
    report=enrich(report)
    (ROOT/"public/report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":main()
