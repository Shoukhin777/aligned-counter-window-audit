# Created and owned by Shoukhin.
import unittest
from tool import audit
def lane(i,*pairs):return {"id":i,"samples":[{"at":a,"bytes":b} for a,b in pairs]}
def run(*lanes,gap=60):return audit(dict(lanes=list(lanes),max_interval_seconds=gap))
class Tests(unittest.TestCase):
    def test_aggregate(self):
        r=run(lane("a",(0,0),(10,100)),lane("b",(0,0),(10,200)))
        self.assertEqual(r["windows"][0]["bits_per_second"],240)
    def test_misaligned(self):
        r=run(lane("a",(0,0),(10,100)),lane("b",(0,0),(5,30),(10,100)))
        self.assertEqual(r["accepted_windows"],0);self.assertEqual(r["unmatched_windows"],3)
    def test_partial(self):
        r=run(lane("a",(0,0),(10,100),(20,200)),lane("b",(10,10),(20,30)))
        self.assertEqual(r["accepted_windows"],1)
    def test_reset(self):
        r=run(lane("a",(0,100),(10,10)),lane("b",(0,0),(10,200)))
        self.assertEqual(r["excluded"][0]["reason"],"counter_decreased")
    def test_gap(self):self.assertEqual(run(lane("a",(0,0),(61,10)))["excluded"][0]["reason"],"interval_too_long")
    def test_zero(self):self.assertEqual(run(lane("a",(0,0),(60,0)))["windows"][0]["bits_per_second"],0)
    def test_order(self):
        a,b=lane("a",(0,0),(1,2)),lane("b",(0,1),(1,2));self.assertEqual(run(a,b),run(b,a))
    def test_invalid(self):
        for items in ([],[lane("a",(0,0),(0,1))],[lane("a",(0,0),(1,True))],[lane("a",(0,0))],[lane("a",(0,0),(1,1))]*2):
            with self.assertRaises(ValueError):run(*items)
