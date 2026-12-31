import pathlib,json,subprocess,sys,time
p=pathlib.Path(__file__).resolve().parent/"multilingual_web.py"
# Explicit public, nonpersonal probes; no user data.
remaining="--remaining" in sys.argv
probes=[("zh","哲學"),("en","Plato"),("de","Kant"),("fr","philosophie"),("ja","哲学"),("ko","철학"),("el","Πλάτων"),("ar","فلسفة"),("ru","философия"),("la","philosophia"),("hi","दर्शन"),("he","פילוסופיה")]
if remaining: probes=probes[-2:]
for lang,q in probes:
    try:
        r=subprocess.run([sys.executable,"-I",str(p),"wiki",lang,"","--",q],capture_output=True,text=True,timeout=30)
        x=json.loads(r.stdout)
        if r.returncode==0 and x.get("records") and x["records"][0].get("text"):
            print("WIKI",lang,"PASS",x["records"][0]["source"],flush=True)
        else:
            print("WIKI",lang,"UNVERIFIED",x.get("error","no content"),flush=True)
            if "429" in x.get("error",""):
                print("Stopping public probes because provider returned 429.",flush=True);sys.exit(0)
    except (OSError,ValueError,subprocess.TimeoutExpired) as e:print("WIKI",lang,"UNVERIFIED",type(e).__name__,flush=True)
    time.sleep(3)
try:
    r=subprocess.run([sys.executable,"-I",str(p),"xref","de","zh","--","Immanuel Kant"],capture_output=True,text=True,timeout=30)
    x=json.loads(r.stdout)
    print("XREF de zh","PASS" if r.returncode==0 and x.get("records") else "UNVERIFIED",x["records"][0]["source"] if x.get("records") else x.get("error","no link"),flush=True)
except (OSError,ValueError,subprocess.TimeoutExpired) as e:print("XREF de zh UNVERIFIED",type(e).__name__,flush=True)
