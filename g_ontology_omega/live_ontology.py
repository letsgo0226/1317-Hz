"""Actual canonical ONTOLOGY upgrade startup/restart; no repeated probes after failure."""
import os,subprocess,tempfile,pathlib,json,time
ROOT=pathlib.Path(__file__).resolve().parent
PRIOR=pathlib.Path(os.environ.get("AXIS_PRIOR_SOURCE",str(ROOT.parent/"g_axis_omega")))
def main():
    with tempfile.TemporaryDirectory() as td:
        h=pathlib.Path(td);env=dict(os.environ,HOME=td)
        for code,d in [("b"*40,PRIOR),("a"*40,ROOT)]:
            p=subprocess.run(["sh",str(d/"install-ish.sh"),code,"--local",str(d)],env=env,capture_output=True,text=True,timeout=40)
            if p.returncode:print(json.dumps({"test":"upgrade","status":"FAILED","code":p.returncode}));return 2
        print(json.dumps({"test":"canonical_upgrade","status":"PASS"}),flush=True)
        for label,commands in [("startup","/ontology\n/verify\n/axis W\n/status\n/exit\n"),("restart","/ontology\n/verify\n/axis W\n/status\n/exit\n")]:
            p=subprocess.run([str(h/"G")],env=env,input=commands,capture_output=True,text=True,timeout=45)
            states=[]
            for line in p.stdout.splitlines():
                i=line.find('{"version":')
                if i>=0:
                    try:states.append(json.loads(line[i:]))
                    except ValueError:pass
            s=states[-1] if states else {};ok=p.returncode==0 and s.get("mode")=="ONLINE_READY" and s.get("OntologyVersion")=="1.0.0" and s.get("launcher_matches_release") is True
            print(json.dumps({"test":label,"status":"PASS" if ok else "FAILED","mode":s.get("mode"),"reason":s.get("reason"),"probe":s.get("LastNetworkProbe"),"actual_axis":s.get("current_axis"),"runtime":s.get("runtime")}),flush=True)
            if not ok:return 2
            time.sleep(3)
        return 0
if __name__=="__main__":raise SystemExit(main())
