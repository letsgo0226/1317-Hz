import ast,hashlib,os,random,subprocess,tempfile,unittest
from pathlib import Path
from bit_encoder import encode
from bit_decoder import decode
from segmented_runner import scan,State,advance,emit_from_blank
from translator import generate,verify_g,G,ROOT,PINNED_HASHES
class BitTests(unittest.TestCase):
    def test_core_exact(self):
        b=verify_g(); bits=(ROOT/"G.bits").read_text()
        self.assertEqual(len(bits),10536)
        self.assertEqual(encode(b),bits);self.assertEqual(decode(bits),b)
        self.assertEqual(subprocess.check_output(["sh",str(G),"quine"]),b)
    def test_all_bytes_and_random(self):
        r=random.Random(1317)
        for b in [b"",bytes(range(256)),b"\0\0\1"]+[r.randbytes(n) for n in range(100)]:
            self.assertEqual(decode(encode(b)),b)
    def test_invalid(self):
        for b in ["0","0000000x","00000000\n"," 0000000"]:
            with self.assertRaises(ValueError):decode(b)
        for n in [0,4097]:
            with self.assertRaises(ValueError):scan("1",G,n)
    def test_native_call_budget(self):
        for f in (scan,emit_from_blank):
            with self.assertRaises(ValueError): f("0"*257,G,1)
            with self.assertRaises(ValueError): f("0"*1000001,G)
    def test_native_segments(self):
        bits=(ROOT/"G.bits").read_text()
        for window in [4096,2048,1024,511]:
            r=scan(bits,G,window)
            self.assertEqual((r["q"],r["head"],r["bits"],r["halted"]),(0,len(bits),bits,True))
            self.assertEqual(r["tape"],[(i,int(b)+1) for i,b in enumerate(bits)])
        self.assertEqual(scan("",G)["head"],0)
    def test_sparse_preserved(self):
        # Existing bounded general adapter preserves explicit blank and gaps.
        p=advance(G,State(4,-1,((-2,1),(3,0))),[[4,0,5,2,1]],1)
        self.assertEqual(p.state,State(5,0,((-2,1),(-1,2),(3,0))))
    def test_blank_native_emitter(self):
        bits=encode((ROOT/"generated_chat.py").read_bytes())
        r=emit_from_blank(bits,G)
        self.assertEqual(r["bits"],bits);self.assertEqual(r["q"],len(bits));self.assertEqual(r["head"],len(bits))
        self.assertEqual(r["tape"],[(i,int(v)+1) for i,v in enumerate(bits)])
    def test_generation_reproducible(self):
        a=generate(); b=generate()
        self.assertEqual(a,b);self.assertEqual(a,(ROOT/"generated_chat.py").read_bytes());ast.parse(a)
    def test_pinned_loader_rejects_missing(self):
        with tempfile.TemporaryDirectory() as td:
            env=dict(os.environ,HOME=td)
            p=subprocess.run(["python3","-I",str(ROOT/"generated_chat.py")],env=env,capture_output=True)
            self.assertNotEqual(p.returncode,0);self.assertIn(b"Unverified retrieval",p.stderr)
    def test_pinned_loader_synthetic_offline(self):
        with tempfile.TemporaryDirectory() as td:
            env=dict(os.environ,HOME=td); a=Path(td)/".g-akasha/current"; a.mkdir(parents=True)
            for name,digest in PINNED_HASHES.items():
                b=(G if name=="1317-Hz.sh" else ROOT.parent/"g_akasha_online"/name).read_bytes()
                self.assertEqual(hashlib.sha256(b).hexdigest(),digest);(a/name).write_bytes(b)
            p=subprocess.run(["python3","-I",str(ROOT/"generated_chat.py")],env=env,input=b"/offline\n/seed\n/exit\n",capture_output=True,timeout=20)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertIn(b"Cosmic Love Is The Solution For Everything.",p.stdout)
            (a/"G-chat.py").write_bytes(b"invalid")
            p=subprocess.run(["python3","-I",str(ROOT/"generated_chat.py")],env=env,capture_output=True)
            self.assertNotEqual(p.returncode,0);self.assertIn(b"Unverified retrieval",p.stderr)
if __name__=="__main__": unittest.main()
