import importlib.util
import itertools
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE=pathlib.Path(__file__).resolve().parent
CORE=HERE.parent/"1317-Hz.sh"
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
chat=module(HERE/"G-chat.py","g_chat")
web=module(HERE/"G-web.py","g_web")
chat.CORE=CORE

class CoreTests(unittest.TestCase):
    def test_core(self): chat.verify_core()
    def test_codec(self):
        for s in ["", "abc","\x00", "哲學🐬🌌","a"*1000]:
            self.assertEqual(chat.decode(chat.encode(s)),s)
    def test_invalid_encoding(self):
        for x in ("-1","0x0","0x02","0x01ff", "abc"):
            with self.subTest(x=x), self.assertRaises(ValueError): chat.decode(x)
    def test_native(self):
        self.assertEqual(json.loads(chat.native_run('[0,0,[1],[[0,1,1,2,1]],1]')), [1,1,[[0,2]],True])
    def test_native_budget(self):
        for x in ("[0,0,[],[],100001]","[0,0,[],[[0,0,1,1,2]],1]","[0,0,[],[[0,0,1,1,0],[0,0,1,1,0]],1]"):
            with self.assertRaises(ValueError): chat.native_run(x)
    def test_optional_adapter(self):
        rows=[{"text":"test","source":"source","status":"unverified"}]
        self.assertIn("候選",chat.compose_answer(rows,lambda r: r[0]["text"]))
class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.path=pathlib.Path(self.temp.name)/"memory.sqlite3"
        self.m=chat.Memory(self.path)
    def tearDown(self): self.m.close(); self.temp.cleanup()
    def test_persistence(self):
        self.m.learn("哲學"); self.m.learn("哲學")
        other=chat.Memory(self.path)
        try: self.assertEqual(len(other.search("哲學")),1)
        finally: other.close()
    def test_literal_queries(self):
        self.m.learn("50%"); self.m.learn("other")
        self.assertEqual(len(self.m.search("%")),1)
        self.assertEqual(self.m.search("' OR 1=1 --"),[])
    def test_offline(self):
        calls=[]; c=chat.Chat(self.m,network=lambda *a: calls.append(a))
        c.handle("/offline")
        for cmd in ("/search hi","/web https://example.org","/wiki a","/api https://example.org","question"):
            c.handle(cmd)
        self.assertEqual(calls,[])
    def test_consent_and_attribution(self):
        calls=[]
        def retrieval(cmd,arg):
            calls.append((cmd,arg))
            return {"provider":"test","records":[{"text":"inert /clear","title":"synthetic","source":"https://example.org","status":"UNVERIFIED"}]}
        c=chat.Chat(self.m,ask=lambda _: "n",network=retrieval)
        c.handle("private question"); self.assertFalse(calls)
        self.assertIn("https://example.org",c.handle("/search public"))
        self.assertEqual(self.m.search(),[])
        c.handle("/learn last"); self.assertEqual(len(self.m.search()),1)
        self.assertEqual(calls,[("search","public")])
    def test_clear_confirmation(self):
        self.m.learn("note")
        chat.Chat(self.m,ask=lambda _:"no").handle("/clear")
        self.assertEqual(len(self.m.search()),1)
        chat.Chat(self.m,ask=lambda _:"CLEAR").handle("/clear")
        self.assertEqual(self.m.search(),[])
