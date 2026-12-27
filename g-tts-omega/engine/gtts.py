"""G–TTS–Ω finite, offline document narration runner. Engine dependencies are explicit."""
from __future__ import annotations
import argparse, hashlib, json, math, os, re, subprocess, sys, time, wave, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
def digest(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def verify_g():
    g=ROOT/"core/1317-Hz.sh"
    raw=g.read_bytes()
    if len(raw)!=1317 or hashlib.sha256(raw).hexdigest()!=SHA:raise ValueError("G core mismatch")
    def run(*args):return subprocess.check_output(["sh",str(g),*args],timeout=10)
    if run("quine")!=raw or run("decode",run("self").decode().strip())!=raw or run("omega").strip()!=b"True":raise ValueError("core reproduction failed")
    return SHA
def load_assets(assets,model):
    manifest=json.loads((ROOT/"engine/assets.json").read_text())
    for row in manifest:
        if model not in row["required_for"]:continue
        path=assets/row["path"]
        if not path.is_file() or digest(path)!=row["sha256"]:raise ValueError("missing or mismatched asset: "+row["path"])
    return manifest
def chunks(text):
    # Omit layout-only rules, never silently replace letters; keep originals in manifest.
    lines=[line.strip() for line in text.splitlines() if line.strip() and not re.fullmatch(r"[-=]+",line.strip())]
    out=[]
    for l in lines:
        cur=""
        for s in re.findall(r"[^，。；！？!?\.]+[，。；！？!?\.]*|[，。；！？!?\.]+",l):
            if cur and len(cur)+len(s)>65:out.append(cur);cur=""
            while len(s)>100:
                if cur:out.append(cur);cur=""
                out.append(s[:100]);s=s[100:]
            cur+=s
        if cur:out.append(cur)
    if "".join(out)!="".join(lines):raise ValueError("chunk coverage failure")
    if len(out)>256:raise ValueError("chunk cap")
    return out
class Neural:
    def __init__(self, model, assets):
        self.model=model; self.assets=Path(assets).resolve()
        load_assets(self.assets,model)
        os.environ["HF_HUB_OFFLINE"]="1";os.environ["TRANSFORMERS_OFFLINE"]="1"
        os.environ["NLTK_DATA"]=str(self.assets/"nltk_data")
        import numpy as np
        self.np=np
        if model=="prime":
            import onnxruntime as ort
            from g2pw import G2PWConverter
            from g2p_en import G2p
            sys.path.insert(0,str(self.assets))
            import frontend_bopomofo as F
            F._g2pw=G2PWConverter(model_dir=str(self.assets/"G2PWModel"),model_source=str(self.assets/"bert-tokenizer"),batch_size=32)
            F._g2pw.num_workers=0;F._g2pen=G2p();self.frontend=F
            opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
            self.session=ort.InferenceSession(str(self.assets/"prime.onnx"),sess_options=opts,providers=["CPUExecutionProvider"])
            self.rate=16000
        elif model=="breeze":
            import sherpa_onnx as s
            b=self.assets/"breeze"
            v=s.OfflineTtsVitsModelConfig(model=str(b/"breeze2-vits.onnx"),tokens=str(b/"tokens.txt"),lexicon=str(b/"lexicon.txt"))
            self.session=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(vits=v,num_threads=2,debug=False,provider="cpu"),max_num_sentences=1))
            self.lexicon={line.split()[0] for line in (b/"lexicon.txt").read_text().splitlines() if line.split()}
            self.rate=22050
        else:raise ValueError("unsupported engine")
    def render(self, text, speed=.75):
        if not .5<=speed<=2 or len(text)>4096:raise ValueError("render input budget")
        if not text.strip() or all(c.isspace() or unicodedata.category(c)[0] in "PS" for c in text):
            return self.np.zeros(round(self.rate*.15),self.np.float32),{"status":"layout_only","text":text}
        np=self.np; a=[]; trace=[]
        for t in chunks(text):
            if self.model=="prime":
                if any(c.isalpha() and not (c.isascii() or '\u3400'<=c<='\u9fff') for c in t):raise ValueError("unvalidated script")
                F=self.frontend
                normalized=F.text_norm.normalize(t)
                bopo=F._g2pw(normalized)[0]
                # Do not allow Han glyphs outside the model's known phoneme dictionary.
                missing=[c for c,p in zip(normalized,bopo) if '\u3400'<=c<='\u9fff' and p is None]
                if missing:raise ValueError("unknown pronunciation:"+repr(missing))
                o=F.text_to_ids(t)
                if not o["phone_ids"]:raise ValueError("empty phoneme sequence")
                blank=lambda s:np.array([[0]+[v for x in s for v in (x,0)]],np.int64)
                x=blank(o["phone_ids"])
                audio=self.session.run(None,{"x":x,"tone":blank(o["tone_ids"]),"lang":blank(o["lang_ids"]),"x_lengths":np.array([x.shape[1]],np.int64),"noise_scale":np.array([.667],np.float32),"length_scale":np.array([1/speed],np.float32)})[0].reshape(-1)
                trace.append({"text":t,"normalized":normalized,"phones":o["phones"],"tones":o["tone_ids"],"samples":int(len(audio))})
            else:
                missing=[c for c in t if c.isalnum() and c not in self.lexicon]
                if missing:raise ValueError("unknown pronunciation:"+repr(missing))
                v=self.session.generate(t,sid=0,speed=speed)
                if v.sample_rate!=self.rate:raise ValueError("unexpected sample rate")
                audio=np.asarray(v.samples,dtype=np.float32)
                trace.append({"text":t,"samples":int(len(audio)),"frontend":"stock character lexicon; punctuation may be omitted"})
            if len(audio)==0 or len(audio)>120*self.rate or not np.isfinite(audio).all():raise ValueError("invalid waveform")
            a.extend([audio,np.zeros(round(self.rate*.15),np.float32)])
        if not a:raise ValueError("empty rendering")
        y=np.concatenate(a);peak=float(np.max(np.abs(y)))
        if not 0<peak or len(y)>120*self.rate:raise ValueError("silent or excessively long render")
        scale=min(1.,.9/peak)
        return y*scale,{"status":"generated","trace":trace,"peak_scale":scale}
