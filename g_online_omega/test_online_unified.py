import hashlib,json,os,pathlib,sqlite3,subprocess,sys,tempfile,unittest
from unittest.mock import patch
import online,migrate
ROOT=pathlib.Path(__file__).resolve().parent
COMMIT="a"*40
class FakeMemory:
    def __init__(self):self.notes={}
    def search(self,q=""):return [{"text":v,"source":"LOCAL","status":"UNVERIFIED"} for k,v in self.notes.items() if q in k]
    def learn(self,v,*args):self.notes[v]=v
    def clear(self):self.notes.clear()
class Tests(unittest.TestCase):
    def chat(self,**kwargs):
        self.sent=[];self.saved=[]
        def net(c,l,t,q):
            self.sent.append((c,l,t,q));return {"provider":"SYNTHETIC","records":[{"text":"fixture","source":"https://example.org/","status":"SYNTHETIC"}]}
        return online.Chat(FakeMemory(),ask=lambda _: "n",net=net,check=lambda:"https://example.org/",config=online.DEFAULT,save=lambda c:self.saved.append(dict(c)),**kwargs)
    def test_T01_status_https(self):
        c=self.chat();s=json.loads(c.status());self.assertEqual(s["mode"],"ONLINE_READY");self.assertIsNotNone(s["LastNetworkProbe"])
    def test_T02_offline_preference(self):
        c=self.chat();c.handle("/offline");c.handle("Kant");self.assertEqual(self.sent,[]);self.assertFalse(self.saved[-1]["online"])
        c2=online.Chat(FakeMemory(),check=lambda:self.fail("network on offline restart"),config=self.saved[-1])
        self.assertEqual(c2.mode,"OFFLINE_USER_SELECTED")
    def test_T03_online_probe_failure(self):
        c=self.chat();c.check=lambda:(_ for _ in ()).throw(OSError("private detail"));c.handle("/online")
        self.assertEqual(c.mode,"ONLINE_UNAVAILABLE");self.assertNotIn("private detail",c.status())
    def test_T04_known_public_queries(self):
        c=self.chat()
        for q in ["What is philosophy?","什麼是哲學？","Was ist Philosophie?","哲学とは何ですか？"]:c.handle(q)
        self.assertEqual([r[3] for r in self.sent],["What is philosophy?","什麼是哲學？","Was ist Philosophie?","哲学とは何ですか？"])
    def test_T05_private_unconfirmed(self):
        c=self.chat()
        for q in ["my address 123","Kant password","/search secret note","/web https://example.org/private"]:c.handle(q)
        self.assertEqual(self.sent,[])
    def test_T06_local_memory_first(self):
        c=self.chat();c.handle("/learn Kant");self.assertIn("Kant",c.handle("Kant"));self.assertEqual(self.sent,[])
    def test_T07_language_and_xref(self):
        c=self.chat()
        for lang in ["zh-Hant","zh-Hans","en","ja","ko","de","fr","es","ar"]:c.handle("/lang "+lang)
        c.handle("/xref de Kant");self.assertEqual(self.sent[-1],("xref","ar","de","Kant"))
    def test_T08_confirmed_web_api(self):
        c=self.chat();c.ask=lambda _:"y"
        c.handle("/web https://example.org/");c.handle("/api https://api.github.com/repos/letsgo0226/1317-Hz")
        self.assertEqual([r[0] for r in self.sent],["web","api"])
    def test_T09_auto_off(self):
        c=self.chat();c.handle("/auto off");c.handle("Kant");self.assertEqual(self.sent,[])
    def test_T10_rate_limit_stops_session(self):
        c=self.chat();c.net=lambda *a:(_ for _ in ()).throw(ValueError("HTTP status 429"));c.handle("Kant")
        self.assertEqual(c.mode,"ONLINE_UNAVAILABLE");self.assertTrue(c.rate_limited)
        c.check=lambda:self.fail("probe after rate limit");c.handle("/testnet");c.handle("/online")
    def test_T11_ssrf(self):
        for url in ["http://example.org","https://127.0.0.1/","https://example.org/?token=abc"]:
            with self.assertRaises(ValueError):
                if "127." in url:online.w.resolve("127.0.0.1")
                else:online.w.validate(url)
    def test_T12_core(self):
        online.selftest()
    def install(self,home,expect=0,source=ROOT):
        p=subprocess.run(["sh",str(ROOT/"install-ish.sh"),COMMIT,"--local",str(source)],env=dict(os.environ,HOME=str(home)),capture_output=True,text=True,timeout=25)
        if expect==0:self.assertEqual(p.returncode,0,p.stderr)
        else:self.assertNotEqual(p.returncode,0)
        return p
    def test_T13_fresh_install(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);self.install(h)
            self.assertTrue((h/"G").is_file());self.assertEqual(os.readlink(h/".g-online/current"),"releases/"+COMMIT)
    def test_T14_known_offline_launcher_preservation(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);(h/"G").write_bytes(migrate.LEGACY[0]);d=h/"1317-Hz";d.mkdir()
            (d/"akasha-chat.db").write_bytes(b"SYNTHETIC_OLD_CONTENT")
            p=self.install(h);self.assertIn("RECOGNIZED_LEGACY",p.stdout)
            self.assertEqual((d/"akasha-chat.db").read_bytes(),b"SYNTHETIC_OLD_CONTENT")
            self.assertIn(migrate.LEGACY[0],[p.read_bytes() for p in (h/".g-online/backups").iterdir()])
    def test_T15_unknown_launcher_refusal(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);(h/"G").write_bytes(b"UNRELATED_PRIVATE_SENTINEL")
            p=self.install(h,1);self.assertEqual((h/"G").read_bytes(),b"UNRELATED_PRIVATE_SENTINEL");self.assertNotIn("UNRELATED_PRIVATE_SENTINEL",p.stdout+p.stderr)
    def test_T16_legacy_db_lookup_readonly(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);(h/".g-online").mkdir();(h/"1317-Hz").mkdir();p=h/"1317-Hz/akasha-chat.db"
            conn=sqlite3.connect(p);conn.execute("CREATE TABLE knowledge(q TEXT PRIMARY KEY,a TEXT)");conn.execute("INSERT INTO knowledge VALUES ('fixture q','fixture a')");conn.commit();conn.close()
            digest=hashlib.sha256(p.read_bytes()).hexdigest()
            with patch.object(online,"HOME",h),patch.object(online,"STATE",h/".g-online"):
                m=online.Memory();r=m.search("fixture");m.close()
            self.assertIn("fixture a",r[0]["text"]);self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),digest)
    def test_T17_offline_real_restart(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);self.install(h);state=h/".g-online";(state/"settings.json").write_text(json.dumps({"online":False,"automatic":True,"lang":"auto"}))
            p=subprocess.run([str(h/"G")],env=dict(os.environ,HOME=td),input="/learn durable fixture\n/omega\n/exit\n",capture_output=True,text=True,timeout=10);self.assertEqual(p.returncode,0);self.assertIn("True",p.stdout)
            p=subprocess.run([str(h/"G")],env=dict(os.environ,HOME=td),input="/memory durable fixture\n/status\n/exit\n",capture_output=True,text=True,timeout=10);self.assertIn("durable fixture",p.stdout);self.assertIn("OFFLINE_USER_SELECTED",p.stdout)
    def test_T18_tampered_manifest_refused(self):
        import shutil
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);s=h/"src";shutil.copytree(ROOT,s,ignore=shutil.ignore_patterns("__pycache__"));(s/"online.py").write_text("tampered")
            home=h/"home";home.mkdir();self.install(home,1,s);self.assertFalse((home/"G").exists())
    def test_T19_rollback_after_activation(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);root=h/".g-online";(h/"G").write_bytes(migrate.LEGACY[0])
            manifest=hashlib.sha256((ROOT/"SHA256SUMS").read_bytes()).hexdigest()
            with patch.object(migrate,"HOME",h),patch.object(migrate,"ROOT",root),patch.object(migrate.subprocess,"run",side_effect=[None,subprocess.CalledProcessError(1,["fixture"])]):
                with self.assertRaises(subprocess.CalledProcessError):migrate.activate(ROOT,COMMIT,manifest)
            self.assertEqual((h/"G").read_bytes(),migrate.LEGACY[0]);self.assertFalse((root/"current").exists())
    def test_T20_same_release_reinstall(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);self.install(h);self.install(h);self.assertTrue((h/"G").exists())
    def test_T21_symlink_launcher_refused(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);(h/"other").write_bytes(migrate.LEGACY[0]);(h/"G").symlink_to(h/"other");self.install(h,1);self.assertTrue((h/"G").is_symlink())
    def test_memory_governance(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);(h/".g-online").mkdir()
            with patch.object(online,"HOME",h),patch.object(online,"STATE",h/".g-online"):
                m=online.Memory()
                c=online.Chat(m,ask=lambda _:"y",config={**online.DEFAULT,"online":False},save=lambda _:None)
                c.handle("/learn fixture");ident=m.search("fixture")[0]["id"]
                c.handle("/correct "+str(ident)+" updated")
                self.assertEqual(m.search("updated")[0]["text"],"updated")
                c.handle("/export");self.assertIn("updated",(h/".g-online/notes-export.json").read_text())
                c.handle("/forget "+str(ident));self.assertEqual(m.search("updated"),[])
                c.handle("/legacy off");self.assertFalse(m.legacy)
                m.close()
    def test_runtime_tamper_refusal(self):
        with tempfile.TemporaryDirectory() as td:
            h=pathlib.Path(td);self.install(h)
            (h/".g-online/current/online.py").write_text("raise Exception('SHOULD_NOT_RUN')")
            p=subprocess.run([str(h/"G"),"--selftest"],env=dict(os.environ,HOME=td),capture_output=True,text=True)
            self.assertNotEqual(p.returncode,0);self.assertNotIn("SHOULD_NOT_RUN",p.stderr+p.stdout)
    def test_T22_probe_and_source_status(self):
        c=self.chat();r=c.handle("/wiki Kant");self.assertIn("https://example.org/",r);self.assertIn("SYNTHETIC",r)
if __name__=="__main__":unittest.main(verbosity=2)
