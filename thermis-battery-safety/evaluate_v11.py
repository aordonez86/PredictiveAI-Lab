"""Paired synthetic comparison of residual, original, and thermal-only policies."""
import json
from pathlib import Path
from thermis import generate_partition, fit_model, prefix_scores, temperature_score
from residual import fit_reference, trace, tune, evaluate_traces

ROOT=Path(__file__).resolve().parent

def main():
    train=generate_partition(30000,120,9310,0.)
    cal=generate_partition(31000,160,9311,.55,shift=.3)
    reference=fit_reference(train)
    old=fit_model(train)
    policies={'residual_cusum':lambda s:trace(s,reference),'original_multichannel':lambda s:prefix_scores(old,s),'thermal_only':lambda s:[(end,temperature_score(s.prefix(end))) for end in range(48,len(s.temperature)+1,6)]}
    thresholds={k:tune(cal,[f(s) for s in cal]) for k,f in policies.items()}
    cohorts=[]
    for i,shift in enumerate((.6,1.,1.5)):
        test=generate_partition(32000+i*1000,120,9320+i,.55,shift=shift,severity_range=(.35,1.05))
        cohorts.extend(test)
    result={'version':'1.1.0','evidence':'synthetic battery maintenance audit','counts':{'train':len(train),'calibration':len(cal),'test':len(cohorts)},'thresholds':thresholds,'metrics':{k:evaluate_traces(cohorts,[f(s) for s in cohorts],thresholds[k]) for k,f in policies.items()},'interpretation':'Sample delays only. First 36 samples are a presumed healthy local reference, not a deployment guarantee.'}
    (ROOT/'results-v11.json').write_text(json.dumps(result,indent=2)+'\n')
    rows=''.join(f'<tr><th>{k}</th><td>{m["recall"]:.3f}</td><td>{m["false_positive_rate"]:.3f}</td><td>{m["f1"]:.3f}</td><td>{m["per_anomaly_recall"]["resistance_growth"]:.3f}</td></tr>' for k,m in result['metrics'].items())
    (ROOT/'residual.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>THERMIS residual audit</title><style>body{{background:#0b1013;color:#e8eef0;font:16px monospace;max-width:850px;margin:2rem auto;padding:1rem}}table{{border-collapse:collapse;width:100%}}th,td{{padding:10px;border-bottom:1px solid #47565c;text-align:left}}h1{{color:#e4bc79}}</style><h1>THERMIS / RESIDUAL AUDIT</h1><p>Synthetic paired maintenance screening; no diagnosis or equipment control.</p><table><tr><th>Policy</th><th>Recall</th><th>FPR</th><th>F1</th><th>Resistance recall</th></tr>{rows}</table><p>Three held-out shifts. Thresholds frozen on separate calibration series.</p></html>\n')
    return result

if __name__=='__main__':main()
