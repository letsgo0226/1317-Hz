import unittest,tempfile
from pathlib import Path
from index import MemoryIndex
class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.i=MemoryIndex();self.i.enroll("synthetic")
    def tearDown(self): self.i.close()
    def put(self,key,rev=0,payload="fixture",parents=(),source="synthetic"):
        return self.i.put(source,key,rev,payload,"2026-01-01T00:00:00Z",parents=parents)
    def test_scope(self):
        self.assertEqual(self.put("k",source="unknown"),"UNAUTHORIZED_SCOPE")
        self.assertEqual(self.put("k"),"INSERTED")
        self.assertEqual(self.put("k"),"UNCHANGED")
        self.assertEqual(self.put("k",payload="changed"),"STALE_OR_CONFLICT")
    def test_correction(self):
        self.put("a",payload="superseded");self.put("b",parents=[("synthetic","a")])
        self.put("c",parents=[("synthetic","b")])
        self.assertEqual(self.put("a",1,"corrected"),"UPDATED")
        self.assertEqual([x["payload"] for x in self.i.snapshot()],["corrected"])
        self.assertEqual(self.put("b",parents=[("synthetic","a")]),"BLOCKED")
        self.assertEqual(self.put("b",1,parents=[("synthetic","a")]),"INSERTED")
    def test_delete_and_forget(self):
        self.put("a");self.put("b",parents=[("synthetic","a")])
        self.i.erase("synthetic","a",1,True)
        self.assertEqual(self.i.snapshot(),[]);self.assertEqual(self.i.provenance(),[])
        self.assertEqual(self.put("a",100),"BLOCKED")
        self.assertEqual(self.put("b",1,parents=[("synthetic","a")]),"MISSING_PARENT")
        self.i.erase("synthetic","future",0)
        self.assertEqual(self.put("future",1),"BLOCKED")
    def test_revoke_cross_source(self):
        self.i.enroll("other");self.put("a");self.put("b",parents=[("synthetic","a")],source="other")
        self.i.revoke("synthetic");self.i.enroll("synthetic")
        self.assertEqual(self.i.snapshot(),[])
        self.assertEqual(self.put("a",100),"UNAUTHORIZED_SCOPE")
    def test_provenance_cycle(self):
        self.put("a");self.put("b",parents=[("synthetic","a")])
        self.assertEqual(self.put("a",1,parents=[("synthetic","b")]),"CYCLE")
        self.assertEqual(len(self.i.provenance()),1)
        self.assertEqual(self.put("c",parents=[("synthetic","missing")]),"MISSING_PARENT")
    def test_coverage(self):
        self.put("a");self.assertIsNone(self.i.coverage()["M_over_H"])
        self.assertEqual(self.i.coverage(authorized_count=2,historic_count=4)["M_over_H"],.25)
        with self.assertRaises(ValueError): self.i.coverage(authorized_count=3,historic_count=2)
        self.assertEqual(self.i.coverage()["authorization"],"NOT_GRANTED_BY_MEMORY")
    def test_restart_and_file_payload(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"private.sqlite"
            a=MemoryIndex(path);a.enroll("s");a.put("s","opaque",0,"unique-fixture-secret","now");a.erase("s","opaque",1,True);a.close()
            self.assertNotIn(b"unique-fixture-secret",path.read_bytes())
            b=MemoryIndex(path);self.assertEqual(b.put("s","opaque",9,"replay","now"),"BLOCKED");b.close()
if __name__=="__main__": unittest.main()
