"""Synthetic mean-variance selection and exact classical reference."""
import numpy as np

def instance(n,seed):
    if not 2<=n<=16: raise ValueError("Supported size: 2–16")
    rng=np.random.default_rng(seed)
    factor=rng.normal(0,.08,(n,3))
    cov=factor@factor.T+np.diag(rng.uniform(.01,.04,n))
    mu=rng.uniform(.03,.18,n)
    return mu,cov,n//2

def validate(mu,cov,k):
    mu=np.asarray(mu,float);cov=np.asarray(cov,float)
    n=mu.size
    if mu.ndim!=1 or not 2<=n<=16 or cov.shape!=(n,n) or type(k) is not int or not 1<=k<n or not np.isfinite(mu).all() or not np.isfinite(cov).all():
        raise ValueError("Invalid portfolio")
    if not np.allclose(cov,cov.T,rtol=0,atol=1e-12) or np.linalg.eigvalsh(cov).min() < -1e-10:
        raise ValueError("Covariance must be symmetric PSD")
    return mu,cov

def landscape(mu,cov,k,risk=2.0):
    mu,cov=validate(mu,cov,k)
    n=len(mu)
    states=((np.arange(1<<n)[:,None]>>np.arange(n))&1).astype(float)
    cost=risk*np.einsum('ij,jk,ik->i',states,cov,states)/k**2-states@mu/k
    feasible=states.sum(axis=1)==k
    # Penalty exceeds full objective range, guaranteeing a feasible global minimum.
    scale=max(float(np.ptp(cost)),1e-12)
    energy=(cost-cost.min())/scale+2*(states.sum(axis=1)-k)**2
    return cost,energy,feasible

def exact(cost,feasible):
    ids=np.flatnonzero(feasible)
    return int(ids[np.argmin(cost[ids])])

def local_search(cost,n,k,seed,restarts=16):
    rng=np.random.default_rng(seed);best=None
    for _ in range(restarts):
        chosen=set(rng.choice(n,k,replace=False).tolist())
        state=sum(1<<i for i in chosen)
        while True:
            neighbours=[state^(1<<i)^(1<<j) for i in range(n) if state>>i&1
                        for j in range(n) if not state>>j&1]
            candidate=min(neighbours,key=lambda i:(cost[i],i))
            if cost[candidate]>=cost[state]-1e-14: break
            state=candidate
        if best is None or cost[state]<cost[best]:best=state
    return int(best)
