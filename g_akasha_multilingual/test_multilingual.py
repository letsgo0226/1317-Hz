import json,os,pathlib,shutil,subprocess,sys,tempfile,unittest
from unittest.mock import patch
import locale_tools as loc
import multilingual as m
import multilingual_web as w
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parent
class LanguageTests(unittest.TestCase):
    def test_arbitrary_explicit(self):
        for c in ("de","fr","ja","el","la","ar","he","ja","fiu-vro","simple","pt"):
            self.assertEqual(loc.edition(c),c)
        self.assertEqual(loc.edition("ZH-TW"),"zh")
    def test_bad_host(self):
        for x in ("localhost","127.0.0.1","de.wikipedia.org","en/../../../","en:443","en@localhost","-en","auto","www","zh--tw","こんにちは"):
            with self.assertRaises(ValueError):loc.edition(x)
    def test_heuristics(self):
        for s,l in [("日本語かな","ja"),("한글","ko"),("哲學","zh"),("φιλοσοφία","el"),("философия","ru"),("فلسفة","ar"),("שלום","he"),("दर्शन","hi"),("ปรัชญา","th"),("philosophie","en")]:
            self.assertEqual(loc.guess(s)[0],l)
        self.assertEqual(loc.choose("fr","哲學")[0],"fr")
    def test_unicode_normalization(self):
        for x,y in [("café","CAFE\u0301"),("Straße","STRASSE"),("Ὀδυσσεύς","ὈΔΥΣΣΕΎΣ"),("哲學","哲學"),("مرحبا","مرحبا"),("日本語","日本語")]:
            self.assertEqual(loc.key(x),loc.key(y))
        self.assertEqual(loc.clean("a\u200cb\u200dc\x1b"),"a\u200cb\u200dc")
    def test_wiki_edition_and_source(self):
        with patch.object(w.w,"fetch",return_value=("https://fr.wikipedia.org/w/api.php","application/json",json.dumps({"query":{"pages":[{"pageid":123,"title":"Philosophie","extract":"texte"}]}}))) as f:
            rows=w.wiki("fr","philosophie")
            self.assertIn("https://fr.wikipedia.org/",f.call_args.args[0])
            self.assertEqual(rows[0]["source"],"https://fr.wikipedia.org/?curid=123")
            self.assertEqual(rows[0]["edition"],"fr")
    def test_xref_not_translation(self):
        response={"pages":[{"pageid":1,"title":"Kant","langlinks":[{"lang":"zh","title":"伊曼努爾·康德"},{"lang":"ja","title":"wrong"}]}]}
        with patch.object(w,"api",return_value=("https://de.wikipedia.org",response)):
            rows=w.xref("de","zh","Kant")
            self.assertEqual(len(rows),1)
            self.assertIn("not sentence translation",rows[0]["text"])
            self.assertIn("https://zh.wikipedia.org/wiki/",rows[0]["source"])
    def test_search_fallback(self):
        with patch.object(w.w,"fetch",side_effect=ValueError("blocked")),patch.object(w,"wiki",return_value=[{"source":"fr wiki"}]) as v:
            r=w.search("fr","test")
            self.assertIn("fallback (fr)",r["provider"])
            v.assert_called_once_with("fr","test",True)
class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.db=pathlib.Path(self.t.name)/"m.sqlite"
        self.m=m.MultiMemory(self.db)
    def tearDown(self):self.m.close();self.t.cleanup()
    def test_preserves_old_bytes(self):
        original="Straße CAFE\u0301 哲學 العربية"
        self.m.learn(original)
        self.assertEqual(self.m.search("café")[0]["text"],original)
        self.assertEqual(len(self.m.search("STRASSE")),1)
        self.assertEqual(len(self.m.search("عربية")),1)
        self.assertEqual(len(self.m.search("%")),0)
        old=m.base.Memory(self.db)
        try:self.assertEqual(old.search()[0]["text"],original)
        finally:old.close()
    def test_offline_and_consent(self):
        calls=[]
        def network(*a):calls.append(a);return {"provider":"test","records":[]}
        chat=m.Chat(self.m,ask=lambda _:"n",multinetwork=network)
        chat.handle("/lang fr");chat.handle("private note")
        self.assertEqual(calls,[])
        chat.handle("/wiki philosophie")
        self.assertEqual(calls,[("wiki","fr","","philosophie")])
        chat.handle("/offline");chat.handle("/xref de Kant");chat.handle("/search philosophie")
        self.assertEqual(len(calls),1)
    def test_xref_command(self):
        calls=[]
        def network(*a):calls.append(a);return {"provider":"test","records":[]}
        chat=m.Chat(self.m,multinetwork=network);chat.handle("/lang de");chat.handle("/xref zh Kant")
        self.assertEqual(calls,[("xref","de","zh","Kant")])
class InstallTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();r=pathlib.Path(self.t.name);self.home=r/"home";self.home.mkdir()
        self.env=dict(os.environ,HOME=str(self.home));self.pkg=r/"pkg";self.pkg.mkdir()
        for line in (HERE/"SHA256SUMS").read_text().splitlines():
            _,n=line.split("  ",1);p=HERE/n
            if not p.exists():p=ROOT/"1317-Hz.sh" if n=="1317-Hz.sh" else ROOT/"g_akasha_online"/n
            shutil.copy(p,self.pkg/n)
        shutil.copy(HERE/"SHA256SUMS",self.pkg/"SHA256SUMS")
        (self.home/"G").write_text("old launcher")
        self.db=self.home/".g-akasha/memory.sqlite3";old=m.base.Memory(self.db);old.learn("哲學 café");old.close()
        self.data=self.db.read_bytes()
    def tearDown(self):self.t.cleanup()
    def install(self,c):
        return subprocess.run(["sh",str(HERE/"install-ish.sh"),c*40,"--local",str(self.pkg)],env=self.env,capture_output=True,text=True,timeout=30)
    def test_repeat_and_existing_memory(self):
        for c in ("1","1","2"):
            p=self.install(c);self.assertEqual(p.returncode,0,p.stdout+p.stderr)
            self.assertEqual(self.db.read_bytes(),self.data)
            self.assertEqual((self.home/"G").read_text(),"old launcher")
        p=subprocess.run(["sh",str(self.home/"G-multi")],input="/lang de\n/offline\n/memory CAFÉ\n/omega\n/exit\n",env=self.env,text=True,capture_output=True,timeout=30)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr);self.assertIn("哲學 café",p.stdout);self.assertIn("True",p.stdout)
    def test_tamper_no_switch(self):
        self.assertEqual(self.install("1").returncode,0);(self.pkg/"multilingual.py").write_text("tampered")
        self.assertNotEqual(self.install("2").returncode,0)
        self.assertEqual(os.readlink(self.home/".g-akasha-multi/current"),"releases/"+"1"*40)
if __name__=="__main__":unittest.main(verbosity=2)
