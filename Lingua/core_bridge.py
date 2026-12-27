"""Bounded integration of the archived Anamnesis codec, actual G, and OCR evidence gates."""
from pathlib import Path
import json, sys, subprocess, hashlib, itertools, unicodedata, time, zlib
sys.path.insert(0,str(Path(__file__).resolve().parent / "bridge"))
import anamnesis as a

def actual_decode(text):
    b=text.encode("utf-8",errors="strict")
    if len(b)>4096: raise ValueError("UTF-8 byte cap")
    payload="0x"+a.enc(b)
    return a.g("decode",payload).decode("utf-8",errors="strict")

def credential_free_gate(flags:int):
    """Flags 1 native candidate, 2 OCR candidate, 4 matching independent readings.
    Bit 8 denotes candidate corroboration, never truth. Input bit 8 must be unset.
    OCR text must never be promoted by agreement alone."""
    if type(flags) is not int or not 0<=flags<8: raise ValueError("invalid flags")
    v=a.g_mask_step(flags,(7,8))
    return {"flags":flags,"corroborated":bool(v&8),"verified_against_ground_truth":False}

def benchmark():
    b=a.check_g()
    assert a.g("quine")==b and a.g("decode",a.g("self").strip().decode())==b
    assert a.g("omega").strip()==b"True"
    words=["","Cosmic Love","繁體中文：原文保留。","简体中文","日本語の縦書き","한국어","עברית","اللغة العربية","हिन्दी","Ελληνικά","ภาษาไทย","தமிழ்","Tiếng Việt","한글","é","e\u0301","𠮷","𝛼∑∀","🙂\u200d🚀","a\x00b","a\r\nb","A\u202eB"]
    for s in words: assert actual_decode(s)==s
    assert words[14]!=words[15] and unicodedata.normalize("NFC",words[14])==unicodedata.normalize("NFC",words[15])
    flags=[credential_free_gate(i) for i in range(8)]
    assert [r["flags"] for r in flags if r["corroborated"]]==[7]
    # A non-injective scan can erase one mark or entire line. Even perfect inverse of a code cannot restore the input.
    scan=lambda s:s.replace("\u0301","")
    assert scan("e")==scan("e\u0301") and "e"!="e\u0301"
    # The previously verified finite integer-valued Dirichlet samples are lossless but supply no missing information.
    cases=[tuple(x) for n in range(1,5) for x in itertools.product((0,1,65,255),repeat=n)]
    t=time.perf_counter()
    for x in cases:
        y=a.samples(list(x)); assert a.invert(y)==list(x)
    dur=time.perf_counter()-t
    raw=sum(len(x) for x in cases)
    samplebytes=sum(len(json.dumps(a.samples(list(x)),separators=(",",":")).encode()) for x in cases)
    # Identical observations under a many-to-one scan yield identical coefficient samples.
    def mapped(s):return a.samples(list(scan(s).encode()))
    assert mapped("e")==mapped("e\u0301")
    # Simple monotone finite correction policy: only accumulate review marks; never silently replace content.
    steps=0
    for mask in range(16):
        for proposed in range(16):
            next_=mask|proposed
            assert (next_|mask)==next_ and (next_|proposed)==next_
            steps+=1
    return {"core":{"size":len(b),"sha256":a.H(b),"quine":True,"self_decode":True,"omega":True},
            "actual_G_unicode_decode":len(words),"actual_G_gate":len(flags),"gate_evidence":flags,
            "dirichlet_roundtrips":len(cases),"dirichlet_input_bytes":raw,"dirichlet_json_bytes":samplebytes,
            "dirichlet_seconds":round(dur,4),"noninjective_scan_counterexample":True,
            "unicode_normalization_collision":True,"monotone_review_mask_checks":steps,
            "hardware_scope":"reuse prior horn4 RTL and prior CI; no actual physical hardware/RTL OCR equivalence",
            "interpretation":"Encoding does not restore omitted details; corroboration is not ground truth."}
if __name__=="__main__":print(json.dumps(benchmark(),ensure_ascii=False,indent=2))
