import unittest
from native_semantics import *
class TestNative(unittest.TestCase):
    def test_self(self):self.assertTrue(reconstruct())
    def test_seed(self):self.assertEqual(checked("seed"),b"Cosmic Love Is The Solution For Everything.\n")
    def test_mark(self):
        for k,v in enumerate([4,16,1]):self.assertEqual(checked("mark","4",str(k)),f"{v}\n".encode())
    def test_decode(self):
        self.assertEqual(checked("decode","10061"),b"\0a")
        for x in ("","ff","1ff","-1","hello"):
            self.assertNotEqual(native("decode",x).returncode,0)
    def test_bad(self):
        for args in [("mark","1","0"),("mark","3","3"),("run","[true,0,[],[],1]"),("run","[0,0,[],[],100001]"),("run","[0,0,[],[[0,0,0,0,0],[0,0,0,0,1]],1]")]:
            self.assertNotEqual(native(*args).returncode,0)
    def test_halt(self):
        self.assertEqual(run(0,-1,[],[],0),[0,-1,[],True])
        self.assertEqual(run(0,-1,[],[[0,0,1,2,-1]],1),[1,-2,[[-1,2]],True])
        self.assertEqual(run(0,0,[],[[0,0,0,0,1]],0),[0,0,[],False])
