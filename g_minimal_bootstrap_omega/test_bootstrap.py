import itertools,json,os,pathlib,shutil,subprocess,tempfile,unittest
import bootstrap as b
HERE=pathlib.Path(__file__).resolve().parent; ROOT=HERE.parent

class NativeTests(unittest.TestCase):
    def test_original(self): self.assertEqual(b.native_check()[0],7)
    def test_capsule(self):
        r=b.capsule_check()
        self.assertEqual(r["bytes"],1698);self.assertEqual(r["loader_bytes"],381)
        self.assertLess(r["bytes"],(ROOT/"g_bootstrap_omega/capsule.sh").stat().st_size)
    def test_capsule_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/"bad.sh";p.write_bytes((HERE/"capsule.sh").read_bytes().replace(b"import sys",b"import xxx",1))
            r=subprocess.run(["sh",str(p),"omega"],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertNotIn(b"True",r.stdout)
    def test_finite_roundtrips(self):
        for n in range(5):
            for x in itertools.product((1,2),repeat=n):
                self.assertEqual(b.transcode(b.transcode(list(x)),True),list(x))
    def test_max_tape(self):
        x=[1,2]*64;self.assertEqual(b.transcode(b.transcode(x),True),x)
    def test_invalid_tape(self):
        for x in ([0],[3],[True],[1.0],[1]*129):
            with self.assertRaises(ValueError): b.transcode(x)
        for x in ([0],[1],[2]):
            with self.assertRaises(ValueError): b.transcode(x,True)
    def test_verified_akasha_interface(self):
        self.assertEqual(b.akasha_check(ROOT/"g_akasha_online")["manifest_sha256"],b.AKASHA_HASH)
    def test_manifest_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t);(p/"SHA256SUMS").write_text("fake")
            with self.assertRaises(ValueError): b.akasha_check(p)
class InstallTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); d=pathlib.Path(self.t.name)
        self.home=d/"home";self.home.mkdir();self.env=dict(os.environ,HOME=str(self.home))
        a=d/"a";a.mkdir()
        for line in (ROOT/"g_akasha_online/SHA256SUMS").read_text().splitlines():
            _,name=line.split("  ",1);shutil.copy(ROOT/"1317-Hz.sh" if name=="1317-Hz.sh" else ROOT/"g_akasha_online"/name,a/name)
        shutil.copy(ROOT/"g_akasha_online/SHA256SUMS",a/"SHA256SUMS")
        p=subprocess.run(["sh",str(ROOT/"g_akasha_online/install-ish.sh"),"1"*40,"--local",str(a)],env=self.env,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        p=subprocess.run(["sh",str(self.home/"G")],input="/learn synthetic\n/exit\n",env=self.env,capture_output=True,text=True)
        self.assertEqual(p.returncode,0)
        self.db=self.home/".g-akasha/memory.sqlite3";self.before=self.db.read_bytes()
        self.old=self.home/".g-bootstrap/current";self.old.mkdir(parents=True);(self.old/"sentinel").write_text("preserve")
        self.pkg=d/"pkg";self.pkg.mkdir()
        for line in (HERE/"SHA256SUMS").read_text().splitlines():
            _,name=line.split("  ",1);shutil.copy(HERE/name,self.pkg/name)
        shutil.copy(HERE/"SHA256SUMS",self.pkg/"SHA256SUMS")
    def tearDown(self): self.t.cleanup()
    def install(self,c):
        return subprocess.run(["sh",str(HERE/"install-ish.sh"),str(c)*40,"--local",str(self.pkg)],env=self.env,capture_output=True,text=True,timeout=40)
    def test_repeat_and_prior_memory(self):
        for c in (2,2,3):
            p=self.install(c);self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        self.assertEqual(self.db.read_bytes(),self.before)
        self.assertEqual((self.old/"sentinel").read_text(),"preserve")
        self.assertEqual(os.readlink(self.home/".g-bootstrap/minimal/current"),"releases/"+"3"*40)
    def test_tamper_keeps_current(self):
        self.assertEqual(self.install(2).returncode,0)
        (self.pkg/"capsule.sh").write_text("tampered")
        self.assertNotEqual(self.install(3).returncode,0)
        self.assertEqual(os.readlink(self.home/".g-bootstrap/minimal/current"),"releases/"+"2"*40)
        self.assertEqual(self.db.read_bytes(),self.before)
if __name__=="__main__": unittest.main(verbosity=2)
