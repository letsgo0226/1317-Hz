"""Small actual public HTTPS checks; no personal data, no retries after 429."""
import json,time
import online
class NoMemory:
    def search(self,q):return []
def main():
    events=[]
    def record(kind,ok,**kwargs):
        row={"test":kind,"status":"PASS" if ok else "FAILED",**kwargs};events.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
    c=online.Chat(NoMemory(),ask=lambda _:"y",config=online.DEFAULT,save=lambda _:None)
    record("startup_https",c.mode=="ONLINE_READY",mode=c.mode,reason=c.reason,provider=c.provider,probe_time=c.probe_time)
    steps=[("SEP","/web https://plato.stanford.edu/"),("GitHub_JSON","/api https://api.github.com/repos/letsgo0226/1317-Hz"),("Wiki","/wiki Kant"),("general_english","What is philosophy?"),("general_zh","什麼是哲學？"),("general_de","Was ist Philosophie?"),("general_ja","哲学とは何ですか？"),("spanish","/wiki Platón"),("general_search","/search Plato")]
    for label,q in steps:
        if c.mode!="ONLINE_READY":
            print(json.dumps({"test":label,"status":"NOT_RUN","reason":c.reason}),flush=True);continue
        if label=="spanish":c.handle("/lang es")
        start=time.monotonic();c.last=[];out=c.handle(q)
        ok=bool(c.last) and (label!="general_search" or c.last_provider=="DuckDuckGo public HTML")
        record(label,ok,elapsed=round(time.monotonic()-start,3),records=len(c.last),source=c.last[0]["source"] if c.last else None,provider=out.splitlines()[1][:200] if c.last and len(out.splitlines())>1 else None,mode=c.mode,reason=c.reason)
    return 0 if all(e["status"]=="PASS" for e in events) else 2
if __name__=="__main__":raise SystemExit(main())
