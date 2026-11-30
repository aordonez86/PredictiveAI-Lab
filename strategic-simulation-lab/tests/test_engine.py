import unittest
from engine import *
from evaluate import summarize
class EngineTests(unittest.TestCase):
    def setUp(self):self.c=load_config()
    def test_arrival_lag_and_conservation(self):
        s=State(0)
        n,r=step(self.c,s,Day(100,50,True),25)
        self.assertEqual((r["served"],n.backlog,n.incoming,n.spent),(50,50,25,1000000))
        n2,r2=step(self.c,n,Day(100,100,True),0)
        self.assertEqual((r2["served"],r2["on_time"],n2.backlog),(125,75,25))
        self.assertEqual(s.inventory+s.incoming+50,r["served"]+n.inventory)
    def test_budget(self):
        with self.assertRaises(ValueError):step(self.c,State(0,spent=self.c.budget),Day(100,50,True),25)
        with self.assertRaises(ValueError):step(self.c,State(0),Day(100,50,True),25,True)
    def test_zero_demand(self):
        self.assertEqual(run(self.c,[Day(0,0,False)]*self.c.horizon,fixed)["service"],1)
    def test_no_disruption(self):
        r=run(self.c,[Day(100,100,False)]*self.c.horizon,fixed)
        self.assertEqual((r["service"],r["end_backlog"],r["recovery_day"]),(1,0,1))
    def test_censoring(self):
        r=run(self.c,[Day(100,0,True)]*self.c.horizon,fixed)
        self.assertIsNone(r["recovery_day"])
    def test_reproducible(self):
        self.assertEqual(generate(self.c,3,2),generate(self.c,3,2))
        for _,days in generate(self.c,4,10):
            r=run(self.c,days,threshold(50,50))
            self.assertLessEqual(r["spent"],self.c.budget)
            self.assertTrue(0<=r["service"]<=1)
    def test_invalid_state(self):
        with self.assertRaises(ValueError):step(self.c,State(-1),Day(1,1,False),0)
    def test_summary(self):
        r=run(self.c,[Day(100,100,False)]*self.c.horizon,fixed)
        self.assertEqual(summarize([r])["cvar90_cost"],r["cost"])
if __name__=="__main__":unittest.main()

class ReportReplay(unittest.TestCase):
    def test_replay(self):
        import tempfile,json
        from dataclasses import asdict
        from pathlib import Path
        from report import replay
        c=load_config()
        events=json.loads((ROOT/"results.json").read_text())["demo_scenarios"]["mild"]
        calculated=run(c,[Day(**e) for e in events],fixed)
        rows=[dict(r,reason="test") for r in calculated["records"]]
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/"log.json"
            payload={"synthetic":True,"scenario":"mild","config":asdict(c),"events":events,"records":rows}
            file.write_text(json.dumps(payload))
            self.assertEqual(replay(file)[0],calculated)
            rows[0]["backlog"]+=1
            file.write_text(json.dumps(payload))
            with self.assertRaises(ValueError):replay(file)
