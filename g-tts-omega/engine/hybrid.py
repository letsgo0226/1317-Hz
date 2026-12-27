"""Local Taiwan Mandarin narration with explicit foreign voice selection; no third-party API."""
from __future__ import annotations
import argparse, json, re, time, math, os, tempfile, wave, hashlib, sys, unicodedata
from pathlib import Path
from collections import Counter
from gtts import verify_g, digest, save_wav
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'documents'))
import gtts_documents as docs
HAN=r'\u3400-\u9fff'
WORD=r'[A-Za-zÀ-ÖØ-öø-ÿĀā]+(?:[ \-’\'][A-Za-zÀ-ÖØ-öø-ÿĀā]+)*'
TOKEN=re.compile(rf'[-=]{{4,}}|{WORD}|[0-9]+(?:\.[0-9]+)?|.',re.S)
FR={'régime','bonjour','réflexion'}
DE={'Hegel','Guten Tag','Wissenschaft'}
UNCERTAIN={'Ātman','ātman','anātman'}
VERBAL={'〇':'零','→':'導向','＋':'加上','&':'和','/':'斜線','／':'斜線','>':'大於'}
PAUSE={'，':'，','。':'。','；':'，','：':'，','？':'？','！':'！','、':'、',',':'，','.':'。',';':'，',':':'，','!':'！','?':'？','\n':'。','\r':'',' ':'','\t':'','|':'，','｜':'，','–':'，','—':'，','…':'，','-':'，','‧':'，','·':'，','「':'','」':'','《':'','》':'','〈':'','〉':'','『':'','』':'','【':'','】':'','（':'，','）':'，','(':'，',')':'，','*':'','#':'','=':''}
DIGITS='零一二三四五六七八九'
def route(text):
    records=[]
    pos=0
    for m in TOKEN.finditer(text):
        raw=m.group();assert m.start()==pos
        p=m.start();pos=m.end()
        note=None
        if re.fullmatch('[-=]{4,}',raw):
            lang,spoken,note='layout','','horizontal rule'
        elif raw in VERBAL:
            # Markdown quote markers at start of lines represent layout, not magnitude.
            if raw=='>' and not text[text.rfind('\n',0,p)+1:p].strip():lang,spoken,note='layout','','markdown quote marker'
            else:lang,spoken,note='zh',VERBAL[raw],'spoken symbol'
        elif re.fullmatch(WORD,raw):
            lang='fr' if raw in FR else 'de' if raw in DE else 'en';spoken=raw
            if raw in UNCERTAIN:note='approximate romanized pronunciation; independent native verification needed'
            if raw.isupper() and len(raw)<=4:spoken=' '.join(raw);note='explicit abbreviation'
        elif re.fullmatch(r'[0-9]+(?:\.[0-9]+)?',raw):
            lang='zh'
            # digit-wise reading preserves exact digits and decimal point, including dates/reference pages.
            spoken=''.join(DIGITS[int(c)] if c.isdigit() else '點' for c in raw)
            note='explicit digit reading'
        elif re.fullmatch(f'[{HAN}]',raw):
            lang,spoken='zh',raw
        elif raw in PAUSE:
            lang,spoken,note='zh' if PAUSE[raw] else 'layout',PAUSE[raw],'punctuation/layout'
        elif raw.isspace():lang,spoken,note='layout','','whitespace'
        elif unicodedata.category(raw)[0] in 'PS':lang,spoken,note='unresolved','',f'unsupported symbol U+{ord(raw):04X}'
        else:lang,spoken,note='unresolved','',f'unsupported character U+{ord(raw):04X}'
        records.append({'start':m.start(),'end':m.end(),'source':raw,'voice':lang,'spoken':spoken,'note':note})
    assert pos==len(text) and ''.join(r['source'] for r in records)==text
    return records
def groups(records):
    out=[];lang=None;buf=''
    for r in records:
        v,t=r['voice'],r['spoken']
        if v=='unresolved':raise ValueError(r['note'])
        if not t:continue
        if lang!=v and buf:out.append((lang,buf));buf=''
        lang=v
        if buf and len(buf)+len(t)>65:out.append((lang,buf));buf=''
        buf+=t
        if v=='zh' and t.endswith(('。','？','！')) and len(buf)>=8:out.append((lang,buf));buf=''
    if buf:out.append((lang,buf))
    # Pure punctuation utterances deliberately become pauses.
    return [(v,t) for v,t in out if t.strip()]
