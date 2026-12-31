"""Public Wikimedia search and article crossreferences via prior audited HTTPS transport."""
import argparse,json,sys,re,http.client
from pathlib import Path
from urllib.parse import urlencode,quote
sys.path.insert(0,str(Path(__file__).resolve().parent))
from locale_tools import pinned_module,edition,clean
w=pinned_module("G-web.py","pinned_web")
w.clean=clean
def api(lang,params):
    lang=edition(lang)
    base=f"https://{lang}.wikipedia.org"
    src,media,body=w.fetch(base+"/w/api.php?"+urlencode({"action":"query","format":"json","formatversion":2,**params}))
    if not (media=="application/json" or media.endswith("+json")): raise ValueError("Expected JSON")
    obj=json.loads(body)
    if "error" in obj: raise ValueError("Wikimedia API error: "+clean(obj["error"].get("code",""),80))
    return base,obj.get("query",{})
def item(title,text,source,lang,status="UNVERIFIED_PUBLIC_RETRIEVAL"):
    return {"title":f"[{lang}] "+clean(title,190),"text":clean(text),"source":clean(source,4096),"status":status,"edition":lang}
def wiki(lang,q,search=False):
    if not q or len(q)>500: raise ValueError("Query must be 1–500 characters")
    lang=edition(lang)
    params={"list":"search","srsearch":q,"srlimit":5} if search else {"generator":"search","gsrsearch":q,"gsrlimit":1,"prop":"extracts","exintro":1,"explaintext":1}
    base,r=api(lang,params)
    rows=r.get("search" if search else "pages",[])
    return [item(x["title"],w.html_text(x.get("snippet",""))[1] if search else x.get("extract",""),base+"/?curid="+str(int(x["pageid"])),lang) for x in rows if "pageid" in x and "title" in x]
def xref(lang,target,q):
    lang,target=edition(lang),edition(target)
    if not q or len(q)>500: raise ValueError("Query must be 1–500 characters")
    if lang==target: return wiki(lang,q)
    base,r=api(lang,{"generator":"search","gsrsearch":q,"gsrlimit":1,"prop":"langlinks","lllang":target,"lllimit":1})
    out=[]
    for p in r.get("pages",[]):
        for l in p.get("langlinks",[]):
            if l.get("lang")!=target or not l.get("title"): continue
            title=l["title"];src=base+"/?curid="+str(int(p["pageid"]))
            dest="https://"+target+".wikipedia.org/wiki/"+quote(title.replace(" ","_"),safe="")
            out.append(item(title,"Wikimedia interlanguage article link (not sentence translation). Source article: "+clean(p["title"],200)+" — "+src,dest,target,"INTERLANGUAGE_LINK_UNVERIFIED"))
    return out
def search(lang,q):
    if not q or len(q)>500: raise ValueError("Query must be 1–500 characters")
    try:
        _,_,body=w.fetch("https://html.duckduckgo.com/html/?"+urlencode({"q":q}))
        parser=w.SearchLinks();parser.feed(body)
        if parser.rows:
            for x in parser.rows:x["edition"]="UNKNOWN"
            return {"provider":"DuckDuckGo public HTML; result language unverified","records":parser.rows[:5]}
    except (OSError,ValueError,http.client.HTTPException):
        pass
    return {"provider":f"Wikipedia full-text search fallback ({lang}); not general web search","records":wiki(lang,q,True)}
def main():
    p=argparse.ArgumentParser();p.add_argument("cmd",choices=["wiki","search","xref"]);p.add_argument("lang");p.add_argument("target");p.add_argument("query");a=p.parse_args()
    try:
        lang=edition(a.lang)
        if a.cmd=="search": result=search(lang,a.query)
        elif a.cmd=="xref": result={"provider":f"Wikimedia interlanguage links ({lang}→{a.target})","records":xref(lang,a.target,a.query)}
        else: result={"provider":f"Wikipedia ({lang})","records":wiki(lang,a.query)}
        print(json.dumps(result,ensure_ascii=True))
    except (OSError,ValueError,http.client.HTTPException,TypeError,KeyError,AttributeError) as e:
        print(json.dumps({"error":clean(str(e),250)},ensure_ascii=True));sys.exit(1)
if __name__=="__main__":main()
