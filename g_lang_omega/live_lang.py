"""Canonical migration, public HTTPS probe, native command, previous memory and rollback."""
import os,subprocess,tempfile,pathlib,json,sqlite3,hashlib,time
ROOT=pathlib.Path(__file__).resolve().parent
PRIOR=ROOT.parent/"g_ontology_omega"
def run(cmd,env,inp=None):
    return subprocess.run(cmd,input=inp,env=env,capture_output=True,text=True,check=True,timeout=120)
def states(stdout):
    result=[]
    for line in stdout.splitlines():
        i=line.find('{"version":')
        if i>=0:
            try:result.append(json.loads(line[i:]))
            except ValueError:pass
    return result
def main():
    require_net=os.environ.get("REQUIRE_NETWORK")=="1"
    with tempfile.TemporaryDirectory() as td:
        h=pathlib.Path(td);env=dict(os.environ,HOME=td)
        old=h/"1317-Hz";old.mkdir()
        db=old/"akasha-chat.db"
        with sqlite3.connect(db) as c:
            c.execute("create table knowledge(q text,a text)")
            c.execute("insert into knowledge values('synth-a','synth-b')")
        pinned=hashlib.sha256(db.read_bytes()).hexdigest()
        (h/"G").write_text('#!/bin/sh\ncd "$HOME/1317-Hz" || exit 1\numask 077\nexec python3 G-chat.py\n')
        (h/"G").chmod(0o700)
        run(["sh",str(PRIOR/"install-ish.sh"),"b"*40,"--local",str(PRIOR)],env)
        run(["sh",str(ROOT/"install-ish.sh"),"a"*40,"--local",str(ROOT/"online")],env)
        assert hashlib.sha256(db.read_bytes()).hexdigest()==pinned
        print("legacy migration, canonical prior upgrade, DB preserved PASS",flush=True)
        for label,cmds in (("startup","/status\n/run return 1+2\n/trace\n/memory synth-a\n/exit\n"),("restart","/status\n/run return 1+2\n/exit\n")):
            p=run([str(h/"G")],env,cmds);s=states(p.stdout)[-1]
            assert s["LangVersion"]=="1.0.0" and s["launcher_matches_release"] is True
            assert "G–LANG–Ω 1.0.0" in p.stdout and "G-LANG ERROR" not in p.stdout and '"result": 3' in p.stdout and '"native_calls": 4' in p.stdout
            if label=="startup":assert "synth-b" in p.stdout
            if require_net:assert s["mode"]=="ONLINE_READY",s
            print(json.dumps({"test":label,"mode":s["mode"],"reason":s["reason"],"probe":s["LastNetworkProbe"],"version":s["LangVersion"]}),flush=True)
            time.sleep(3)
        if require_net:
            for label,query in (("public_api","/api https://api.github.com/repos/letsgo0226/1317-Hz\ny"),
                                ("ordinary_question","What is philosophy?"),
                                ("general_search","/search Kant")):
                p=run([str(h/"G")],env,query+"\n/status\n/exit\n")
                s=states(p.stdout)[-1];provider=s.get("retrieval_provider")
                success=bool(provider and "2xx" in s.get("LastRetrievalStatus",""))
                if label=="general_search":success=success and bool(provider and "DuckDuckGo" in provider)
                print(json.dumps({"test":label,"status":"PASS" if success else "FAIL","provider":provider,"LastRetrievalStatus":s.get("LastRetrievalStatus"),"mode":s.get("mode")}),flush=True)
                if label!="general_search":assert success,s
                time.sleep(3)
        run(["sh",str(h/".g-online/current/update-ish.sh"),"--rollback","b"*40],env)
        p=run([str(h/"G"),"--selftest"],env)
        assert "G-ONTOLOGY-OMEGA" in p.stdout and "G-LANG-OMEGA" not in p.stdout
        assert hashlib.sha256(db.read_bytes()).hexdigest()==pinned
        print("rollback and memory preservation PASS")
if __name__=="__main__":main()
