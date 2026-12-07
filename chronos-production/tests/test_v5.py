import unittest
import os
from chronos.scheduler import earliest, schedule, replay, verify
from chronos.experiment import load_inputs, experiment, frontier
from chronos.model import train, predict

class ScheduleTests(unittest.TestCase):
    def test_slot(self):
        self.assertEqual(earliest(0,5,[(0,10),(20,40)],[(2,8)]),20)
        self.assertIsNone(earliest(0,11,[(0,10)],[]))
        self.assertEqual(earliest(2,3,[(0,10)],[(0,2),(5,9)]),2)

    def test_plan_and_replay(self):
        scenario,routes=load_inputs()
        weights,_=train()
        durations=predict(scenario['jobs'],routes,weights)
        genes=[j for j,route in enumerate(routes) for _ in route]
        plan=schedule(scenario,routes,durations,genes)
        verify(scenario,routes,durations,plan)
        with self.assertRaises(ValueError):
            schedule(scenario,routes,durations,genes[:-1])
        outages={0:[(0,30)]}
        result=replay(scenario,plan,durations,outages)
        verify(scenario,routes,durations,result,outages)

    def test_audit_comparator(self):
        from chronos.audit_comparator import run
        report=run()
        comparator=report['policies']['nominal_comparator']
        self.assertEqual(comparator['nominal_cost'],173)
        self.assertEqual(comparator['nominal']['weighted_tardiness'],0)
        self.assertEqual(len(comparator['events']),24)
        self.assertTrue(all(p['stress']['runs']==200 for p in report['policies'].values()))

    def test_frontier(self):
        a={'makespan':10,'weighted_tardiness':2,'cvar90':15}
        b={'makespan':11,'weighted_tardiness':2,'cvar90':15}
        c={'makespan':9,'weighted_tardiness':3,'cvar90':15}
        self.assertEqual(frontier([a,b,c]),[a,c])

    def test_experiment(self):
        result=experiment(os.environ.get('CHRONOS_BINARY','/tmp/chronos'))
        self.assertGreater(result['candidates'],0)
        for plan in result['selected'].values():
            self.assertEqual(plan['holdout']['runs'],100)
            self.assertEqual(len(plan['events']),24)
        self.assertLessEqual(result['selected']['robust']['training']['cvar90'],
                             result['selected']['deterministic']['training']['cvar90'])

if __name__=='__main__':
    unittest.main()
