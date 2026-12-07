import json
import time
import numpy as np
from qubit.portfolio import instance,landscape,exact,local_search
from qubit.quantum import optimize,evaluate,readout_noise
from qubit.amplitude import experiment as amplitude_experiment,strike_sensitivity

def run():
    rows=[]
    for n in (6,8,10,12):
        for seed in (31,32,33):
            mu,cov,k=instance(n,seed)
            cost,energy,feasible=landscape(mu,cov,k)
            start=time.perf_counter()
            opt=exact(cost,feasible)
            exact_seconds=time.perf_counter()-start
            start=time.perf_counter()
            local=local_search(cost,n,k,seed)
            local_seconds=time.perf_counter()-start
            row={'assets':n,'seed':seed,'cardinality':k,'optimum':float(cost[opt]),
                 'classical_local_gap':float(cost[local]-cost[opt]),'exact_seconds':exact_seconds,
                 'local_seconds':local_seconds,'uniform_feasible':evaluate(feasible.astype(float)/feasible.sum(),cost,feasible,opt,seed+100),'methods':{}}
            for method in ('x','xy'):
                for depth in (1,2):
                    start=time.perf_counter()
                    probs,calls=optimize(energy,feasible,n,method,depth,seed)
                    elapsed=time.perf_counter()-start
                    row['methods'][f'{method}_p{depth}']={'objective_calls':calls,'simulator_seconds':elapsed,
                        'noise':{str(e):evaluate(readout_noise(probs,n,e),cost,feasible,opt,seed+100)
                                 for e in (0,.01,.05)}}
            rows.append(row)
    return {'synthetic':True,'portfolio':rows,'option':amplitude_experiment(),'strike_sensitivity':strike_sensitivity()}
if __name__=='__main__':print(json.dumps(run(),indent=2))
