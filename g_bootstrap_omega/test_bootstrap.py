import hashlib,itertools,json,os,shutil,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import bootstrap as b

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
class BootstrapTests(unittest.TestCase):
    def test_core_and_reconstructed_execution(self):
        self.assertEqual(len(b.verify_core()),1317)
        self.assertEqual(b.reconstruct(),{"bytes":1317,"sha256":b.CORE_SHA,"executed":True})
    def test_invalid_core_preexecution(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"G";p.write_bytes(b"exit 0")
            with self.assertRaises(ValueError): b.call(p,"omega")
    def test_capsule_size_and_execution(self):
        self.assertEqual(b.capsule_measurement()["bytes"],1805)
        self.assertEqual(subprocess.check_output(["sh",str(HERE/"capsule.sh"),"omega"],stderr=subprocess.DEVNULL),b"True\n")
    def test_capsule_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"capsule.sh"; raw=(HERE/"capsule.sh").read_bytes()
            p.write_bytes(raw.replace(b"import sys",b"import xyz",1))
            q=subprocess.run(["sh",str(p),"omega"],capture_output=True)
            self.assertNotEqual(q.returncode,0)
            self.assertNotIn(b"True",q.stdout)
    def test_codec_512(self):
        # Every one-byte value and prefixed-zero variant.
        for n in range(256):
            for x in (bytes([n]),bytes([0,n])):
                self.assertEqual(b.decode(b.encode(x)),x)
        self.assertEqual(b.decode(b.encode(b"")),b"")
    def test_marker_prefixes(self):
        for n in range(8):
            result=b.descriptors(budget=n)
            self.assertEqual(result["labels"],b.NAMES[:n])
            self.assertEqual(result["native_output"][3],n==7)
    def test_native_gate_80(self):
        for flags in itertools.product((False,True),repeat=4):
            for steps in range(5):
                self.assertEqual(b.gate(flags,budget=steps),all(flags) and steps==4)
            self.assertFalse(b.gate(flags,revoked=True))
    def test_gate_malformed(self):
        for x in ([True]*3,[True]*5,[True]*3+[1],[True]*3+[None]):
            self.assertFalse(b.gate(x))
        with patch.object(b,"native_run",side_effect=AssertionError("must not execute")):
            self.assertFalse(b.gate([True]*4,revoked=True))
    def test_interface(self):
        self.assertEqual(b.akasha_check(ROOT/"g_akasha_online")["manifest_sha256"],b.AKASHA_MANIFEST)
    def test_bounded_checkpoint_resume(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ck.json"; a=ROOT/"g_akasha_online";s=b.initial()
            for n in range(7):
                self.assertEqual(b.advance(s,a,False),s)
                self.assertEqual(b.advance(s,a,True,True),s)
                s=b.advance(s,a,True)
                b.save(p,s)
                self.assertEqual(b.resume(p,a),s)
                self.assertEqual(s["core_sha256"],b.CORE_SHA)
                self.assertEqual(s["policy"],b.POLICY)
            self.assertEqual(s["completed"],list(b.STAGES))
            self.assertEqual(b.advance(s,a,True),s)
    def test_checkpoint_mutation_rejected(self):
        s=b.initial();x=b.seal(s);x["payload"]["core_sha256"]="0"*64
        with self.assertRaises(ValueError): b.unseal(x)
    def test_checkpoint_rehash_not_authorization(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ck.json";s=b.advance(b.initial(),ROOT/"g_akasha_online",True)
            s["evidence"][0]["bytes"]=999
            p.write_bytes(b.canonical(b.seal(s)))
            with self.assertRaises(ValueError): b.resume(p,ROOT/"g_akasha_online")
    def test_unknown_policy_rejected(self):
        s=b.initial();s["policy"]["self_authorization"]=True
        with self.assertRaises(ValueError): b.validate_state(s)
    def test_invalid_table_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.tm"; v=json.loads(b.TABLE.read_text()); v["gate"][0][2]=99;p.write_text(json.dumps(v))
            with patch.object(b,"TABLE",p):
                with self.assertRaises(ValueError): b.table()
class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.d=Path(self.t.name);self.home=self.d/"home";self.home.mkdir()
        self.env=dict(os.environ,HOME=str(self.home))
        a=self.d/"a";a.mkdir()
        for line in (ROOT/"g_akasha_online/SHA256SUMS").read_text().splitlines():
            _,name=line.split("  ",1)
            shutil.copy(ROOT/"1317-Hz.sh" if name=="1317-Hz.sh" else ROOT/"g_akasha_online"/name,a/name)
        shutil.copy(ROOT/"g_akasha_online/SHA256SUMS",a/"SHA256SUMS")
        p=subprocess.run(["sh",str(ROOT/"g_akasha_online/install-ish.sh"),"1"*40,"--local",str(a)],env=self.env,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        p=subprocess.run(["sh",str(self.home/"G")],input="/learn private synthetic note\n/exit\n",env=self.env,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        self.db=self.home/".g-akasha/memory.sqlite3";self.before=self.db.read_bytes()
        self.pkg=self.d/"pkg";self.pkg.mkdir()
        for line in (HERE/"SHA256SUMS").read_text().splitlines():
            _,name=line.split("  ",1);shutil.copy(HERE/name,self.pkg/name)
        shutil.copy(HERE/"SHA256SUMS",self.pkg/"SHA256SUMS")
    def tearDown(self): self.t.cleanup()
    def install(self,n):
        return subprocess.run(["sh",str(HERE/"install-ish.sh"),str(n)*40,"--local",str(self.pkg)],env=self.env,capture_output=True,text=True,timeout=40)
    def test_install_repeat_and_preserve(self):
        for n in (2,2,3):
            p=self.install(n); self.assertEqual(p.returncode,0,p.stdout+p.stderr)
            self.assertEqual(self.db.read_bytes(),self.before)
        root=self.home/".g-bootstrap";self.assertEqual(os.readlink(root/"current"),"releases/"+"3"*40)
        self.assertEqual(json.loads((root/"checkpoint.json").read_bytes())["payload"]["completed"],list(b.STAGES))
        p=subprocess.run(["sh",str(self.home/"G")],input="/offline\n/memory\n/exit\n",env=self.env,capture_output=True,text=True)
        self.assertIn("private synthetic note",p.stdout)
    def test_tamper_failure_preserves_active(self):
        self.assertEqual(self.install(2).returncode,0)
        (self.pkg/"bootstrap.py").write_text("tampered")
        self.assertNotEqual(self.install(3).returncode,0)
        self.assertEqual(os.readlink(self.home/".g-bootstrap/current"),"releases/"+"2"*40)
        self.assertEqual(self.db.read_bytes(),self.before)
if __name__=="__main__": unittest.main(verbosity=2)
