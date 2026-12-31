"""Actual canonical launcher startup and restart with synthetic fresh legacy home."""
import json,os,pathlib,re,subprocess,tempfile,time,sys
import migrate
ROOT=pathlib.Path(__file__).resolve().parent
def run():
    with tempfile.TemporaryDirectory(prefix="g-online-live-") as td:
        h=pathlib.Path(td);(h/"G").write_bytes(migrate.LEGACY[0]);env=dict(os.environ,HOME=td)
        install=subprocess.run(["sh",str(ROOT/"install-ish.sh"),"c"*40,"--local",str(ROOT)],env=env,capture_output=True,text=True,timeout=45)
        if install.returncode:
            print(json.dumps({"test":"legacy_install","status":"FAILED","returncode":install.returncode}));return 2
        print(json.dumps({"test":"legacy_install","status":"PASS"}),flush=True)
        for label in ("canonical_startup","canonical_restart"):
            p=subprocess.run([str(h/"G")],env=env,input="/status\n/exit\n",capture_output=True,text=True,timeout=45)
            states=[]
            for line in p.stdout.splitlines():
                i=line.find('{"version":')
                if i>=0:
                    try:states.append(json.loads(line[i:]))
                    except ValueError:pass
            s=states[-1] if states else {}
            ok=p.returncode==0 and s.get("mode")=="ONLINE_READY" and s.get("launcher_matches_release") is True and s.get("CoreSHA256")=="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
            print(json.dumps({"test":label,"status":"PASS" if ok else "FAILED","mode":s.get("mode"),"reason":s.get("reason"),"probe":s.get("LastNetworkProbe"),"launcher_matches_release":s.get("launcher_matches_release"),"returncode":p.returncode}),flush=True)
            if not ok:return 2
            time.sleep(3)
        return 0
if __name__=="__main__":raise SystemExit(run())
