import unittest,sys,pathlib,json,tempfile
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"online"))
import lang_runtime as l
class Memory:
    def search(self,q):return []
class Tests(unittest.TestCase):
    def chat(self):
        def unexpected(*a,**k):raise AssertionError("external request forbidden in compiler")
        return l.LangChat(Memory(),ask=unexpected,net=unexpected,check=unexpected,config=dict(l.online.DEFAULT),save=lambda _:None,initial_probe=False)
    def test_native_and_command_view(self):
        c=self.chat()
        s=json.loads(c.handle("/run return 1+2"))
        self.assertEqual(s["result"],3);self.assertEqual(s["native_calls"],4)
        self.assertEqual(json.loads(c.handle("/trace"))["segments"],4)
        self.assertEqual(len(json.loads(c.handle("/tm"))["table_counts"]),4)
        self.assertTrue(json.loads(c.handle("/tm 0 0"))["rows"])
        self.assertTrue(json.loads(c.handle("/ir")))
    def test_refusal_and_reference(self):
        c=self.chat()
        self.assertIn("G-LANG ERROR",c.handle("/run return __import__('os')"))
        self.assertIn("G-LANG ERROR",c.handle("/run return 4+4"))
        self.assertIn("NOT_FORMAL",c.handle("/prove return 2*2"))
        self.assertIn("UNVERIFIED",c.handle("/bootstrap"))
        self.assertFalse(json.loads(c.handle("/capabilities"))["network"])
if __name__=="__main__":unittest.main()
