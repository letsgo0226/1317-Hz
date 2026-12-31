"""G-ONLINE unified local policy. Public retrieval only, no model."""
import hashlib,json,os,pathlib,sqlite3,sys,time,datetime,re,subprocess,http.client,socket,ssl
from urllib.parse import urlencode
ROOT=pathlib.Path(__file__).resolve().parent
HOME=pathlib.Path.home()
STATE=HOME/".g-online"
VERSION="2.0.0"
sys.path.insert(0,str(ROOT))
from locale_tools import pinned_module,clean,choose,edition,key
from multilingual import Chat as MultiChat, MultiMemory, base
import multilingual_web as mw
w=mw.w
w.MIN_INTERVAL=3.0
# Both transports share this pinned module and request clock.
KNOWN_PUBLIC={"Immanuel Kant","Plato","Aristotle","Socrates","柏拉圖","康德","亞里斯多德","苏格拉底","カント","プラトン","칸트","플라톤","Kant","Descartes","René Descartes","Platón","Aristóteles","أفلاطون","كانط","哲學","philosophy","What is philosophy?","什麼是哲學？","Was ist Philosophie?","哲学とは何ですか？"}
DEFAULT={"online":True,"automatic":True,"lang":"auto","legacy":True}
LANGS={"zh","en","ja","ko","de","fr","es","ar"}
DISCLOSURE="公開檢索會將查詢文字或網址送往第三方網站。私人筆記不會自動上傳；任意文字逐次確認，僅明確列出的公開主題可選擇自動檢索。"
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def atomic_json(p,obj):
    if p.is_symlink():raise ValueError("Untrusted settings symlink")
    import tempfile
    fd,t=tempfile.mkstemp(dir=str(p.parent),prefix=".setting-")
    try:
        with os.fdopen(fd,"w") as f:json.dump(obj,f);f.flush();os.fsync(f.fileno())
        os.replace(t,p)
    finally:
        if os.path.exists(t):os.unlink(t)
def settings():
    p=STATE/"settings.json"
    if p.is_symlink():raise ValueError("Untrusted settings symlink")
    if not p.exists():return dict(DEFAULT)
    if p.stat().st_size>4096:raise ValueError("Invalid settings")
    s=json.loads(p.read_text())
    if set(s)=={"online","automatic","lang"}:s["legacy"]=True
    if set(s)!=set(DEFAULT) or any(type(s[k]) is not bool for k in ("online","automatic","legacy")) or not isinstance(s["lang"],str):raise ValueError("Invalid settings")
    if s["lang"]!="auto":edition(s["lang"])
    return s
def public_topic(q):
    return q in KNOWN_PUBLIC
def safe_error(e):
    v=str(e)
    m=re.fullmatch(r"HTTP status (\d{3})",v)
    if m:return v
    if isinstance(e,socket.gaierror):return "DNS resolution failed"
    if isinstance(e,ssl.SSLError):return "TLS verification or handshake failed"
    if isinstance(e,(TimeoutError,socket.timeout)):return "Network timeout"
    return type(e).__name__+"; public request failed"
def transport(cmd,lang,target,q):
    if cmd=="wiki":return {"provider":"Wikimedia "+lang,"records":mw.wiki(lang,q)}
    if cmd=="xref":return {"provider":"Wikimedia interlanguage link","records":mw.xref(lang,target,q)}
    if cmd in ("web","api"):return {"provider":"Public HTTPS / JSON","records":w.website(q,cmd=="api")}
    if cmd=="search":
        try:
            _,_,body=w.fetch("https://html.duckduckgo.com/html/?"+urlencode({"q":q}))
            p=w.SearchLinks();p.feed(body)
            if p.rows:return {"provider":"DuckDuckGo public HTML","records":p.rows[:5]}
        except (ValueError,OSError,http.client.HTTPException) as e:
            if "HTTP status 429"==str(e):raise
        return {"provider":"Wikipedia full-text fallback (not general web search)","records":mw.wiki(lang,q,True)}
    raise ValueError("Unknown retrieval")
