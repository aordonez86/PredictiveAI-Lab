"""Illustrative review economics with independent threshold calibration."""
import numpy as np


def policy(prob,low,high):
    # 0 accept, 1 reject, 2 manual review
    return np.where(prob<low,0,np.where(prob>=high,1,2))


def cost(prob,labels,low,high,fn_cost,fp_cost,review_cost):
    action=policy(prob,low,high)
    fn=int(np.sum((action==0)&labels));fp=int(np.sum((action==1)&~labels))
    review=int(np.sum(action==2))
    return {"false_accepts":fn,"false_rejects":fp,"reviews":review,
            "total_cop":fn*fn_cost+fp*fp_cost+review*review_cost,
            "mean_cop":(fn*fn_cost+fp*fp_cost+review*review_cost)/len(labels)}


def weighted_cost(prob,labels,low,high,fn_cost,fp_cost,review_cost,prevalence):
    action=policy(prob,low,high)
    if not labels.any() or labels.all() or not 0<prevalence<1:
        raise ValueError("Both classes and a valid prevalence required")
    fn=np.mean(action[labels]==0);fp=np.mean(action[~labels]==1)
    review=prevalence*np.mean(action[labels]==2)+(1-prevalence)*np.mean(action[~labels]==2)
    total=prevalence*fn*fn_cost+(1-prevalence)*fp*fp_cost+review*review_cost
    return {"expected_cop_per_item":float(total),"review_fraction":float(review),
            "false_negative_rate":float(fn),"false_positive_rate":float(fp)}


def evaluate_costs(cal_prob,cal_labels,test_prob,test_labels):
    output=[]
    grid=np.linspace(0,1,21)
    for fn_cost,fp_cost,review_cost in ((20000,5000,2000),(50000,5000,2000),(20000,5000,5000)):
        candidates=[(float(a),float(b)) for a in grid for b in grid if a<=b]
        low,high=min(candidates,key=lambda ab:cost(cal_prob,cal_labels,*ab,fn_cost,fp_cost,review_cost)["total_cop"])
        binary=min(grid,key=lambda t:cost(cal_prob,cal_labels,t,t,fn_cost,fp_cost,review_cost)["total_cop"])
        # The review-all candidate is always feasible for finite logistic probabilities.
        guarded=[ab for ab in candidates if all(weighted_cost(cal_prob,cal_labels,*ab,fn_cost,fp_cost,review_cost,.05)[k]<=.05 for k in ("false_negative_rate","false_positive_rate"))]
        if not guarded:
            raise ValueError("No calibration-feasible quality policy")
        gl,gh=min(guarded,key=lambda ab:cost(cal_prob,cal_labels,*ab,fn_cost,fp_cost,review_cost)["total_cop"])
        sensitivity=[]
        for p in (.02,.05,.10):
            ab=min(candidates,key=lambda ab:weighted_cost(cal_prob,cal_labels,*ab,fn_cost,fp_cost,review_cost,p)["expected_cop_per_item"])
            gab=min(guarded,key=lambda ab:weighted_cost(cal_prob,cal_labels,*ab,fn_cost,fp_cost,review_cost,p)["expected_cop_per_item"])
            sensitivity.append({"prevalence":p,"low":ab[0],"high":ab[1],**weighted_cost(test_prob,test_labels,*ab,fn_cost,fp_cost,review_cost,p),
                                "guarded":{"low":gab[0],"high":gab[1],**weighted_cost(test_prob,test_labels,*gab,fn_cost,fp_cost,review_cost,p)}})
        output.append({"prevalence_sensitivity":sensitivity,"quality_policy":cost(test_prob,test_labels,gl,gh,fn_cost,fp_cost,review_cost),
                       "quality_thresholds":[gl,gh],"calibration_error_limit":.05,"fn_cost":fn_cost,"fp_cost":fp_cost,"review_cost":review_cost,"low":low,"high":high,
                       "binary_threshold":float(binary),"test_n":len(test_labels),
                       "review_policy":cost(test_prob,test_labels,low,high,fn_cost,fp_cost,review_cost),
                       "binary_policy":cost(test_prob,test_labels,binary,binary,fn_cost,fp_cost,review_cost),
                       "all_manual_cop":len(test_labels)*review_cost})
    return output
