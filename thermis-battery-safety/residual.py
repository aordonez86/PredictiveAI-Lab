"""Past-only battery telemetry residual audit for civil maintenance review."""
from statistics import median, mean
from itertools import groupby
from math import nextafter, inf
from thermis import _binary_metrics, _tune_from_scores, ANOMALIES


def baseline_fit(x, y):
    pairs=[(a,b) for a,b in zip(x,y) if a is not None and b is not None]
    if len(pairs)<8:
        return None
    xa=mean(a for a,b in pairs); ya=mean(b for a,b in pairs)
    denominator=sum((a-xa)**2 for a,b in pairs)
    slope=sum((a-xa)*(b-ya) for a,b in pairs)/denominator if denominator else 0.
    return ya-slope*xa,slope


def residual_features(series, end):
    """Reference first 36 samples, monitor only subsequent available samples."""
    ref=36
    window=range(max(ref,end-12),end)
    model=baseline_fit(series.current[:ref],series.temperature[:ref])
    impedance=[v for v in series.impedance[:ref] if v is not None]
    # Remove measured current drop and early linear voltage trend.
    r0=median(impedance) if len(impedance)>=8 else None
    corrected=[v+r0*i if v is not None and i is not None and r0 is not None else None for v,i in zip(series.voltage[:end],series.current[:end])]
    voltage_model=baseline_fit(list(range(ref)),corrected[:ref])
    thermal=[series.temperature[j]-model[0]-model[1]*series.current[j] for j in window if model and series.temperature[j] is not None and series.current[j] is not None]
    electrical=[voltage_model[0]+voltage_model[1]*j-corrected[j] for j in window if voltage_model and corrected[j] is not None]
    resistance=[series.impedance[j]-r0 for j in window if r0 is not None and series.impedance[j] is not None]
    complete=sum(series.temperature[j] is not None and series.voltage[j] is not None and series.current[j] is not None and series.impedance[j] is not None for j in window)
    return (median(thermal) if thermal else 0., median(electrical) if electrical else 0., median(resistance) if resistance else 0., 1-complete/len(window))


def fit_reference(clean):
    if not clean or any(s.label for s in clean):
        raise ValueError("Reference training requires normal series")
    vectors=[residual_features(s,end) for s in clean for end in range(48,len(s.temperature)+1,6)]
    centers=tuple(median(v) for v in zip(*vectors))
    scales=tuple(max(floor,1.4826*median(abs(v[i]-centers[i]) for v in vectors)) for i,floor in enumerate((.1,.01,.0005,.01)))
    return centers,scales


def trace(series, reference):
    centers,scales=reference
    cumulative=[0.]*4
    output=[]
    for end in range(48,len(series.temperature)+1,6):
        z=[(v-c)/s for v,c,s in zip(residual_features(series,end),centers,scales)]
        cumulative=[max(0.,old+value-1.) for old,value in zip(cumulative,z)]
        output.append((end,max(max(z),max(cumulative)/2)))
    return output


def average_precision(labels, scores):
    """Non-interpolated PR area with all tied scores evaluated together."""
    positives = sum(labels)
    if not positives:
        return 0.0
    tp = total = 0
    area = 0.0
    for _, group in groupby(sorted(zip(scores, labels), reverse=True), key=lambda item: item[0]):
        members = list(group)
        hits = sum(label for _, label in members)
        tp += hits
        total += len(members)
        area += (hits / positives) * (tp / total)
    return area


def evaluate_traces(series, traces, threshold):
    labels=[s.label for s in series]
    scores=[max(v for _,v in tr) for tr in traces]
    alerts=[next((end for end,v in tr if v>=threshold),None) for tr in traces]
    predictions=[a is not None for a in alerts]
    metrics=_binary_metrics(labels,predictions)
    metrics['average_precision']=average_precision(labels,scores)
    delays=[a-1-s.onset for s,a in zip(series,alerts) if s.onset is not None and a is not None and a-1>=s.onset]
    metrics['median_post_onset_delay_samples']=median(delays) if delays else None
    metrics['pre_onset_alerts']=sum(a is not None and s.onset is not None and a-1<s.onset for s,a in zip(series,alerts))
    metrics['per_anomaly_recall']={kind:sum(p for s,p in zip(series,predictions) if s.anomaly==kind)/max(1,sum(s.anomaly==kind for s in series)) for kind in ANOMALIES}
    return metrics


def tune(series,traces,max_fpr=.06):
    labels = [s.label for s in series]
    scores = [max(v for _, v in tr) for tr in traces]
    threshold = _tune_from_scores(labels, scores, max_fpr)
    if _binary_metrics(labels, [v >= threshold for v in scores])['false_positive_rate'] > max_fpr:
        return nextafter(max(scores), inf)
    return threshold