class Hybrid:
    RATE=22050
    def __init__(self, assets, threads=2):
        import numpy as np, sherpa_onnx as s
        self.np=np;self.s=s;self.threads=threads;self.assets=Path(assets);self.sessions={}
        self.foreign={'en':'en_US-lessac-medium','fr':'fr_FR-siwis-medium','de':'de_DE-thorsten-medium'}
        self.lexicon={l.split()[0] for l in (self.assets/'breeze/lexicon.txt').read_text().splitlines() if l.split()}
        self.model_hashes={}
    def get(self, v):
        if v in self.sessions:return self.sessions[v]
        s=self.s
        if v=='zh':
            b=self.assets/'breeze'; model=b/'breeze2-vits.onnx'
            cfg=s.OfflineTtsVitsModelConfig(model=str(model),tokens=str(b/'tokens.txt'),lexicon=str(b/'lexicon.txt'))
        else:
            name=self.foreign[v];b=self.assets/('vits-piper-'+name);model=b/(name+'.onnx')
            cfg=s.OfflineTtsVitsModelConfig(model=str(model),tokens=str(b/'tokens.txt'),data_dir=str(b/'espeak-ng-data'))
        self.model_hashes[v]=digest(model)
        self.sessions[v]=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(vits=cfg,num_threads=self.threads,debug=False,provider='cpu'),max_num_sentences=1))
        return self.sessions[v]
    def render(self, text, speed=.75):
        if len(text)>4096 or not .5<=speed<=2:raise ValueError('render budget')
        np=self.np; rec=route(text); gr=groups(rec); samples=[]; stats=[]
        for v,t in gr:
            if not any(c.isalnum() for c in t):
                samples.append(np.zeros(round(.12*self.RATE),np.float32));stats.append({'voice':'pause','spoken':t});continue
            if v=='zh' and any(c.isalnum() and c not in self.lexicon for c in t):raise ValueError('unknown Chinese grapheme')
            tts=self.get(v);a=tts.generate(t,sid=0,speed=speed)
            x=np.asarray(a.samples,dtype=np.float32)
            if len(x)==0 or not np.isfinite(x).all() or len(x)>120*a.sample_rate:raise ValueError('invalid acoustic output')
            if a.sample_rate!=self.RATE:
                from scipy.signal import resample_poly
                g=math.gcd(a.sample_rate,self.RATE);x=resample_poly(x,self.RATE//g,a.sample_rate//g).astype(np.float32)
            rms=float(np.sqrt(np.mean(x*x)));peak=float(np.max(np.abs(x)))
            if not 0<rms<=1 or not peak>1e-5:raise ValueError('silent linguistic output')
            # Consistent level across voice transitions, with peak protection.
            gain=min(.85/peak,10**(-23/20)/rms,3.)
            samples.append(x*gain);samples.append(np.zeros(round(.12*self.RATE),np.float32))
            stats.append({'voice':v,'spoken':t,'samples':len(x),'gain':gain,'model_sha256':self.model_hashes[v]})
        y=np.concatenate(samples) if samples else np.zeros(round(.15*self.RATE),np.float32)
        if len(y)>120*self.RATE:raise ValueError('segment audio duration cap')
        return y,{'routes':rec,'utterances':stats}
def run_job(source,job,assets,max_segments,speed,threads):
    if not 1<=max_segments<=256 or not 1<=threads<=4:raise ValueError('execution bound')
    verify_g();job=Path(job);source=Path(source)
    if not job.exists():docs.build_plan(source,job,max_bytes=480)
    state=docs.verify_plan(job)
    if digest(source)!=state['source_sha256']:raise ValueError('source changed')
    eng=Hybrid(assets,threads);text=(job/'extracted.txt').read_bytes()
    reportdir=job/'render-traces';reportdir.mkdir(exist_ok=True)
    for seg in docs.pending_segments(job)[:max_segments]:
        sid=seg['id']; start=time.monotonic()
        if time.monotonic()-RUN_START>7200:break
        chunk=text[seg['start']:seg['end']].decode('utf-8')
        x,trace=eng.render(chunk,speed)
        target=job/'artifacts'/f'{sid:06d}.wav'
        trfile=reportdir/f'{sid:06d}.json'
        # Interrupted orphan is never overwritten; require explicit reconciliation.
        if target.exists() or trfile.exists():raise ValueError('orphan artifact: inspect before reuse')
        with tempfile.TemporaryDirectory(dir=job) as tmp:
            temp=Path(tmp)/f'{sid:06d}.wav'
            n=save_wav(temp,x,eng.RATE)
            tr={'segment':sid,'source_start':seg['start'],'source_end':seg['end'],'source_sha256':seg['sha256'],'samples':n,'rate':eng.RATE,'speech':trace,'audio_sha256':digest(temp),'seconds':n/eng.RATE,'runtime':time.monotonic()-start}
            trfile.write_text(json.dumps(tr,ensure_ascii=False,indent=1),'utf-8')
            docs.record_artifact(job,sid,temp,{'engine':'breeze-piper-hybrid','speed':speed,'rate':eng.RATE,'samples':n,'trace_sha256':digest(trfile)})
        print(json.dumps({'segment':sid,'samples':n,'elapsed':time.monotonic()-start},ensure_ascii=False),flush=True)
    st=docs.verify_plan(job)
    if st['pending']==0:
        # Stream verified PCM into a single WAV preserving segment order.
        output=job/'complete.wav'
        if not output.exists():
            cp=json.loads((job/'checkpoint.json').read_text())
            part=job/'complete.tmp.wav'
            with wave.open(str(part),'wb') as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(eng.RATE)
                count=0
                for k,rec in sorted(cp['artifacts'].items(),key=lambda i:int(i[0])):
                    with wave.open(str(job/'artifacts'/rec['file']),'rb') as r:
                        assert r.getframerate()==eng.RATE and r.getnchannels()==1 and r.getsampwidth()==2
                        count+=r.getnframes();assert count<=eng.RATE*7200
                        w.writeframes(r.readframes(r.getnframes()))
            os.replace(part,output)
        print(json.dumps({'complete':True,'sha256':digest(output),**st}),flush=True)
    else:print(json.dumps({'complete':False,**st}),flush=True)
    return st
RUN_START=time.monotonic()
def main():
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('job');p.add_argument('--assets',required=True);p.add_argument('--max-segments',type=int,default=128);p.add_argument('--speed',type=float,default=.75);p.add_argument('--threads',type=int,default=2);a=p.parse_args()
    run_job(a.source,a.job,a.assets,a.max_segments,a.speed,a.threads)
if __name__=='__main__':main()
