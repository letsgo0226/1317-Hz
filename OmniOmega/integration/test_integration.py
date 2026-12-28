import unittest,sys,os
from pathlib import Path
from correspondence import audit_mapping,demo
from core_check import check
class Tests(unittest.TestCase):
    def test_core(self):
        g=os.environ.get("OMNI_G",str(Path(__file__).resolve().parents[2]/"1317-Hz.sh"))
        self.assertTrue(check(g)["roundtrip_core"])
    def test_mapping(self):
        r=demo();self.assertTrue(r["left_inverse"] and r["injective"] and r["commute"]);self.assertFalse(r["failures"]);self.assertEqual(r["authorization"],"NOT_INFERRED")
    def test_noncommute(self):
        r=audit_mapping(range(3),range(3),lambda x:x,lambda y:y,lambda x:(x+1)%3,lambda y:y)
        self.assertTrue(r["left_inverse"]);self.assertFalse(r["commute"]);self.assertTrue(r["failures"])
    def test_loss(self):
        r=audit_mapping(range(3),range(2),lambda x:x%2,lambda y:y,lambda x:x,lambda y:y)
        self.assertFalse(r["left_inverse"]);self.assertFalse(r["injective"]);self.assertTrue(r["commute"])
    def test_bound(self):
        with self.assertRaises(ValueError):demo_r=audit_mapping(range(3),range(3),lambda x:x,lambda x:x,lambda x:x,lambda x:x,33)
        with self.assertRaises(ValueError):check("/not-a-core",17)

class CrossTests(unittest.TestCase):
    def test_memory_not_authorization(self):
        base=Path(__file__).resolve().parents[1]
        sys.path.insert(0,str(base/"memory"));sys.path.insert(0,str(base/"runtime"))
        from index import MemoryIndex
        from policy import Supervisor
        from test_policy import action,facts
        m=MemoryIndex();m.enroll("synthetic")
        m.put("synthetic","old",0,"historic synthetic approval","2026-01-01")
        old=m.snapshot()[0]["payload"]
        a=action(history=old)
        gate=Supervisor()
        self.assertEqual(gate.assess(a,facts(a,authorization=False))["decision"],"DENY")
        m.revoke("synthetic");self.assertEqual(m.snapshot(),[])
        self.assertFalse(gate.inspect()["external_execution"]);m.close()
    def test_snapshot_review_and_integrity(self):
        from snapshot import Snapshots
        s=Snapshots();h=s.save(1,{"data":"synthetic","note":"historic approval is just data"})
        with self.assertRaises(PermissionError):s.recover(1,h,current_authorization=False,independent_review=True)
        with self.assertRaises(PermissionError):s.recover(1,h,current_authorization=True,independent_review=False)
        with self.assertRaises(ValueError):s.recover(1,"wrong",current_authorization=True,independent_review=True)
        r=s.recover(1,h,current_authorization=True,independent_review=True)
        self.assertFalse(r["deployment"]);self.assertEqual(r["authorization"],"NOT_RESTORED")

if __name__=="__main__":unittest.main()
