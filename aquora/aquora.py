import random
from statistics import median,mean
from sklearn.ensemble import IsolationForest
DAY=24;TRAIN=28*DAY;CALIBRATION=42*DAY;END=70*DAY
def quantile(values,q):
    ordered=sorted(values);return ordered[min(len(ordered)-1,max(0,int(q*len(ordered))))]
def generate(seed):
    rng=random.Random(seed);flow=[]
    for t in range(END):
        hour=t%DAY;weekday=(t//DAY)%7;level=(47 if 7<=hour<=20 else 11)*(0.9 if weekday>=5 else 1);flow.append(max(0,rng.gauss(level,4.5)))
    events=[]
    for index,start in enumerate(range(CALIBRATION+DAY,CALIBRATION+27*DAY,3*DAY)):
        duration=rng.choice((8,12,18));size=rng.choice((5,10,20));kind="gradual" if index%3==0 else "step"
        for offset in range(duration):flow[start+offset]+=size*((offset+1)/duration if kind=="gradual" else 1)
        events.append({"start":start,"duration":duration,"size":size,"kind":kind})
    truth={t for event in events for t in range(event["start"],event["start"]+event["duration"])}
    assert min(truth)>=CALIBRATION and max(truth)<END
    return flow,events,truth
def evaluate(seed):
    flow,events,truth=generate(seed);profile=[median(flow[h:TRAIN:DAY]) for h in range(DAY)];residual=[value-profile[t%DAY] for t,value in enumerate(flow)];trailing=[mean(residual[max(0,t-3):t+1]) for t in range(END)]
    features=list(zip(residual,trailing));forest=IsolationForest(random_state=10000+seed).fit(features[:TRAIN]);methods={"Hourly residual":residual,"Trailing mean":trailing,"Isolation Forest":list(-forest.score_samples(features))};rows=[]
    for name,scores in methods.items():
        threshold=quantile(scores[TRAIN:CALIBRATION],.99);alerts={t for t in range(CALIBRATION,END) if scores[t]>threshold};hits=len(alerts&truth);false=len(alerts-truth);delays=[]
        for event in events:
            found=alerts.intersection(range(event["start"],event["start"]+event["duration"]))
            if found:delays.append(min(found)-event["start"])
        rows.append({"method":name,"precision":hits/len(alerts) if alerts else 0,"recall":hits/len(truth),"false_hours":false,"event_recall":len(delays)/len(events),"delay":mean(delays) if delays else None})
    normal=[t for t in range(CALIBRATION,END) if t not in truth];errors=[flow[t]-profile[t%DAY] for t in normal];band=quantile([abs(x) for x in residual[TRAIN:CALIBRATION]],.95);quality={"mae":mean(map(abs,errors)),"coverage":mean(abs(x)<=band for x in errors)}
    return rows,quality,{"flow":flow,"profile":profile,"events":events,"truth":truth}
