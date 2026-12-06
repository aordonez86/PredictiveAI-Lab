"""Resource-constrained serial schedule generation and fixed-order replay."""
from collections import Counter, defaultdict
from dataclasses import dataclass

@dataclass(frozen=True)
class Event:
    job: int
    step: int
    machine: int
    worker: int
    start: int
    end: int

def earliest(ready, duration, shifts, busy):
    """First contiguous slot in a shift avoiding all blocked intervals."""
    for lo,hi in shifts:
        start=max(ready,lo)
        for a,b in sorted(busy):
            if b<=start:
                continue
            if start+duration<=a:
                break
            start=max(start,b)
        if start+duration<=hi:
            return start
    return None

def schedule(scenario,routes,durations,genes):
    expected=Counter(j for j,route in enumerate(routes) for _ in route)
    if Counter(genes)!=expected:
        raise ValueError('invalid chromosome')
    jobs=scenario['jobs']; workers=scenario['workers']
    next_step=[0]*len(jobs); ready=[j['release'] for j in jobs]
    machine_busy=defaultdict(list); worker_busy=defaultdict(list)
    events=[]
    for job in genes:
        step=next_step[job]; machine=routes[job][step]; duration=durations[job,step]
        candidates=[]
        for worker in workers:
            if machine in worker['skills']:
                wid=worker['id']
                start=earliest(ready[job],duration,worker['shifts'],machine_busy[machine]+worker_busy[wid])
                if start is not None:
                    candidates.append((start,wid))
        if not candidates:
            return None
        start,wid=min(candidates)
        event=Event(job,step,machine,wid,start,start+duration)
        events.append(event)
        machine_busy[machine].append((event.start,event.end))
        worker_busy[wid].append((event.start,event.end))
        next_step[job]+=1; ready[job]=event.end
    return events

def replay(scenario,plan,durations,downtime):
    """Preserve planned resource order, assignment and earliest planned starts."""
    ready=[j['release'] for j in scenario['jobs']]
    worker_ready=defaultdict(int); machine_ready=defaultdict(int)
    workers={w['id']:w for w in scenario['workers']}
    events=[]
    for event in sorted(plan,key=lambda e:(e.start,e.job,e.step)):
        duration=durations[event.job,event.step]
        start=earliest(max(event.start,ready[event.job],worker_ready[event.worker],machine_ready[event.machine]),
                       duration,workers[event.worker]['shifts'],downtime.get(event.machine,[]))
        if start is None:
            return None
        new=Event(event.job,event.step,event.machine,event.worker,start,start+duration)
        events.append(new); ready[event.job]=new.end
        worker_ready[event.worker]=new.end; machine_ready[event.machine]=new.end
    return events

def metrics(scenario,events):
    completed=defaultdict(int)
    for e in events:
        completed[e.job]=max(completed[e.job],e.end)
    tardiness=sum(j['priority']*max(0,completed[j['id']]-j['due']) for j in scenario['jobs'])
    return {'makespan':max(completed.values()),'weighted_tardiness':tardiness,
            'on_time':sum(completed[j['id']]<=j['due'] for j in scenario['jobs'])/len(scenario['jobs'])}

def verify(scenario,routes,durations,events,downtime=None):
    downtime=downtime or {}
    assert len(events)==sum(map(len,routes))
    by_key={(e.job,e.step):e for e in events}
    assert len(by_key)==len(events)
    workers={w['id']:w for w in scenario['workers']}
    for j,route in enumerate(routes):
        ready=scenario['jobs'][j]['release']
        for step,machine in enumerate(route):
            e=by_key[j,step]
            w=workers[e.worker]
            assert e.machine==machine and machine in w['skills']
            assert e.start>=ready and e.end-e.start==durations[j,step]
            assert any(a<=e.start<e.end<=b for a,b in w['shifts'])
            assert all(e.end<=a or e.start>=b for a,b in downtime.get(machine,[]))
            ready=e.end
    for field in ('machine','worker'):
        groups=defaultdict(list)
        for e in events:
            groups[getattr(e,field)].append(e)
        for group in groups.values():
            ordered=sorted(group,key=lambda e:e.start)
            assert all(a.end<=b.start for a,b in zip(ordered,ordered[1:]))