def probe():
    src,media,body=w.fetch("https://example.org/")
    if not body or media not in ("text/html","text/plain","application/xhtml+xml"):raise ValueError("Unexpected probe response")
    return src
class Memory(MultiMemory):
    # New canonical DB, prior DBs never modified. Known schema lookup only,
    # opened read-only on an explicit local lookup; no copying to provider.
    def __init__(self):
        super().__init__(STATE/"memory.sqlite3");self.legacy=True
    def search(self,query=""):
        result=super().search(query)
        sources=[(HOME/".g-akasha"/"memory.sqlite3","notes"),(HOME/"1317-Hz"/"akasha-chat.db","knowledge"),(HOME/"1317-Hz"/"akasha-network.db","knowledge"),(HOME/"1317-Hz"/"akasha-local.db","memory")]
        if result or not self.legacy:return result
        for p,table in sources:
            if p.is_symlink() or p.parent.is_symlink() or not p.is_file():continue
            conn=None
            try:
                conn=sqlite3.connect(p.as_uri()+"?mode=ro&immutable=1",uri=True,timeout=1)
                conn.execute("PRAGMA query_only=ON")
                cols={r[1] for r in conn.execute("PRAGMA table_info("+table+")")}
                if table=="notes" and {"id","body","source","status"}<=cols:
                    rows=conn.execute("SELECT body,source FROM notes ORDER BY id DESC LIMIT 1000")
                elif table=="knowledge" and {"q","a"}<=cols:
                    rows=conn.execute("SELECT q||char(10)||a,'LOCAL_LEGACY' FROM knowledge LIMIT 1000")
                elif table=="memory" and {"question","answer","source"}<=cols:
                    rows=conn.execute("SELECT question||char(10)||answer,source FROM memory LIMIT 1000")
                else:continue
                for body,source in rows:
                    if isinstance(body,str) and key(query) in key(body):
                        result.append({"text":clean(body),"source":clean(source,1000),"status":"LOCAL_LEGACY_UNVERIFIED"})
                        if len(result)>=10:return result
            except sqlite3.Error:continue
            finally:
                if conn:conn.close()
        return result
