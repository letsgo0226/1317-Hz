"""Separate launcher: original SQLite and pinned read-only APIs, no generative model."""
import json,os,subprocess,sys,time,sqlite3
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from locale_tools import pinned_module,key,choose,edition,clean
base=pinned_module("G-chat.py","pinned_chat")
base.clean=clean
ROOT=Path(__file__).resolve().parent
class MultiMemory(base.Memory):
    def search(self,query=""):
        q=key(query)
        rows=self.db.execute("SELECT id,body,source,status FROM notes ORDER BY id DESC LIMIT 1000").fetchall()
        return [{"id":i,"text":b,"source":s,"status":v} for i,b,s,v in rows if q in key(b)][:10]
class Chat(base.Chat):
    def __init__(self,memory,ask=input,network=None,multinetwork=None):
        super().__init__(memory,ask,network)
        self.lang="auto"
        self.multinetwork=multinetwork or self.multi_retrieve
    def multi_retrieve(self,cmd,language,target,q):
        wait=1.25-(time.monotonic()-self.last_request)
        if wait>0:time.sleep(wait)
        self.last_request=time.monotonic()
        p=subprocess.run([sys.executable,"-I",str(ROOT/"multilingual_web.py"),cmd,language,target,"--",q],capture_output=True,text=True,timeout=30)
        r=json.loads(p.stdout)
        if p.returncode or "error" in r:raise ValueError(r.get("error","Network error"))
        return r
    def web(self,cmd,arg):
        if cmd not in ("wiki","search","xref"): return super().web(cmd,arg)
        if not self.online:return "離線模式：未送出網路請求。"
        target=""
        if cmd=="xref":
            target,sep,arg=arg.partition(" ")
            if not sep: return "用法：/xref 目標維基語言代碼 查詢詞"
            target=edition(target)
        if not arg:return "請輸入查詢詞。"
        if len(arg)>500:raise ValueError("查詢最多500字元")
        lang,why=choose(self.lang,arg)
        r=self.multinetwork(cmd,lang,target,arg)
        self.last=r["records"]
        return f"查詢站點：{lang} ({why})\n來源：{clean(r['provider'],150)}\n"+base.compose_answer(self.last)
    def handle(self,line):
        cmd,_,arg=line.strip().partition(" ")
        if cmd=="/lang":
            if not arg:return "目前維基站點："+self.lang
            self.lang="auto" if arg.lower()=="auto" else edition(arg)
            return "已設定維基站點："+self.lang+"；非翻譯功能。"
        if cmd=="/xref":return self.web("xref",arg.strip())
        if cmd=="/help":return base.HELP+"\n/lang auto 或 /lang de（參考維基語言代碼）\n/xref zh Kant（跨語言條目連結，不是翻譯）\n/memory 比對使用 Unicode NFC+casefold，最多檢索最近1000筆。"
        return super().handle(line)
def main():
    os.umask(0o077)
    base.verify_core(); m=MultiMemory(); c=Chat(m)
    print("G–AKASHA–MULTILINGUAL–Ω 1.0｜Online｜/help；/lang auto")
    try:
        while True:
            try:
                r=c.handle(input("G> "))
                if r is None:break
                if r:print(clean(r,30000))
            except (ValueError,OSError,UnicodeError,subprocess.SubprocessError,sqlite3.Error,KeyError) as e:print("未完成："+clean(str(e),500))
    except (EOFError,KeyboardInterrupt):print("\n已停止。")
    finally:m.close()
if __name__=="__main__":main()
