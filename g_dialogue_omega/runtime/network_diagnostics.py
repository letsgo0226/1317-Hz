"""Host read-only retrieval diagnostic adapter; no credentials, no external LLM.
Exact HTTP success status is unavailable from inherited transport, so report 2xx only."""
import json,re,http.client,socket,ssl
from urllib.parse import urlencode,quote
from datetime import datetime,timezone
class Diagnostics:
    def __init__(self,web,wiki):self.web=web;self.wiki=wiki;self.trace=[]
    def add(self,**d):
        d["at"]=datetime.now(timezone.utc).isoformat();self.trace=(self.trace+[d])[-12:]
    def fetch(self,url,provider):
        try:
            r=self.web.fetch(url)
            self.add(provider=provider,dns="PASS_INFERRED",tls="PASS_INFERRED",http="2xx; exact unavailable",parser="NOT_YET_PARSED",result_count=None)
            return r
        except (OSError,ValueError,http.client.HTTPException) as e:
            status=re.fullmatch(r"HTTP status (\d{3})",str(e))
            self.add(provider=provider,dns="FAIL" if isinstance(e,socket.gaierror) else "UNKNOWN",tls="FAIL" if isinstance(e,ssl.SSLError) else "UNKNOWN",http=status[1] if status else "UNKNOWN",parser="NOT_RUN",result_count=None,error=type(e).__name__)
            raise
    def search(self,q,lang):
        fallback="empty search results"
        try:
            _,media,body=self.fetch("https://html.duckduckgo.com/html/?"+urlencode({"q":q}),"DuckDuckGo")
            if media not in ("text/html","application/xhtml+xml"):raise ValueError("Unexpected search media")
            parser=self.web.SearchLinks();parser.feed(body)
            self.add(provider="DuckDuckGo",parser="PASS" if parser.rows else "NO_LINKS",result_count=len(parser.rows),dns="PASS_INFERRED",tls="PASS_INFERRED",http="2xx; exact unavailable")
            if parser.rows:return {"provider":"DuckDuckGo public HTML","records":parser.rows[:5]}
        except (OSError,ValueError,http.client.HTTPException) as e:
            if str(e)=="HTTP status 429":raise
            fallback=type(e).__name__+": general search failed"
            self.add(provider="DuckDuckGo",parser="FAILED_OR_UNAVAILABLE",result_count=None,dns="see prior",tls="see prior",http="see prior",fallback_reason=fallback)
        self.add(provider="Wikimedia full-text fallback",fallback_reason=fallback,result_count=None,parser="PENDING",dns="UNKNOWN",tls="UNKNOWN",http="UNKNOWN")
        try:
            records=self.wiki(lang,q,True)
            self.add(provider="Wikimedia full-text fallback",fallback_reason=fallback,result_count=len(records),parser="PASS",dns="PASS_INFERRED",tls="PASS_INFERRED",http="2xx; exact unavailable")
            return {"provider":"Wikipedia full-text fallback (not general web search)","records":records}
        except (OSError,ValueError,http.client.HTTPException) as e:
            status=re.fullmatch(r"HTTP status (\d{3})",str(e))
            self.add(provider="Wikimedia full-text fallback",fallback_reason=fallback,result_count=None,parser="NOT_RUN_OR_FAILED",dns="FAIL" if isinstance(e,socket.gaierror) else "UNKNOWN",tls="FAIL" if isinstance(e,ssl.SSLError) else "UNKNOWN",http=status[1] if status else "UNKNOWN")
            raise
    def read_page(self,url):
        host=__import__("urllib.parse",fromlist=["urlsplit"]).urlsplit(url).hostname
        try:
            records=self.web.website(url)
            self.add(provider="PUBLIC_PAGE:"+str(host),dns="PASS_INFERRED",tls="PASS_INFERRED",http="2xx; exact unavailable",parser="PASS",result_count=len(records))
            return records
        except (OSError,ValueError,http.client.HTTPException) as e:
            status=re.fullmatch(r"HTTP status (\d{3})",str(e))
            self.add(provider="PUBLIC_PAGE:"+str(host),dns="FAIL" if isinstance(e,socket.gaierror) else "UNKNOWN",tls="FAIL" if isinstance(e,ssl.SSLError) else "UNKNOWN",http=status[1] if status else "UNKNOWN",parser="FAILED_OR_UNAVAILABLE",result_count=None)
            raise
    def bibliographic(self,q,provider):
        if not 1<=len(q)<=500:raise ValueError("query limit")
        if provider=="OpenAlex":
            url="https://api.openalex.org/works?"+urlencode({"search":q,"per_page":3,"select":"id,display_name,doi"})
            _,media,body=self.fetch(url,provider);obj=json.loads(body);rows=obj.get("results",[])
            out=[]
            for r in rows[:3]:
                link=r.get("id","")
                if re.fullmatch(r"https://openalex\.org/W\d+",link) and isinstance(r.get("display_name"),str):
                    out.append({"kind":"BIBLIOGRAPHY","title":r["display_name"][:200],"text":"metadata only; no key, no paid plan","source":link,"status":"BIBLIOGRAPHIC_METADATA"})
        elif provider=="Wikidata":
            url="https://www.wikidata.org/w/api.php?"+urlencode({"action":"wbsearchentities","search":q,"language":"zh" if re.search(r"[\u3400-\u9fff]",q) else "en","format":"json","limit":3})
            _,media,body=self.fetch(url,provider);obj=json.loads(body);rows=obj.get("search",[])
            out=[]
            for r in rows[:3]:
                ident=r.get("id","")
                if re.fullmatch(r"Q\d+",ident) and isinstance(r.get("label"),str):
                    out.append({"kind":"LINK_ONLY","title":r["label"][:200],"text":"entity identifier only; unverified mapping","source":"https://www.wikidata.org/wiki/"+ident,"status":"UNVERIFIED_ENTITY_LINK"})
        else:raise ValueError("provider")
        if media!="application/json" and not media.endswith("+json"):raise ValueError("Expected JSON")
        self.add(provider=provider,dns="PASS_INFERRED",tls="PASS_INFERRED",http="2xx; exact unavailable",parser="PASS",result_count=len(out))
        return out
