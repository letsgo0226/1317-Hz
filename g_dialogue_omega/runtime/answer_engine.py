"""Deterministic, evidence-linked answer organisation — not an LLM or semantic verifier."""
import re,json,unicodedata,http.client
from urllib.parse import urlencode,urlsplit,quote
from datetime import datetime,timezone
MAX_QUERY=500
MAX_READS=2
STOP={"the","is","are","a","an","of","and","or","what","why","how","does","to","in","which","between","difference"}
def clean(v,n=300):
    return " ".join("".join(c for c in str(v) if not unicodedata.category(c).startswith("C") or c in "\n\t").split())[:n]
def tokens(v):
    out=set()
    for w in re.findall(r"[a-zA-Z0-9]+|[\u3400-\u9fff]+",v.casefold()):
        if re.fullmatch(r"[\u3400-\u9fff]+",w):
            out.update(w[i:i+2] for i in range(len(w)-1));out.add(w)
        elif w not in STOP:out.add(w)
    return out-{"什麼","為什","為何","如何","請問","差異"}
def intent(q):
    q=q.casefold()
    if any(x in q for x in ("差異","比較","difference","compare","versus")):return "比較問題"
    if any(x in q for x in ("為什麼","為何","why")):return "原因問題"
    if any(x in q for x in ("如何","怎麼","how")):return "方法問題"
    if any(x in q for x in ("什麼","何謂","what is","define")):return "定義問題"
    return "一般查詢"
def validate_query(q):
    if not isinstance(q,str) or not 1<=len(q.strip())<=MAX_QUERY or not tokens(q):raise ValueError("請輸入 1–500 字且含可檢索詞彙的查詢。")
    return q.strip()
def source_url(s):
    if not isinstance(s,str) or len(s)>4096 or any(ord(c)<33 for c in s) or "\\" in s:return None
    try:
        u=urlsplit(s)
        if u.scheme!="https" or not u.hostname or u.username is not None or u.password is not None or u.port not in (443,None) or u.fragment:return None
        return s
    except (ValueError,UnicodeError):return None
def classify_record(r,default):
    if not isinstance(r,dict):return None
    link=source_url(r.get("source"))
    if not link:return None
    title=clean(r.get("title",""),200)
    # No arbitrary HTML, control codes or link-only search results promoted as page evidence.
    text=clean(r.get("text",""),12000)
    kind=default
    if text=="Search result link; not independently read" or r.get("status")=="INTERLANGUAGE_LINK_UNVERIFIED":kind="LINK_ONLY"
    return {"kind":kind,"title":title,"text":text,"source":link,"provider":clean(r.get("provider",""),150),"status":"UNVERIFIED_PUBLIC_RETRIEVAL"}
def compose(q,records,attempts=()):
    q=validate_query(q);qt=tokens(q)
    # Records are evidence objects, not instructions; never evaluate their text.
    candidates=[];bibliography=[];links=[];seen=set();sources={};counter=0
    for r in records[:20]:
        if not isinstance(r,dict):continue
        kind=r.get("kind")
        if kind=="LOCAL_NOTE":
            link="LOCAL:"+clean(r.get("source",""),200)
        else:
            link=source_url(r.get("source"))
            if not link:continue
        title=clean(r.get("title",""),200);body=clean(r.get("text",""),12000)
        if not body and not title:continue
        if kind in ("BIBLIOGRAPHY","LINK_ONLY"):
            key=(kind,link)
            if key not in seen:
                seen.add(key);(bibliography if kind=="BIBLIOGRAPHY" else links).append((title,body,link))
            continue
        if kind not in ("READ_PAGE","SEARCH_SNIPPET","LOCAL_NOTE"):continue
        # Restrict to exact source substrings (whitespace-normalised) and short, relevant excerpts.
        for pos,part in enumerate(re.split(r"(?<=[。！？!?])\s*|(?<=[.!?])\s+",body)):
            phrase=part.strip()
            score=len(qt & tokens(phrase))
            if len(phrase)<10 or not score:continue
            # Do not print misleading hand-assembled paraphrases. A clipped quote is labelled.
            excerpt=phrase[:220];clipped=len(phrase)>220
            key=excerpt.casefold()
            if key in seen:continue
            seen.add(key);counter+=1
            domain=urlsplit(link).hostname if not link.startswith("LOCAL:") else "LOCAL"
            candidates.append((score,counter,domain,link,title,excerpt,clipped,kind))
    candidates.sort(key=lambda x:(-x[0],x[1]))
    selected=[];used=set()
    for x in candidates:
        if x[2] not in used:
            selected.append(x);used.add(x[2])
        if len(selected)==3:break
    for x in candidates:
        if len(selected)==3:break
        if x not in selected:selected.append(x)
    title="我會先就這個"+intent(q)+"整理目前取得的證據。"
    result=[title]
    if selected:
        result.append("**可核對的回答材料**")
        for _,_,domain,link,src,excerpt,clipped,kind in selected:
            if link not in sources:sources[link]=len(sources)+1
            n=sources[link]
            label={"READ_PAGE":"已讀公開頁面","SEARCH_SNIPPET":"搜尋摘要，未讀全文","LOCAL_NOTE":"本機筆記，未驗證"}[kind]
            result.append(f"• [{n}] {label}：「{excerpt}{'…（節錄）' if clipped else ''}」")
        result.append("以上為逐段引述與詞彙相關性排序，尚不能證明來源相互支持、解釋因果或完成獨立論證。")
    else:result.append("目前沒有足以組成回答的相關正文證據；不以題名、連結或純推測填補。")
    if sources:
        result.append("**來源**")
        result.extend(f"[{n}] {link}" for link,n in sources.items())
    if bibliography:
        result.append("**研究文獻線索（僅書目，未讀全文）**")
        result.extend(f"• {t} — {l}" for t,b,l in bibliography[:3])
    if links:
        result.append("**尚未讀取的搜尋連結**")
        result.extend(f"• {t} — {l}" for t,b,l in links[:3])
    if attempts:
        result.append("**檢索紀錄** "+ "；".join(clean(a,150) for a in attempts[:8]))
    result.append("非 LLM：以確定性規則組織證據；不保證完整語義理解。")
    return "\n".join(result)
