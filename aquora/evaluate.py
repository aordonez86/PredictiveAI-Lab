import random
from statistics import median, mean
from pathlib import Path
from sklearn.ensemble import IsolationForest

rng = random.Random(86)
day = 24
train, calibration, end = 28*day, 42*day, 70*day
flow = [max(0, rng.gauss(45 if 7 <= t%day <= 20 else 10, 4)) for t in range(end)]
events = [(calibration+day*i, size) for i,size in zip(range(1,28,3), [5,10,20]*3)]
for start, size in events:
    for t in range(start,start+12):
        flow[t] += size
profile = [median(flow[h:train:day]) for h in range(day)]
residual = [value-profile[t%day] for t,value in enumerate(flow)]
smooth = [mean(residual[max(0,t-3):t+1]) for t in range(end)]
features = list(zip(residual,smooth))
forest = IsolationForest(random_state=86).fit(features[:train])
truth = {t for start,_ in events for t in range(start,start+12)}
assert min(truth) >= calibration and len(truth)==108
report = ['Method | Precision | Recall | False hours | Events | Mean delay (h)',
          '---|---:|---:|---:|---:|---:']
for name, scores in [('Hourly residual',residual), ('Trailing mean',smooth),
                     ('Isolation Forest',-forest.score_samples(features))]:
    reference = sorted(scores[train:calibration])
    threshold = reference[int(.99*len(reference))]
    alerts = {t for t in range(calibration,end) if scores[t]>threshold}
    hits = len(alerts & truth)
    delays = [min(found)-start for start,_ in events
              if (found := alerts.intersection(range(start,start+12)))]
    precision = f'{hits/len(alerts):.3f}' if alerts else 'NA'
    delay = f'{mean(delays):.2f}' if delays else 'NA'
    report.append(f'{name} | {precision} | {hits/len(truth):.3f} | {len(alerts-truth)} | {len(delays)}/9 | {delay}')
print(*report, sep='\n')
Path('results.md').write_text('\n'.join(report)+'\n')
forecast = profile * 28
errors = [flow[t]-forecast[t-calibration] for t in range(calibration,end) if t not in truth]
print('Normal-hour MAE',mean(map(abs,errors)))
band = sorted(abs(x) for x in residual[train:calibration])[319]
print('Normal-hour coverage',mean(abs(x)<=band for x in errors))
points = ' '.join(f'{i},{90-value:.2f}' for i,value in enumerate(flow[calibration:]))
normal = ' '.join(f'{i},{90-value:.2f}' for i,value in enumerate(forecast))
Path('flow.html').write_text(f"""<!doctype html><meta charset=utf-8><title>Aquora</title>
<style>body{{background:#101416;color:#eee;font:16px monospace;margin:4%}}pre{{overflow:auto}}</style>
<h1>AQUORA / Synthetic water use</h1>
<p>28 days · hourly litres · green observed · gold forecast · baseline 0 to 90 L/h</p>
<svg viewBox="0 0 672 90" role="img" aria-label="Hourly flow compared with typical usage">
<polyline fill="none" stroke="#83dfce" points="{points}"/>
<polyline fill="none" stroke="#ffcd72" stroke-width=".6" points="{normal}"/></svg>
<pre>{chr(10).join(report)}</pre>
<label>USD per cubic metre <input type="number" min="0" step=".01" value="1"></label>
<output></output><script>
const rate=document.querySelector('input');
rate.oninput=()=>document.querySelector('output').textContent=rate.validity.valid?
 ' Injected excess cost USD '+(rate.value*{sum(size*12 for _,size in events)/1000}).toFixed(2):'Check rate';
rate.oninput();
</script>""")
