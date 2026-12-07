"""Exact small statevector QAOA simulator; no quantum hardware dependency."""
import numpy as np
from scipy.optimize import minimize

def mixer_x(state,beta,n):
    c,s=np.cos(beta),-1j*np.sin(beta)
    for i in range(n):
        step=1<<i
        blocks=state.reshape(-1,2,step)
        a,b=blocks[:,0,:].copy(),blocks[:,1,:].copy()
        blocks[:,0,:]=c*a+s*b
        blocks[:,1,:]=s*a+c*b
    return state

def mixer_xy(state,beta,n):
    # Ordered ring of number-conserving two-qubit rotations, one sweep per layer.
    ids=np.arange(len(state))
    c,s=np.cos(beta),-1j*np.sin(beta)
    for i in range(n):
        j=(i+1)%n
        if n==2 and i==1:continue
        a=ids[((ids>>i)&1)==1]
        a=a[((a>>j)&1)==0]
        b=a^(1<<i)^(1<<j)
        left,right=state[a].copy(),state[b].copy()
        state[a]=c*left+s*right;state[b]=s*left+c*right
    return state

def probabilities(params,energy,feasible,n,kind):
    state=np.ones(len(energy),complex) if kind=='x' else feasible.astype(complex)
    state/=np.linalg.norm(state)
    for gamma,beta in np.reshape(params,(-1,2)):
        state*=np.exp(-1j*gamma*energy)
        state=(mixer_x if kind=='x' else mixer_xy)(state,beta,n)
    return abs(state)**2

def optimize(energy,feasible,n,kind,p,seed):
    rng=np.random.default_rng(seed);best=None;calls=0
    def objective(params):
        nonlocal calls
        calls+=1
        return float(probabilities(params,energy,feasible,n,kind)@energy)
    for _ in range(3):
        result=minimize(objective,rng.uniform(0,np.pi,2*p),method='COBYLA',options={'maxiter':90,'rhobeg':.4})
        if best is None or result.fun<best.fun:best=result
    return probabilities(best.x,energy,feasible,n,kind),calls

def readout_noise(probs,n,error):
    if not 0<=error<=.5:raise ValueError('Invalid error probability')
    out=probs.copy()
    for i in range(n):
        step=1<<i; blocks=out.reshape(-1,2,step)
        a,b=blocks[:,0,:].copy(),blocks[:,1,:].copy()
        blocks[:,0,:]=(1-error)*a+error*b
        blocks[:,1,:]=error*a+(1-error)*b
    return out

def evaluate(probs,cost,feasible,optimum,seed,shots=256):
    rng=np.random.default_rng(seed)
    sampled=rng.choice(len(probs),shots,p=probs/probs.sum())
    good=sampled[feasible[sampled]]
    ids=np.isclose(cost,cost[optimum],rtol=0,atol=1e-11)&feasible
    return {'feasible_probability':float(probs[feasible].sum()),
            'optimal_probability':float(probs[ids].sum()),
            'sampled_feasible':int(len(good)),
            'best_gap':float(cost[good].min()-cost[optimum]) if len(good) else None}