class Chat(MultiChat):
    def __init__(self,memory,ask=input,net=transport,check=probe,config=None,save=None,initial_probe=True):
        super().__init__(memory,ask)
        self.cfg=dict(settings() if config is None else config)
        self.save=save or (lambda x:atomic_json(STATE/"settings.json",x))
        self.net=net;self.check=check;self.online=self.cfg["online"];self.lang=self.cfg["lang"]
        self.mode="OFFLINE_USER_SELECTED" if not self.online else "ONLINE_UNAVAILABLE"
        self.reason="User preference" if not self.online else "Not yet probed"
        self.probe_time=None;self.provider=None;self.rate_limited=False
        self.last_provider=None;self.last_status="NOT_REQUESTED"
        if isinstance(memory,Memory):memory.legacy=self.cfg.get("legacy",True)
        if initial_probe and self.online:self.testnet()
    def testnet(self):
        if not self.online:return "OFFLINE_USER_SELECTED; no network request"
        if self.rate_limited:return "ONLINE_UNAVAILABLE; HTTP 429, stopped until next session"
        self.probe_time=now();self.provider=None
        try:
            self.check();self.mode="ONLINE_READY";self.reason="HTTPS probe passed";self.provider="example.org"
        except (ValueError,OSError,http.client.HTTPException) as e:
            self.mode="ONLINE_UNAVAILABLE";self.reason=safe_error(e)
            self.rate_limited=str(e)=="HTTP status 429"
        return self.status()
    def status(self):
        launcher=HOME/"G"
        match=launcher.is_file() and not launcher.is_symlink() and (ROOT/"G").is_file() and launcher.read_bytes()==(ROOT/"G").read_bytes()
        return json.dumps({"version":VERSION,"mode":self.mode,"reason":self.reason,"LastNetworkProbe":self.probe_time,"probe_provider":self.provider,"retrieval_provider":self.last_provider,"LastRetrievalStatus":self.last_status,"engine":"retrieval-only, no LLM","runtime":str(ROOT/"online.py"),"launcher":str(launcher.resolve()),"launcher_matches_release":match,"CoreSHA256":hashlib.sha256((ROOT/"1317-Hz.sh").read_bytes()).hexdigest(),"CoreSelfReconstruction":"VERIFIED_AT_STARTUP_IN_RUNTIME","memory":"READY" if isinstance(self.memory,Memory) else "SYNTHETIC","lang":self.lang,"automatic_public_topics":self.cfg["automatic"],"legacy_lookup":self.cfg.get("legacy",True)},ensure_ascii=False)
    def web(self,cmd,arg):
        if not self.online or self.mode!="ONLINE_READY" or self.rate_limited:return self.status()
        if not arg or len(arg)>4096:raise ValueError("Invalid query")
        target=""
        if cmd=="xref":
            target,sep,arg=arg.partition(" ")
            if not sep:raise ValueError("Usage /xref <lang> query")
            target=edition(target)
        lang,why=choose(self.lang,arg)
        if self.lang=="auto" and arg in {"What is philosophy?","什麼是哲學？","Was ist Philosophie?","哲学とは何ですか？"}:
            lang={"What is philosophy?":"en","什麼是哲學？":"zh","Was ist Philosophie?":"de","哲学とは何ですか？":"ja"}[arg];why="exact public question edition"
        lang=edition(lang)
        # Explicit command is still confirmed unless exact public allowlist
        # and opted in. No privacy classifier claims for unrestricted text.
        if not (self.cfg["automatic"] and cmd in ("search","wiki","xref") and public_topic(arg)):
            if self.ask("將這次查詢送往公開網站？[y/N] ").strip().lower()!="y":return "未傳送查詢。"
        try:r=self.net(cmd,lang,target,arg)
        except (ValueError,OSError,http.client.HTTPException) as e:
            if str(e)=="HTTP status 429":
                self.rate_limited=True; self.mode="ONLINE_UNAVAILABLE";self.reason="HTTP status 429; stopped for this session"
            self.last_status=safe_error(e);self.last_provider=None
            return "檢索未完成："+self.last_status
        self.last=r["records"];self.last_status="2xx checked by transport; exact status not exposed";self.last_provider=r["provider"]
        return f"查詢站點：{lang} ({why})\n來源：{clean(r['provider'],200)}\n"+base.compose_answer(self.last)
    def handle(self,line):
        if len(line.encode("utf-8"))>65000:raise ValueError("Input too long")
        cmd,_,arg=line.strip().partition(" ");arg=arg.strip()
        if cmd in ("/status","/version"):return self.status()
        if cmd=="/testnet":return self.testnet()
        if cmd=="/offline":
            self.online=False;self.cfg["online"]=False;self.save(self.cfg);self.mode="OFFLINE_USER_SELECTED";self.reason="User preference";return self.status()
        if cmd=="/online":
            self.online=True;self.cfg["online"]=True;self.save(self.cfg);return DISCLOSURE+"\n"+self.testnet()
        if cmd=="/auto":
            if arg=="off":self.cfg["automatic"]=False;self.save(self.cfg);return "自動公開檢索關閉。"
            if arg=="on" and self.ask(DISCLOSURE+" 確認啟用？[y/N] ").lower()=="y":
                self.cfg["automatic"]=True;self.save(self.cfg);return "已啟用有限公開主題自動檢索。"
            return "用法：/auto on 或 /auto off；未變更。"
        if cmd=="/lang":
            if not arg:return self.lang
            v="auto" if arg=="auto" else edition(arg)
            if v!="auto":edition(v)
            self.lang=v;self.cfg["lang"]=v;self.save(self.cfg);return "Wikipedia edition: "+v
        if cmd=="/legacy":
            if arg not in ("on","off"):return "用法 /legacy on|off"
            self.cfg["legacy"]=arg=="on";self.save(self.cfg)
            if isinstance(self.memory,Memory):self.memory.legacy=self.cfg["legacy"]
            return "舊資料唯讀查詢："+arg
        if cmd in ("/forget","/correct","/export"):
            if not isinstance(self.memory,Memory):return "需要本機記憶。"
            if cmd=="/export":
                if self.ask("匯出新本機筆記至私有目錄？[y/N] ").lower()!="y":return "取消。"
                p=STATE/"notes-export.json"
                fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
                with os.fdopen(fd,"w") as f:json.dump(list(self.memory.db.execute("SELECT id,body,source,status,created FROM notes")),f,ensure_ascii=False)
                return "已匯出本機 notes-export.json，未上傳。"
            ident,_,text=arg.partition(" ")
            if not ident.isdecimal() or int(ident)>2**63-1:raise ValueError("Invalid note ID")
            if self.ask("確認修改或刪除新筆記？[y/N] ").lower()!="y":return "取消。"
            with self.memory.db:
                if cmd=="/forget":self.memory.db.execute("DELETE FROM notes WHERE id=?",(int(ident),))
                elif text and len(text)<=12000:self.memory.db.execute("UPDATE notes SET body=?,status=\'USER_PROVIDED_UNVERIFIED\' WHERE id=?",(text,int(ident)))
                else:raise ValueError("Invalid correction")
            return "已處理新筆記；舊檔未修改。"
        if cmd=="/memory" and isinstance(self.memory,Memory):
            rows=self.memory.search(arg)
            for r in rows:
                if "id" in r:r["source"]="本機 ID "+str(r["id"])+"；"+str(r["source"])
            return base.compose_answer(rows)
        if cmd=="/help":return base.HELP+"\n/status /version /testnet /auto on|off /lang auto|語言代碼 /xref /legacy on|off /forget ID /correct ID 文字 /export\n"+DISCLOSURE
        if cmd=="/clear":
            if self.ask("僅清空新本機筆記，不修改舊資料。輸入 CLEAR：")=="CLEAR":self.memory.clear();return "已清空新筆記。"
            return "取消。"
        if cmd.startswith("/"):return super().handle(line)
        if not line.strip():return ""
        found=self.memory.search(line.strip())
        if found:return base.compose_answer(found)
        return self.web("wiki" if public_topic(line.strip()) else "search",line.strip())
def selftest():
    base.verify_core()
    if not callable(mw.wiki) or not public_topic("Kant") or public_topic("private Kant"):raise ValueError("Runtime selftest")
    print("G-ONLINE-OMEGA 2.0.0 SELFTEST_OK")
def main():
    os.umask(0o077)
    if sys.argv[1:]==["--selftest"]:return selftest()
    if sys.argv[1:]:raise SystemExit("Unknown argument")
    base.verify_core()
    if STATE.is_symlink():raise ValueError("Untrusted state path")
    STATE.mkdir(mode=0o700,exist_ok=True)
    m=Memory();c=Chat(m)
    print("G–ONLINE–Ω "+VERSION+"｜"+DISCLOSURE+"\n"+c.status())
    try:
        while True:
            try:
                r=c.handle(input("G> "))
                if r is None:break
                if r:print(clean(r,30000))
            except (ValueError,OSError,UnicodeError,subprocess.SubprocessError,sqlite3.Error,KeyError) as e:print("未完成："+safe_error(e))
    except (EOFError,KeyboardInterrupt):print("\n已停止。")
    finally:m.close()
if __name__=="__main__":main()
