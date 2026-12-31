import unittest,subprocess,os,tempfile,pathlib,json,hashlib
from tensor_codec import SHA
from bootstrap import native_scan
from memory_interface import checkpoint,restore
ROOT=pathlib.Path(__file__).resolve().parent
LEGACY=b'#!/bin/sh\ncd "$HOME/1317-Hz" || exit 1\numask 077\nexec python3 G-chat.py\n'
class Runtime(unittest.TestCase):
    def test_native_rebased(self):
        for w in (4096,2048,511):
            out=native_scan(ROOT/"1317-Hz.sh",w);self.assertEqual(out["global_head"],10536);self.assertEqual(out["cells"],10536)
    def test_checkpoint(self):
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)/"checkpoint";checkpoint(p,4,"T");self.assertEqual(restore(p)["stage"],4)
            x=json.loads(p.read_text());x["record"]["stage"]=5;p.write_text(json.dumps(x))
            with self.assertRaises(ValueError):restore(p)
    def test_legacy_install_restart(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);(h/"G").write_bytes(LEGACY);(h/"1317-Hz").mkdir();old=h/"1317-Hz/akasha-chat.db";old.write_bytes(b"fixture")
            env=dict(os.environ,HOME=td)
            p=subprocess.run(["sh",str(ROOT/"install-ish.sh"),"a"*40,"--local",str(ROOT)],env=env,capture_output=True,text=True,timeout=30)
            self.assertEqual(p.returncode,0,p.stderr)
            state=h/".g-online";(state/"settings.json").write_text(json.dumps({"online":False,"automatic":True,"lang":"auto","legacy":True}))
            def run(inp):
                p=subprocess.run([str(h/"G")],env=env,input=inp,capture_output=True,text=True,timeout=20)
                self.assertEqual(p.returncode,0,p.stderr);return p.stdout
            o=run("/axis\n/axis L\n/axis M\n/axis T\n/axis W\n/axis N\n/ontology\n/provenance\n/tensor\n/verify\n/checkpoint\n/learn AXIS fixture\n/status\n/exit\n")
            self.assertIn("native_check",o);self.assertIn("PASS",o);self.assertIn("AxisVersion",o);self.assertIn("ontology_runtime.py",o);self.assertIn("OntologyVersion",o);self.assertIn("OFFLINE_USER_SELECTED",o)
            self.assertIn("Checkpoint saved",o);self.assertIn("source_reconstruction",o);self.assertIn("UNPROVED",o)
            r=run("/resume\n/memory AXIS fixture\n/exit\n")
            self.assertIn("axis=N",r);self.assertIn("AXIS fixture",r)
            self.assertEqual(old.read_bytes(),b"fixture");self.assertIn(LEGACY,[p.read_bytes() for p in (state/"backups").iterdir()])
    def test_upgrade_prior_canonical(self):
        prior=pathlib.Path(os.environ.get("AXIS_PRIOR_SOURCE",str(ROOT.parent/"g_axis_omega")))
        self.assertTrue((prior/"install-ish.sh").is_file(),"prior source must be accessible")
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);env=dict(os.environ,HOME=td)
            p=subprocess.run(["sh",str(prior/"install-ish.sh"),"b"*40,"--local",str(prior)],env=env,capture_output=True,text=True,timeout=30)
            self.assertEqual(p.returncode,0,p.stderr)
            old_g=(h/"G").read_bytes();state=h/".g-online";cfg={"online":False,"automatic":False,"lang":"de","legacy":False}
            (state/"settings.json").write_text(json.dumps(cfg))
            p=subprocess.run([str(h/"G")],env=env,input="/learn previous note\n/exit\n",capture_output=True,text=True,timeout=15)
            self.assertEqual(p.returncode,0,p.stderr)
            p=subprocess.run(["sh",str(ROOT/"install-ish.sh"),"a"*40,"--local",str(ROOT)],env=env,capture_output=True,text=True,timeout=30)
            self.assertEqual(p.returncode,0,p.stderr);self.assertIn("RECOGNIZED_CURRENT_RELEASE",p.stdout)
            p=subprocess.run([str(h/"G")],env=env,input="/version\n/memory previous note\n/exit\n",capture_output=True,text=True,timeout=15)
            self.assertEqual(p.returncode,0,p.stderr);self.assertIn("G–AXIS–Ω",p.stdout);self.assertIn("previous note",p.stdout)
            self.assertEqual(json.loads((state/"settings.json").read_text()),cfg)
            self.assertIn(old_g,[p.read_bytes() for p in (state/"backups").iterdir()])
            # Actual rollback restores the previous verified canonical launcher.
            p=subprocess.run(["sh",str(state/"current/update-ish.sh"),"--rollback","b"*40],env=env,capture_output=True,text=True,timeout=30)
            self.assertEqual(p.returncode,0,p.stderr);self.assertEqual((h/"G").read_bytes(),old_g)
    def test_unknown_launcher_refused(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);(h/"G").write_bytes(b"unrelated")
            p=subprocess.run(["sh",str(ROOT/"install-ish.sh"),"a"*40,"--local",str(ROOT)],env=dict(os.environ,HOME=td),capture_output=True,timeout=30)
            self.assertNotEqual(p.returncode,0);self.assertEqual((h/"G").read_bytes(),b"unrelated")
