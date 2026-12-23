"""Regenerate the anonymous, synthetic confidence-only study."""
import json
from pathlib import Path
from statistics import mean
from lumos import fit_model, generate_partition, tune_open_set
from calibration import fit_temperature, temperature, fit_isotonic, isotonic, loss, metrics, risk_coverage, bootstrap_delta

ROOT = Path(__file__).resolve().parent


def groups(model, frames):
    sessions = {}
    for frame in frames:
        label, probs = model.predict(frame)
        sessions.setdefault(frame.session_id, []).append((probs[label], int(label == frame.label)))
    return list(sessions.values())


def flatten(items):
    return [row for group in items for row in group]


def main():
    # Reconstruct the previous decision rule without fitting on new evaluation data.
    model = tune_open_set(fit_model(generate_partition(0,24,20,9101)), generate_partition(100,14,20,9102,shift=.35))
    cal = groups(model, generate_partition(500,24,16,9110,shift=.6))
    # Select the method using disjoint capture-session folds, then refit on all calibration sessions.
    scores = {'temperature': [], 'isotonic': []}
    for fold in range(4):
        train = flatten([g for i,g in enumerate(cal) if i%4 != fold])
        val = flatten([g for i,g in enumerate(cal) if i%4 == fold])
        t = fit_temperature(train)
        blocks = fit_isotonic(train)
        scores['temperature'].append(loss(val, lambda p: temperature(p,t)))
        scores['isotonic'].append(loss(val, lambda p: isotonic(p,blocks)))
    selected = min(scores,key=lambda k:mean(scores[k]))
    t = fit_temperature(flatten(cal))
    blocks = fit_isotonic(flatten(cal))
    transforms = {'raw':lambda p:p, 'temperature':lambda p:temperature(p,t), 'isotonic':lambda p:isotonic(p,blocks)}
    test_groups = []
    domains = {}
    for i,shift in enumerate((.5,1.,1.5)):
        cohort = groups(model,generate_partition(1000+100*i,10,16,9120+i,shift=shift))
        test_groups.extend(cohort)
        rows=flatten(cohort)
        domains[str(shift)]={k:metrics(rows,f) for k,f in transforms.items()}
    rows=flatten(test_groups)
    result={'version':'1.1.0','evidence':'synthetic anonymous confidence-only audit','calibration_sessions':len(cal),'test_sessions':len(test_groups),'test_frames':len(rows),'selected':selected,'cv_log_loss':{k:mean(v) for k,v in scores.items()},'temperature':t,'metrics':{k:metrics(rows,f) for k,f in transforms.items()},'domains':domains,'risk_coverage':risk_coverage(rows,transforms[selected]),'paired_brier_delta_ci':bootstrap_delta(test_groups,transforms[selected]),'decision_rule':'unchanged from v1.0; confidence describes correctness of the existing output, not class probability'}
    (ROOT/'results-v11.json').write_text(json.dumps(result,indent=2)+'\n')
    table=''.join(f'<tr><th>{k}</th><td>{m["brier"]:.4f}</td><td>{m["ece"]:.4f}</td><td>{m["log_loss"]:.4f}</td></tr>' for k,m in result['metrics'].items())
    (ROOT/'confidence.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>LUMOS confidence audit</title><style>body{{background:#0b1013;color:#e8eef0;font:16px monospace;max-width:850px;margin:2rem auto;padding:1rem}}table{{border-collapse:collapse;width:100%}}th,td{{padding:10px;border-bottom:1px solid #47565c;text-align:left}}h1{{color:#8cd7bf}}</style><h1>LUMOS / CONFIDENCE</h1><p>Synthetic confidence audit. Decisions remain frozen. Selected by capture-session cross-validation: {selected}.</p><table><tr><th>Method</th><th>Brier</th><th>ECE</th><th>Log loss</th></tr>{table}</table><p>{len(rows)} synthetic frames, {len(test_groups)} held-out sessions. Binary confidence measures correctness of the existing output.</p></html>\n')
    return result

if __name__ == '__main__':
    main()
