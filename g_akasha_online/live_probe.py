"""Public, nonpersonal smoke probes. Failures are reported as unavailable, not hidden."""
import json,pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
probes=[("web","https://example.org/"),("wiki","Plato"),("api","https://en.wikipedia.org/w/api.php?action=query&meta=siteinfo&format=json"),("search","Plato philosophy")]
for cmd,q in probes:
    try:
        p=subprocess.run([sys.executable,"-I",str(here/"G-web.py"),cmd,"--",q],capture_output=True,text=True,timeout=30)
        x=json.loads(p.stdout)
        if p.returncode==0 and x.get("records"):
            print(cmd,"PASS",x["provider"],len(x["records"]),x["records"][0]["source"])
        else:
            print(cmd,"UNVERIFIED",x.get("error","no records"))
    except (OSError,ValueError,subprocess.TimeoutExpired) as e:
        print(cmd,"UNVERIFIED",type(e).__name__)
