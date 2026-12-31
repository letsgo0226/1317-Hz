import hashlib,operator,os,pathlib,random,unittest
from g_lang_omega.public_api import compile_source,run_source,prove_source,reference_source
from g_lang_omega.compiler.compiler import compile_program
from g_lang_omega.compiler.ir import Instruction
from g_lang_omega.compiler.native_codegen import generate,enc,dec,OK,ERROR
from g_lang_omega.runtime.native_executor import native,verified
from g_lang_omega.build_flat import build
ROOT=pathlib.Path(__file__).resolve().parents[1]
G=pathlib.Path(os.environ.get("G_LANG_CORE",str(ROOT.parent/"1317-Hz.sh")))
SAMPLES=[
("return True",True),("return False",False),("return 1+2",3),("return 2*2",4),("return -3+1",-2),
("return 4-2",2),("return not False",True),("return 2<3",True),("return 3>=4",False),
("return True==False",False),("return True and True",True),("return False and (4+4==0)",False),
("return True or (4+4==0)",True),("x=1\nif x==1:\n x=3\nelse:\n x=2\nreturn x",3),
("x=1\nwhile x<3:\n x=x+1\nreturn x",3),
("def f(x:int)->int:\n return x+1\nreturn f(2)",3),
("def f(x:bool)->bool:\n return not x\nreturn f(False)",True),
("return (1,2,3)[1]",2),("return [False,True][0]",False),
("a=1\nb=a\na=3\nreturn b",1),
("return -4<4",True),
("return (True or False) and not False",True),
]
def sim(tape,rows,bound=200):
    # Independent finite native operational model; no G process for these exhaustive checks.
    table={(q,s):(n,w,d) for q,s,n,w,d in rows};q=h=0;t=dict(enumerate(tape))
    for _ in range(bound):
        if (q,t.get(h,0)) not in table:break
        q,w,d=table[q,t.get(h,0)];t[h]=w;h+=d
    return q,h,sorted([k,v] for k,v in t.items()),(q,t.get(h,0)) not in table
class Tests(unittest.TestCase):
    def test_core(self):
        verified(G);self.assertEqual(len(G.read_bytes()),1317)
    def test_actual_native_reference_samples(self):
        for source,expected in SAMPLES:
            with self.subTest(source=source):
                got=prove_source(source,G)
                self.assertEqual(got["reference"],expected);self.assertEqual(type(got["reference"]),type(expected))
                self.assertEqual(got["native"]["result"],expected)
                self.assertIsNone(got["native"]["actual_native_steps"])
                self.assertTrue(all(t["head"]==0 for t in got["native"]["trace"]))
    def test_exhaustive_generated_arithmetic_tables(self):
        ops={"ADD":operator.add,"SUB":operator.sub,"MUL":operator.mul,"EQ":operator.eq,"NE":operator.ne,"LT":operator.lt,"LE":operator.le,"GT":operator.gt,"GE":operator.ge}
        count=0
        for name,func in ops.items():
            arithmetic=name in ("ADD","SUB","MUL");typ="Int" if arithmetic else "Bool"
            rows=generate(Instruction("BINARY",(2,name,0,1)),("Int","Int",typ))
            self.assertEqual(len({(q,s) for q,s,*_ in rows}),len(rows))
            for x in range(-4,5):
                for y in range(-4,5):
                    q,h,t,halt=sim([enc(x),enc(y),0],rows);expected=func(x,y);count+=1
                    self.assertTrue(halt)
                    if arithmetic and not -4<=expected<=4:self.assertEqual(q,ERROR)
                    else:self.assertEqual((q,h,dec(t[2][1],typ)),(OK,0,expected))
        self.assertEqual(count,729)
    def test_actual_native_direct_tables(self):
        for name,x,y,t in [("MUL",2,-2,"Int"),("ADD",4,4,"Int"),("LT",-4,4,"Bool"),("EQ",3,3,"Bool"),("NE",3,-3,"Bool")]:
            rows=generate(Instruction("BINARY",(2,name,0,1)),("Int","Int",t))
            tape=[enc(x),enc(y),0]
            self.assertEqual(tuple(native(G,tape,rows,200)),sim(tape,rows))
    def test_overflow_and_budget(self):
        for s in ["return 4+1","return -4-1","return 4*4"]:
            with self.assertRaises(ValueError):run_source(s,G)
            with self.assertRaises(ValueError):reference_source(s)
        with self.assertRaisesRegex(ValueError,"segment budget"):run_source("x=1\nwhile True:\n x=x\nreturn x",G,max_segments=8)
    def test_rejections(self):
        for s in ["import os\nreturn 1","return open('/tmp/x')","return True+1","return 1 and True","return [True,1][0]","return [1,2][2]","return 5","return 1/2","def f(x:int)->int:\n return f(x)\nreturn f(1)","if True:\n x=1\nreturn x","return __import__('os')","return 1<2<3","return {'a':1}","return 1.0"]:
            with self.subTest(s=s):
                with self.assertRaises(ValueError):compile_source(s)
    def test_capability(self):
        with self.assertRaises(ValueError):run_source("return 1",G,authorized=False)
        with self.assertRaises(ValueError):run_source("return 1",G,revoked=True)
        with self.assertRaises(ValueError):run_source("return 1",G,max_segments=129)
    def test_determinism_provenance_and_flat(self):
        source="return 1+2";a=compile_source(source);b=compile_source(source)
        self.assertEqual(a,b);self.assertEqual(a["source_sha256"],hashlib.sha256(source.encode()).hexdigest())
        self.assertEqual(build(),(ROOT/"lang_core.py").read_bytes())
        import g_lang_omega.lang_core as flat
        self.assertEqual(flat.compile_source(source),a)
        self.assertEqual(flat.run_source(source,G)["result"],3)
    def test_bootstrap_specimen(self):
        self.assertEqual(run_source((ROOT/"compiler/compiler.g").read_text(),G)["result"],3)
if __name__=="__main__":unittest.main()
