"""One bounded real public retrieval pass; failure is reported, not converted to synthetic success."""
import json,sys
from pathlib import Path
import assistant
from network_diagnostics import Diagnostics
import answer_engine as ae
assistant.verify_base()
sys.path.insert(0,str(Path("base").resolve()))
import online
d=Diagnostics(online.w,online.mw.wiki)
out={}
try:
    src=online.probe();out["https_probe"]={"status":"PASS","source":src}
except Exception as e:out["https_probe"]={"status":"FAIL","reason":online.safe_error(e)}
if out["https_probe"]["status"]=="PASS":
    checks=[
      ("general_search",lambda:d.search("philosophy", "en")),
      ("direct_sep",lambda:d.fetch("https://plato.stanford.edu/entries/plato/","SEP")),
      ("crossref",lambda:ae.paper_lookup("philosophy",lambda u:d.fetch(u,"Crossref"))),
      ("openalex",lambda:d.bibliographic("philosophy","OpenAlex")),
      ("wikidata",lambda:d.bibliographic("Plato","Wikidata"))]
    for label,fn in checks:
        try:
            r=fn()
            if label=="general_search":out[label]={"status":"PASS" if "DuckDuckGo" in r["provider"] and r["records"] else "FAIL_GENERAL_ONLY_FALLBACK","provider":r["provider"],"count":len(r["records"])}
            elif label=="direct_sep":out[label]={"status":"PASS" if r[2] else "FAIL_EMPTY","source":r[0],"media":r[1]}
            else:out[label]={"status":"PASS" if r else "FAIL_EMPTY","count":len(r)}
        except Exception as e:
            out[label]={"status":"FAIL","reason":online.safe_error(e)}
            if str(e)=="HTTP status 429":out["rate_limit"]="STOPPED";break
else:out["further_checks"]="BLOCKED by failed actual HTTPS probe"
out["diagnostics"]=d.trace
print(json.dumps(out,ensure_ascii=False,indent=2));open("network-evidence.json","w").write(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
