import json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import assistant as a
class AssistTests(unittest.TestCase):
    def test_base(self):self.assertTrue(a.verify_base());self.assertTrue(a.verify_core()["codec"])
    def test_arithmetic(self):
        for expr,expected in [("1/3+1/6","1/2"),("0.1+0.2","3/10"),("-(2+3)*4","-20"),("2/7","2/7")]:
            self.assertEqual(a.calculate(expr)["exact"],expected)
    def test_no_eval(self):
        for expr in ("__import__('os')","2**500","(lambda: 1)()","1/0","True","1e100"):
            with self.assertRaises((ValueError,SyntaxError)):a.calculate(expr)
    def test_native_gates(self):
        for x in (False,True):
            self.assertEqual(a.native_bool("not",x),not x)
            for y in (False,True):
                self.assertEqual(a.native_bool("and",x,y),x and y)
                self.assertEqual(a.native_bool("or",x,y),x or y)
    def test_logic(self):
        for expr,kind in [("p or not p","TAUTOLOGY"),("p and not p","CONTRADICTION"),("p and q","CONTINGENT"),("not (p and q) or p","TAUTOLOGY")]:
            r=a.logic(expr);self.assertEqual(r["classification"],kind);self.assertTrue(r["reference_match"])
    def test_logic_limit(self):
        for expr in ("open('file')","p and q and r and s","a + b","p == q"):
            with self.assertRaises(ValueError):a.logic(expr)
    def test_local_tools(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,HOME=tmp):
            p=a.workspace()
            (p/"notes.txt").write_text("Plato discusses forms.\n康德與哲學\nOther text",encoding="utf-8")
            (p/"numbers.csv").write_text("name,price\na,0.1\nb,0.2\nc,\nd,bad\n",encoding="utf-8")
            self.assertEqual(a.inspect_file("notes.txt")["lines"],3)
            self.assertEqual(a.find_lines("notes.txt","康德")["matches"][0]["line"],2)
            self.assertEqual(a.find_lines("notes.txt","Plato")["matches"][0]["line"],1)
            d=a.csvstats("numbers.csv","price")["statistics"];self.assertEqual(d,{"rows":4,"numeric":2,"missing":1,"invalid":1,"sum":"3/10","mean":"3/20","min":"1/10","max":"1/5"})
            for name in ("../private.txt","/etc/passwd","bad.exe"):
                with self.assertRaises(ValueError):a.read_file(name)
            (p/"link.txt").symlink_to(p/"notes.txt")
            with self.assertRaises(ValueError):a.read_file("link.txt")
            (p/"big.txt").write_bytes(b"a"*(a.MAX_FILE+1))
            with self.assertRaises(ValueError):a.read_file("big.txt")
    def test_csv_malformed(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,HOME=tmp):
            p=a.workspace();(p/"x.csv").write_text("a,a\n1,2\n")
            with self.assertRaises(ValueError):a.csvstats("x.csv","a")
            (p/"x.csv").write_text("a,b\n1\n")
            with self.assertRaises(ValueError):a.csvstats("x.csv","a")
    def test_intent_and_stop(self):
        self.assertEqual(a.handle_tool("計算 2/3")["exact"],"2/3")
        self.assertEqual(a.handle_tool("calculate 2+3")["exact"],"5")
        self.assertEqual(a.handle_tool("真值表 p or not p")["classification"],"TAUTOLOGY")
        self.assertIs(a.handle_tool("/stop"),None)
        self.assertIs(a.handle_tool("What is philosophy?"),NotImplemented)
        self.assertFalse(a.handle_tool("/plan research")["executed"])
    def test_source_labels(self):self.assertEqual(a.handle_tool("/tools")["LLM"],"NONE")
if __name__=="__main__":unittest.main()
