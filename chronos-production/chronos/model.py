"""Synthetic duration regression with an independent held-out split."""
import numpy as np

def features(quantity, complexity, machine):
    return [1, quantity, complexity, quantity*complexity, *[float(machine==i) for i in range(1,4)]]

def train(seed=2026):
    rng=np.random.default_rng(seed)
    q=rng.integers(1,25,1200)
    c=rng.integers(1,5,1200)
    m=rng.integers(0,4,1200)
    x=np.array([features(a,b,d) for a,b,d in zip(q,c,m)])
    y=np.maximum(1, 3+.6*q+2*c+.12*q*c+m+rng.normal(0,2,1200))
    weights=np.linalg.lstsq(x[:900],y[:900],rcond=None)[0]
    prediction=np.maximum(1,x[900:]@weights)
    return weights, {'train':900,'test':300,'mae':float(np.mean(abs(y[900:]-prediction))),
        'baseline_mae':float(np.mean(abs(y[900:]-y[:900].mean())))}

def predict(jobs, routes, weights):
    return {(j['id'],step):max(1,round(float(np.dot(features(j['quantity'],j['complexity'],machine),weights))))
            for j, route in zip(jobs,routes) for step,machine in enumerate(route)}
