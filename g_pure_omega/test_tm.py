import itertools,json,pathlib,random,unittest
from compiler import *
from simulator import *
ROOT=pathlib.Path(__file__).resolve().parent
def load(n):return deserialize((ROOT/"transition_tables"/(n+".tm")).read_bytes())
class TMTests(unittest.TestCase):
    def test_original(self):
        g=verify_g()
        self.assertEqual(g["bytes"],1317);self.assertEqual(g["sha256"],G_HASH)
        self.assertTrue(all(g[k] for k in ["quine","self_decode","omega"]))
    def test_byte_codec(self):
        for b in [b"",bytes(range(256)),b"\x00\x00\xff","哲學與愛".encode("utf-8")]:
            self.assertEqual(decode_bytes(encode_bytes(b)),b)
        for bits in ["0","0000000?","000000000"]:
            with self.assertRaises(ValueError):decode_bytes(bits)
    def test_table_codec(self):
        for name in ["complement","parity","erase_left","reverse_scan"]:
            m=load(name)
            self.assertEqual(m,deserialize(serialize(m)))
            self.assertEqual(m,deserialize(decode_bytes(encode_bytes(serialize(m)))))
            self.assertEqual(m,compile_dsl((ROOT/"transition_tables"/(name+".dsl")).read_text()))
            with self.assertRaises(ValueError):deserialize(serialize(m)+b" ")
        with self.assertRaises(ValueError):deserialize(b'{"schema":1,"schema":2}')
    def test_compiler_rejections(self):
        cases=["rule a 0 a 1 R","start a\nstart b","start a\nrule a 2 b 0 S",
            "start a\nrule a 0 b 1 Z","start a\nrule a 0 b 0 S\nrule a 0 b 1 R",
            "start a\naccept a\nrule a 0 b 1 R","start a\nreject b\naccept b",
            "start ../escape","start a\nscan a S b"]
        for case in cases:
            with self.subTest(case=case),self.assertRaises(ValueError):compile_dsl(case)
        with self.assertRaises(ValueError):Machine(True,(),(),())
    def test_exhaustive(self):
        count=0
        for n in range(6):
            for tpl in itertools.product("01",repeat=n):
                bits="".join(tpl)
                c=crosscheck(load("complement"),bits,n+1)
                self.assertEqual(c.outcome,"ACCEPT")
                self.assertEqual([v for h,v in c.tape if 0<=h<n],[2 if x=="0" else 1 for x in bits])
                p=crosscheck(load("parity"),bits,n+1)
                self.assertEqual(p.outcome,"REJECT" if bits.count("1")%2 else "ACCEPT")
                e=crosscheck(load("erase_left"),bits,n+1,n-1)
                self.assertEqual(e.outcome,"ACCEPT")
                self.assertTrue(all(v==0 for _,v in e.tape))
                r=crosscheck(load("reverse_scan"),bits,n+1,n-1)
                self.assertEqual(r.outcome,"ACCEPT")
                self.assertEqual([v for h,v in r.tape if 0<=h<n],[SYM[x] for x in bits])
                count+=4
        self.assertEqual(count,252)
    def test_seeded_generated_tables(self):
        rng=random.Random(1317)
        count=0
        for i in range(100):
            rules=[]
            for q in range(3):
                for a in ALPHABET:
                    if rng.random()<.8:rules.append((q,a,rng.randrange(5),rng.choice(ALPHABET),rng.choice(tuple(DIRECTION))))
            m=Machine(rng.randrange(5),(3,),(4,),tuple(rules))
            self.assertEqual(deserialize(serialize(m)),m)
            crosscheck(m,"".join(rng.choice(ALPHABET) for _ in range(rng.randrange(10))),rng.randrange(51),rng.randint(-3,3))
            count+=1
        self.assertEqual(count,100)
    def test_edges(self):
        p=load("parity")
        self.assertEqual(crosscheck(p,"1",0).outcome,"STEP_LIMIT")
        self.assertEqual(crosscheck(p,"1",1).outcome,"STEP_LIMIT")
        self.assertEqual(crosscheck(p,"1",2).outcome,"REJECT")
        self.assertEqual(crosscheck(p,"1□1",3).outcome,"REJECT")
        self.assertEqual(crosscheck(Machine(0,(),(),()),"",0).outcome,"UNDEFINED_HALT")
        self.assertEqual(crosscheck(Machine(99,(99,),(),()),"",0).outcome,"ACCEPT")
        loop=Machine(0,(),(),((0,"□",0,"□","S"),))
        self.assertEqual(crosscheck(loop,"",MAX_STEPS).outcome,"STEP_LIMIT")
        self.assertEqual(crosscheck(load("complement"),"1"*MAX_TAPE,MAX_TAPE+1).outcome,"ACCEPT")
        for s in [-1,MAX_STEPS+1,True]:
            with self.assertRaises(ValueError):run(p,"0",s)
            with self.assertRaises(ValueError):run_g(p,"0",s)
        for s in ["2","1"*4097]:
            with self.assertRaises(ValueError):run(p,s,1)
            with self.assertRaises(ValueError):run_g(p,s,1)
if __name__=="__main__":unittest.main()