def save_wav(path, samples, rate):
    import numpy as np
    x=np.rint(np.clip(samples,-1,1)*32767).astype('<i2')
    with wave.open(str(path),'wb') as w:w.setparams((1,2,rate,len(x),'NONE','not compressed'));w.writeframes(x.tobytes())
    with wave.open(str(path),'rb') as w:assert w.getnframes()==len(x) and w.getframerate()==rate and w.readframes(len(x))==x.tobytes()
    return len(x)
def render_file(src,out,model,assets,speed=.75):
    verify_g(); src=Path(src);out=Path(out)
    if out.exists() or out.with_suffix(".json").exists():raise ValueError("output exists")
    if src.stat().st_size>8192:raise ValueError("single render input >8192 bytes; use document planner")
    text=src.read_text(encoding="utf-8")
    if not 0<len(text)<=4096:raise ValueError("text size")
    start=time.monotonic(); eng=Neural(model,assets); y,tr=eng.render(text,speed)
    n=save_wav(out,y,eng.rate)
    result={"model":model,"source_sha256":digest(src),"source_bytes":src.stat().st_size,"core_sha256":SHA,"speed":speed,"sample_rate":eng.rate,"samples":n,"seconds":n/eng.rate,"wav_sha256":digest(out),"runtime_seconds":time.monotonic()-start,"details":tr,"limitation":"Neural acoustic inference; speech fidelity and subjective quality not proved. No runtime network/API."}
    out.with_suffix(".json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
    return result
def main():
    p=argparse.ArgumentParser();sp=p.add_subparsers(dest="command",required=True)
    sp.add_parser("verify-core")
    r=sp.add_parser("render");r.add_argument("source");r.add_argument("output");r.add_argument("--model",choices=["prime","breeze"],required=True);r.add_argument("--assets",required=True);r.add_argument("--speed",type=float,default=.75)
    a=p.parse_args()
    if a.command=="verify-core":print(verify_g())
    else:print(json.dumps(render_file(a.source,a.output,a.model,a.assets,a.speed),ensure_ascii=False))
if __name__=="__main__":main()