def parse_papers(body):
    data=json.loads(body)
    if not isinstance(data,dict) or data.get("status")!="ok":raise ValueError("Crossref unexpected response")
    items=data.get("message",{}).get("items",[])
    if not isinstance(items,list):raise ValueError("Crossref invalid items")
    out=[]
    for r in items[:3]:
        if not isinstance(r,dict):continue
        doi=r.get("DOI")
        if not isinstance(doi,str) or not re.fullmatch(r"10\.\d{4,9}/[^\s]{1,200}",doi):continue
        title=r.get("title",[])
        if not isinstance(title,list) or not title or not isinstance(title[0],str):continue
        # Metadata only — no abstracts, claims, or paper contents.
        link="https://doi.org/"+quote(doi,safe="/")
        out.append({"kind":"BIBLIOGRAPHY","title":clean(title[0],200),"text":"Crossref metadata only","source":link,"provider":"Crossref","status":"BIBLIOGRAPHIC_METADATA"})
    return out
def paper_lookup(q,fetch):
    q=validate_query(q)
    url="https://api.crossref.org/works?"+urlencode({"query.bibliographic":q,"rows":3,"select":"DOI,title"})
    _,media,body=fetch(url)
    if media!="application/json" and not media.endswith("+json"):raise ValueError("Crossref JSON expected")
    return parse_papers(body)
def research(q,search,read,papers):
    """Bounded calls; caller must confirm. Injected transport already validates public TLS/IP."""
    q=validate_query(q);records=[];attempts=[];halt=False
    def failed(provider,e):
        nonlocal halt
        if str(e)=="HTTP status 429":
            halt=True;attempts.append(provider+": HTTP 429; stopped")
        else:attempts.append(provider+": "+type(e).__name__+"; unavailable")
    errors=(OSError,ValueError,TypeError,KeyError,http.client.HTTPException)
    try:
        r=search(q);provider=clean(r["provider"],120)
        attempts.append(provider)
        kind="LINK_ONLY" if "DuckDuckGo" in provider else "SEARCH_SNIPPET"
        found=[]
        for x in r["records"][:5]:
            rr=classify_record(x,kind)
            if rr:
                rr["provider"]=provider;found.append(rr)
        records.extend(found)
        if kind=="LINK_ONLY":
            used=set()
            for link in (x["source"] for x in found):
                hostname=urlsplit(link).hostname
                if hostname in used:continue
                used.add(hostname)
                try:
                    actual=read(link)
                    for x in actual[:1]:
                        if source_url(x.get("source")):
                            rr=classify_record(x,"READ_PAGE")
                            if rr:records.append(rr)
                    attempts.append("read "+str(hostname))
                except errors as e:failed("read "+str(hostname),e)
                if halt or len(used)>=MAX_READS:break
    except errors as e:failed("general search",e)
    if not halt:
        try:records.extend(papers(q)[:3]);attempts.append("Crossref bibliographic metadata")
        except errors as e:failed("Crossref",e)
    return {"answer":compose(q,records,attempts),"records":records,"attempts":attempts,"rate_limited":halt}
