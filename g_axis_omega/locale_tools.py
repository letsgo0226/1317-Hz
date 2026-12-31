"""Unicode operations and explicit Wiki edition selection; not language understanding."""
import re,unicodedata,hashlib,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PINS={"G-chat.py":"c7736f79dbd23f5c4191b7504e91f7b4871286d6c822ecadf6da87c915ae1fc5","G-web.py":"e29d0c98075463f6e1bb391e1b2cf27b4384acf53943637ffe4bb6ba941031b9"}
ALIASES={"zh-tw":"zh","zh-hant":"zh","zh-cn":"zh","zh-hans":"zh","zh-hk":"zh"}
def pinned_module(filename,name):
    p=ROOT/filename
    if not p.exists(): p=ROOT.parent/"g_akasha_online"/filename
    if p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest()!=PINS[filename]: raise ValueError("Previous module integrity mismatch")
    spec=importlib.util.spec_from_file_location(name,p); mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def clean(s,n=12000):
    return "".join(c for c in str(s) if c in "\n\t\u200c\u200d" or not unicodedata.category(c).startswith("C"))[:n]
def key(s):
    return unicodedata.normalize("NFC",unicodedata.normalize("NFC",s).casefold())
def edition(code):
    code=code.strip().lower()
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*",code) or len(code)>32 or code in ("auto","www","api","localhost"): raise ValueError("Invalid Wikipedia edition")
    return ALIASES.get(code,code)
def guess(s):
    # A script heuristic is only a proposed edition, never a claim about language.
    scripts=set()
    for c in s:
        n=unicodedata.name(c,"")
        if any(x in n for x in ("HIRAGANA","KATAKANA")): scripts.add("ja")
        elif "HANGUL" in n: scripts.add("ko")
        elif "CJK UNIFIED" in n or "CJK COMPATIBILITY" in n: scripts.add("zh")
        elif "GREEK" in n: scripts.add("el")
        elif "CYRILLIC" in n: scripts.add("ru")
        elif "ARABIC" in n: scripts.add("ar")
        elif "HEBREW" in n: scripts.add("he")
        elif "DEVANAGARI" in n: scripts.add("hi")
        elif "THAI" in n: scripts.add("th")
        elif "BENGALI" in n: scripts.add("bn")
        elif "TAMIL" in n: scripts.add("ta")
    if "ja" in scripts: scripts.discard("zh")
    if "ko" in scripts: scripts.discard("zh")
    return (next(iter(scripts)),"script heuristic; ambiguous, use /lang") if len(scripts)==1 else ("en","default; ambiguous, use /lang")
def choose(setting,query):
    return guess(query) if setting=="auto" else (edition(setting),"explicit edition")
