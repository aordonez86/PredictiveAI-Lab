"""Option payoff on a finite binomial tree and ideal amplitude estimation."""
from math import comb, exp, sqrt
import numpy as np

def option_tree(steps=6,spot=100,strike=105,rate=.03,volatility=.2,years=1):
    dt=years/steps;up=exp(volatility*sqrt(dt));down=1/up
    q=(exp(rate*dt)-down)/(up-down)
    if not 0<=q<=1:raise ValueError("Invalid risk-neutral probability")
    probs=np.array([comb(steps,j)*q**j*(1-q)**(steps-j) for j in range(steps+1)])
    payoff=np.maximum(spot*up**np.arange(steps+1)*down**(steps-np.arange(steps+1))-strike,0)
    return probs,payoff,exp(-rate*years)

def qae_distribution(a,bits):
    """Controlled Grover powers in the two-dimensional invariant subspace + inverse QFT."""
    if not 0<=a<=1 or not 1<=bits<=12:raise ValueError("Invalid amplitude or register")
    theta=np.arcsin(np.sqrt(a));m=1<<bits
    angles=(2*np.arange(m)+1)*theta
    # A|0> = cos(theta)|bad> + sin(theta)|good>.
    # Each controlled Q^j rotates this subspace by 2*j*theta.
    state=np.column_stack([np.cos(angles),np.sin(angles)])/np.sqrt(m)
    transformed=np.fft.fft(state,axis=0)/np.sqrt(m)
    return (abs(transformed)**2).sum(axis=1)

def experiment(seed=2026, strike=105):
    probs,payoff,discount=option_tree(strike=strike)
    maximum=float(payoff.max())
    if maximum<=0:raise ValueError("Payoff bound must be positive")
    a=float(probs@payoff/maximum)
    exact=a*maximum*discount;rng=np.random.default_rng(seed)
    rows=[]
    for bits in (3,4,5,6,7,8):
        m=1<<bits
        phase=qae_distribution(a,bits)
        values=np.sin(np.pi*np.arange(m)/m)**2*maximum*discount
        qae_error=float(np.sqrt(phase@((values-exact)**2)))
        # One amplitude preparation plus M-1 Grover calls. MC uses M payoff draws.
        mc=rng.choice(payoff,(2000,m),p=probs).mean(axis=1)*discount
        bern=rng.binomial(m,a,2000)/m*maximum*discount
        rows.append({'bits':bits,'grover_calls':m-1,'classical_samples':m,'state_preparation_calls':2*m-1,
                     'qae_rmse_exact_distribution':qae_error,
                     'qae_median_absolute_error':float(np.sort(abs(values-exact))[np.searchsorted(np.cumsum(phase[np.argsort(abs(values-exact))]),.5)]),
                     'payoff_mc_rmse':float(np.sqrt(np.mean((mc-exact)**2))),
                     'bernoulli_mc_rmse':float(np.sqrt(np.mean((bern-exact)**2)))})
    return {'reference_price':exact,'amplitude':a,'payoff_scale':maximum,'rows':rows}


def strike_sensitivity():
    return {str(strike):experiment(seed=2026+strike,strike=strike) for strike in (90,95,100,105,110)}
