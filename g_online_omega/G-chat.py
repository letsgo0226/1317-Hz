#!/usr/bin/env python3
"""A source-attributed retrieval assistant, not an Akashic record or general LLM."""
import hashlib
import json
import os
import pathlib
import sqlite3
import subprocess
import sys
import time
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent
CORE = ROOT / "1317-Hz.sh"
CORE_SHA = "94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
DB = pathlib.Path.home() / ".g-akasha" / "memory.sqlite3"
HELP = """G–AKASHA–ONLINE–Ω 1.0 — 檢索式對話（非通用 LLM）
/online /offline   網路開關（啟動預設上線）
/search 關鍵字     公開網頁搜尋（可退回維基搜尋）
/web https://…     讀取公開網頁
/api https://…     讀取公開 JSON API
/wiki 關鍵字       維基條目摘要
/learn 文字        私人本機筆記；/learn last 保存上一輪檢索結果
/memory [關鍵字]   查詢本機記憶
/clear             確認後清空本機筆記
/self /quine /omega /seed   原始 G 功能
/encode 文字 /decode 0x…    可逆文字編碼，非加密
/run [q,h,t,r,n]   原生有限圖靈機（JSON）
/help /exit
一般文字：先找本機記憶；未找到時詢問是否上網搜尋。
網頁及 API 內容不會執行，不自動保存、不會上傳本機筆記。搜尋詞或 URL 會傳給相應網站。"""

def clean(text, n=12000):
    return "".join(c for c in str(text) if c in "\n\t" or not unicodedata.category(c).startswith("C"))[:n]

def core_call(*args):
    b = CORE.read_bytes()
    if len(b) != 1317 or hashlib.sha256(b).hexdigest() != CORE_SHA:
        raise ValueError("Immutable G integrity failure")
    return subprocess.run(["sh", str(CORE), *args], capture_output=True, check=True, timeout=12).stdout

def verify_core():
    b = CORE.read_bytes()
    if core_call("quine") != b or core_call("decode", core_call("self").decode().strip()) != b or core_call("omega").strip() != b"True":
        raise ValueError("G quine/codec/omega verification failed")

def encode(text):
    b = text.encode("utf-8")
    if len(b) > 8192: raise ValueError("Text exceeds 8192 bytes")
    return hex(int.from_bytes(b"\x01"+b, "big"))

def decode(value):
    if not value.startswith("0x") or len(value) > 16390: raise ValueError("Invalid encoded string")
    n = int(value, 16)
    if n <= 0: raise ValueError("Invalid encoded integer")
    b = n.to_bytes((n.bit_length()+7)//8, "big")
    if b[:1] != b"\x01": raise ValueError("Invalid sentinel")
    return b[1:].decode("utf-8")

class Memory:
    def __init__(self, path=DB):
        p = pathlib.Path(path); p.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if p.is_symlink(): raise ValueError("Refusing symlink database")
        self.db = sqlite3.connect(str(p), timeout=3)
        os.chmod(p, 0o600)
        self.db.execute("PRAGMA secure_delete=ON")
        self.db.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, body TEXT NOT NULL, source TEXT NOT NULL, status TEXT NOT NULL, created INTEGER NOT NULL, UNIQUE(body,source,status))")
        self.db.commit()
    def learn(self, body, source="LOCAL_USER_NOTE", status="USER_PROVIDED_UNVERIFIED"):
        if not body.strip() or len(body)>12000 or len(source)>4096: raise ValueError("Invalid memory record")
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO notes(body,source,status,created) VALUES (?,?,?,?)",(body,source,status,int(time.time())))
    def search(self, query=""):
        # literal LIKE; no SQL from user input
        q = query.replace("\\","\\\\").replace("%","\\%").replace("_","\\_")
        rows = self.db.execute("SELECT id,body,source,status FROM notes WHERE body LIKE ? ESCAPE '\\' ORDER BY id DESC LIMIT 10",("%"+q+"%",)).fetchall()
        return [{"id":i,"text":b,"source":s,"status":v} for i,b,s,v in rows]
    def clear(self):
        with self.db: self.db.execute("DELETE FROM notes")
        self.db.execute("VACUUM")
    def close(self): self.db.close()

def compose_answer(records, adapter=None):
    """Optional in-process adapter, only an explicitly supplied callable.
    It receives selected records, not the private DB or network credentials.
    CLI never auto-loads or invokes an external model."""
    if adapter is not None:
        return "模型候選回答（未驗證）:\n" + clean(adapter(tuple(dict(r) for r in records)))
    return "\n\n".join(f"[{i}] {clean(r.get('title',''), 200)}\n{clean(r['text'], 4000)}\n來源：{clean(r['source'], 4096)}\n狀態：{clean(r['status'],100)}" for i,r in enumerate(records,1)) or "沒有符合的資料。"

