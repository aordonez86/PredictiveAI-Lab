"""Image-level reliability and descriptive image-bootstrap intervals."""
import numpy as np
from sklearn.metrics import roc_auc_score


def calibration_summary(prob,labels,seed=123,resamples=500):
    prob=np.asarray(prob,dtype=float);labels=np.asarray(labels,dtype=bool)
    if prob.shape!=labels.shape or prob.ndim!=1 or not labels.any() or labels.all() or not np.isfinite(prob).all() or (prob<0).any() or (prob>1).any():
        raise ValueError("Expected matching probabilities and both classes")
    if resamples<1:
        raise ValueError("Positive resample count required")
    bins=[]
    for lo,hi in zip(np.linspace(0,1,11)[:-1],np.linspace(0,1,11)[1:]):
        idx=(prob>=lo)&((prob<hi) if hi<1 else (prob<=hi))
        if idx.any():
            bins.append({"lower":float(lo),"upper":float(hi),"n":int(idx.sum()),
                         "mean_probability":float(prob[idx].mean()),"observed_fraction":float(labels[idx].mean())})
    rng=np.random.default_rng(seed);auc=[];brier=[]
    positives=np.flatnonzero(labels);negatives=np.flatnonzero(~labels)
    for _ in range(resamples):
        idx=np.r_[rng.choice(positives,len(positives)),rng.choice(negatives,len(negatives))]
        y=labels[idx];p=prob[idx]
        auc.append(roc_auc_score(y,p))
        brier.append(np.mean((p-y)**2))
    return {"image_bootstrap_resamples":resamples,"calibrated_auc":float(roc_auc_score(labels,prob)),
            "auc_interval":[float(x) for x in np.quantile(auc,[.025,.975])],
            "brier_interval":[float(x) for x in np.quantile(brier,[.025,.975])],
            "reliability_bins":bins}
