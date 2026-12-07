import unittest
from experiments.frequency import experiment

class FrequencyTests(unittest.TestCase):
    def test_grid_and_costs(self):
        rows=experiment(paths=8,seed=7)
        self.assertEqual(len(rows),48)
        for vol in (.15,.2,.3):
            for n in (12,52,252,1008):
                group=sorted((r for r in rows if r["realised"]==vol and r["steps"]==n),key=lambda r:r["cost"])
                self.assertEqual(len(group),4)
                self.assertTrue(all(a["mean"]>b["mean"] for a,b in zip(group,group[1:])))
                self.assertTrue(all(r["rmse"]>=abs(r["mean"])-1e-12 for r in group))
    def test_seed(self):
        self.assertEqual(experiment(2,7),experiment(2,7))