def native_run(s):
    v=json.loads(s)
    if not isinstance(v,list) or len(v)!=5: raise ValueError("Expected [q,h,t,r,n]")
    q,h,t,r,n=v
    integer=lambda a: type(a) is int and abs(a)<=1000000
    if not integer(q) or q<0 or not integer(h) or not integer(n) or not 0<=n<=100000: raise ValueError("State/head/step budget invalid")
    if not isinstance(t,list) or len(t)>4096 or not all(integer(x) and x>=0 for x in t): raise ValueError("Tape invalid")
    if not isinstance(r,list) or len(r)>4096: raise ValueError("Table invalid")
    for row in r:
        if not isinstance(row,list) or len(row)!=5 or not all(integer(x) for x in row) or min(row[:4])<0 or row[4] not in (-1,0,1): raise ValueError("Transition invalid")
    if len({tuple(x[:2]) for x in r})!=len(r): raise ValueError("Duplicate transition")
    payload=json.dumps(v,separators=(",",":"))
    if len(payload)>60000: raise ValueError("Native command byte budget")
    return core_call("run",payload).decode()

class Chat:
    def __init__(self, memory, ask=input, network=None):
        self.memory=memory; self.online=True; self.ask=ask
        self.network=network or self.retrieve
        self.last=[]; self.last_request=0.0
    def retrieve(self, cmd, query):
        wait=1.25-(time.monotonic()-self.last_request)
        if wait>0: time.sleep(wait)
        self.last_request=time.monotonic()
        p=subprocess.run([sys.executable,"-I",str(ROOT/"G-web.py"),cmd,"--",query],capture_output=True,timeout=30,text=True)
        out=json.loads(p.stdout)
        if p.returncode or "error" in out: raise ValueError(out.get("error","Network error"))
        return out
    def web(self, cmd, arg):
        if not self.online: return "離線模式：未發送任何網路請求。"
        if not arg: return "請輸入查詢詞或 HTTPS 網址。"
        result=self.network(cmd,arg)
        self.last=result["records"]
        return f"檢索來源：{clean(result['provider'],150)}\n"+compose_answer(self.last)
    def handle(self, line):
        if len(line.encode("utf-8"))>65000: raise ValueError("Input too long")
        if not line.strip(): return ""
        cmd, _, arg=line.strip().partition(" ")
        arg=arg.strip()
        if cmd=="/exit": return None
        if cmd=="/help": return HELP
        if cmd=="/offline": self.online=False; return "已離線。"
        if cmd=="/online": self.online=True; return "已上線；只進行公開唯讀檢索。"
        if cmd in ("/search","/web","/api","/wiki"): return self.web(cmd[1:],arg)
        if cmd=="/memory": return compose_answer(self.memory.search(arg))
        if cmd=="/learn":
            if arg=="last":
                if not self.last: return "沒有可保存的上一輪資料。"
                for r in self.last: self.memory.learn(r["text"],r["source"],r["status"])
            else: self.memory.learn(arg)
            return "已保存於本機 SQLite；內容未自動認證。"
        if cmd=="/clear":
            if self.ask("輸入 CLEAR 確認清空本機筆記（不影響備份）：")=="CLEAR":
                self.memory.clear(); return "本機筆記已清空。"
            return "取消，資料保留。"
        if cmd in ("/self","/quine","/omega","/seed"): return core_call(cmd[1:]).decode()
        if cmd=="/encode": return encode(arg)
        if cmd=="/decode": return decode(arg)
        if cmd=="/run": return native_run(arg)
        if cmd.startswith("/"): return "未知指令；輸入 /help。"
        result=self.memory.search(line.strip())
        if result: return compose_answer(result)
        if not self.online: return "本機無匹配資料。目前離線。"
        if self.ask("本機無匹配資料。將這段文字送給公開搜尋網站？[y/N] ").casefold()=="y":
            return self.web("search",line.strip())
        return "未上傳文字；可用 /learn 保存私人筆記。"

def main():
    os.umask(0o077)
    verify_core()
    m=Memory(); chat=Chat(m)
    print("G–AKASHA–ONLINE–Ω 1.0｜G 完整性已驗證｜/help")
    try:
        while True:
            try:
                line=input("G> ")
                result=chat.handle(line)
                if result is None: break
                if result: print(clean(result,30000))
            except (ValueError,OSError,UnicodeError,subprocess.SubprocessError,sqlite3.Error,KeyError) as e:
                print("未完成："+clean(str(e),500))
    except (EOFError,KeyboardInterrupt): print("\n已停止。")
    finally: m.close()
if __name__=="__main__": main()