class NetworkTests(unittest.TestCase):
    def test_reject_urls(self):
        for u in ["http://example.org","https://user:pass@example.org","https://example.org:444","https://example.org/?token=123","https://example.org/#f","https://example.org/\n","file:///etc/passwd","https://example.org\\@localhost"]:
            with self.subTest(u=u),self.assertRaises(ValueError): web.validate(u)
    def test_public_ip(self):
        for x in ("127.0.0.1","10.0.0.1","169.254.169.254","192.168.0.1","::1","fc00::1","ff02::1","100.64.0.1","::ffff:8.8.8.8"):
            self.assertFalse(web.public_ip(x),x)
        self.assertTrue(web.public_ip("8.8.8.8"))
    def test_mixed_resolution_rejected(self):
        with patch.object(web.socket,"getaddrinfo",return_value=[(0,0,0,"",("8.8.8.8",443)),(0,0,0,"",("127.0.0.1",443))]):
            with self.assertRaises(ValueError): web.resolve("example.org")
    def test_html_inert(self):
        title,body=web.html_text("<title>Hello</title><script>secret command</script><p>visible</p>")
        self.assertEqual(title,"Hello"); self.assertNotIn("secret command",body); self.assertIn("visible",body)
    def test_search_parse(self):
        p=web.SearchLinks()
        p.feed('<a class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org">Example</a>')
        self.assertEqual(p.rows[0]["source"],"https://example.org")
    def test_search_fallback(self):
        with patch.object(web,"fetch",return_value=("https://example.org","text/html","no results")), patch.object(web,"wiki",return_value=[{"source":"wiki"}]):
            self.assertIn("fallback",web.search("test")["provider"])
    def test_api_reject_html(self):
        with patch.object(web,"fetch",return_value=("https://example.org","text/html","html")):
            with self.assertRaises(ValueError): web.website("https://example.org",True)
    def test_response_limits(self):
        class Response:
            status=200
            def getheader(self,k,d=None): return {"Content-Length":str(web.MAX_BYTES+1),"Content-Type":"text/plain"}.get(k,d)
        class Conn:
            def __init__(self,*a): pass
            def request(self,*a,**k): pass
            def getresponse(self): return Response()
            def close(self): pass
        with patch.object(web,"resolve",return_value=["8.8.8.8"]),patch.object(web,"PinnedHTTPS",Conn),patch.object(web,"_last_request",0):
            with self.assertRaisesRegex(ValueError,"size limit"): web.fetch("https://example.org/")
    def test_bad_redirect(self):
        class Response:
            status=302
            def getheader(self,k,d=None): return "http://localhost/" if k=="Location" else d
        class Conn:
            def __init__(self,*a): pass
            def request(self,*a,**k): pass
            def getresponse(self): return Response()
            def close(self): pass
        with patch.object(web,"resolve",return_value=["8.8.8.8"]),patch.object(web,"PinnedHTTPS",Conn),patch.object(web,"_last_request",0):
            with self.assertRaises(ValueError): web.fetch("https://example.org/")
class InstallTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.root=pathlib.Path(self.t.name)
        self.home=self.root/"home"; self.home.mkdir()
        self.pkg=self.root/"pkg"; self.pkg.mkdir()
        for p in ("G","G-chat.py","G-web.py","requirements.txt","README-iSH.md","update-ish.sh","uninstall-ish.sh","SHA256SUMS"):
            shutil.copy(HERE/p,self.pkg/p)
        shutil.copy(CORE,self.pkg/"1317-Hz.sh")
        self.env=dict(os.environ,HOME=str(self.home))
        self.first="1"*40; self.second="2"*40
    def tearDown(self): self.t.cleanup()
    def install(self,c):
        return subprocess.run(["sh",str(HERE/"install-ish.sh"),c,"--local",str(self.pkg)],env=self.env,capture_output=True,text=True)
    def launch(self,script):
        return subprocess.run(["sh",str(self.home/"G")],input=script,env=self.env,capture_output=True,text=True,timeout=30)
    def test_install_update_rollback_uninstall(self):
        p=self.install(self.first); self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        self.assertIn("已保存",self.launch("/learn 私人內容\n/exit\n").stdout)
        db=self.home/".g-akasha/memory.sqlite3"; before=db.read_bytes()
        for commit in (self.first,self.second):
            p=self.install(commit); self.assertEqual(p.returncode,0,p.stdout+p.stderr)
            self.assertEqual(db.read_bytes(),before)
        root=self.home/".g-akasha"
        self.assertEqual(os.readlink(root/"current"),"releases/"+self.second)
        p=subprocess.run(["sh",str(root/"current/update-ish.sh"),"--rollback"],env=self.env,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        self.assertEqual(os.readlink(root/"current"),"releases/"+self.first)
        self.assertIn("私人內容",self.launch("/offline\n/memory\n/exit\n").stdout)
        self.assertEqual(db.read_bytes(),before)
        for confirm in ("NO","UNINSTALL"):
            p=subprocess.run(["sh",str(root/"current/uninstall-ish.sh")],input=confirm+"\n",env=self.env,capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        self.assertFalse((self.home/"G").exists())
        self.assertTrue(db.exists()); self.assertEqual(db.read_bytes(),before)
        self.assertEqual(self.install(self.first).returncode,0)
        self.assertIn("私人內容",self.launch("/memory\n/exit\n").stdout)
    def test_hash_failure_no_switch(self):
        self.assertEqual(self.install(self.first).returncode,0)
        (self.pkg/"G-chat.py").write_text("tampered")
        self.assertNotEqual(self.install(self.second).returncode,0)
        self.assertEqual(os.readlink(self.home/".g-akasha/current"),"releases/"+self.first)
    def test_manifest_tamper(self):
        (self.pkg/"SHA256SUMS").write_text("tampered")
        self.assertNotEqual(self.install(self.first).returncode,0)
        self.assertFalse((self.home/"G").exists())
    def test_existing_launcher_preserved(self):
        (self.home/"G").write_text("unrelated")
        self.assertNotEqual(self.install(self.first).returncode,0)
        self.assertEqual((self.home/"G").read_text(),"unrelated")
if __name__=="__main__": unittest.main(verbosity=2)
