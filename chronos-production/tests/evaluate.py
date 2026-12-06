import argparse
import json
import random
import statistics
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def instance(path):
    values = list(map(int, path.read_text().split()))
    jobs, machines = values[:2]
    return [[tuple(values[2+2*(j*machines+s):4+2*(j*machines+s)])
             for s in range(machines)] for j in range(jobs)]


def verify(jobs, result):
    events = result['events']
    assert len(events) == sum(map(len, jobs))
    lookup = {(e['job'], e['step']): e for e in events}
    assert len(lookup) == len(events)
    for j, operations in enumerate(jobs):
        ready = 0
        for step, (machine, duration) in enumerate(operations):
            e = lookup[j, step]
            assert e['machine'] == machine and e['start'] >= ready
            assert e['end'] - e['start'] == duration
            ready = e['end']
    for machine in range(len(jobs[0])):
        ordered = sorted((e for e in events if e['machine'] == machine),
                         key=lambda e: e['start'])
        assert all(a['end'] <= b['start'] for a,b in zip(ordered, ordered[1:]))
    assert result['makespan'] == max(e['end'] for e in events)


def run(binary, path, algorithm, seed=42, generations=100):
    output = subprocess.check_output([binary, str(path), algorithm, str(seed), str(generations)], text=True)
    result = json.loads(output)
    verify(instance(path), result)
    return result


def lower_bound(jobs):
    return max(max(sum(d for _,d in job) for job in jobs),
               max(sum(d for job in jobs for m,d in job if m == machine)
                   for machine in range(len(jobs[0]))))


def evaluate(binary):
    workshop = ROOT / 'data/workshop.txt'
    schedules = {method: run(binary, workshop, method) for method in ('ordered','shortest','genetic')}
    assert schedules['genetic'] == run(binary, workshop, 'genetic')
    assert schedules['genetic']['makespan'] <= min(schedules[m]['makespan'] for m in ('ordered','shortest'))
    instances = []
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'instance.txt'
        path.write_text('1 2\n0 3 1 5\n')
        assert run(binary,path,'genetic')['makespan'] == 8
        path.write_text('1 2\n0 3 0 5\n')
        assert subprocess.run([binary,str(path),'ordered','42','100'],capture_output=True).returncode != 0
        for i in range(10):
            rng = random.Random(100 + i)
            rows = []
            for _ in range(8):
                machines = list(range(5))
                rng.shuffle(machines)
                rows.append(' '.join(f'{m} {rng.randint(1,15)}' for m in machines))
            path.write_text('8 5\n'+'\n'.join(rows)+'\n')
            baseline = {m:run(binary,path,m)['makespan'] for m in ('ordered','shortest')}
            scores = [run(binary,path,'genetic',seed)['makespan'] for seed in (0,1,2,3,4)]
            assert max(scores) <= min(baseline.values())
            instances.append({'instance':i,'bound':lower_bound(instance(path)),**baseline,'genetic':scores})
    return {'workshop': {'bound':lower_bound(instance(workshop)), 'schedules':schedules},
            'synthetic_benchmark':instances,
            'mean_relative_reduction_vs_best_baseline':statistics.mean(
                1-statistics.mean(x['genetic'])/min(x['ordered'],x['shortest']) for x in instances)}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('binary')
    args = parser.parse_args()
    print(json.dumps(evaluate(args.binary),indent=2))
