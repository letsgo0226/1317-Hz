#!/usr/bin/env python3
"""Bounded, local-only document-to-speech. PCM clock is canonical."""
import argparse, hashlib, json, pathlib, re, shutil, struct, subprocess, sys, tempfile, time, wave
ROOT=pathlib.Path(__file__).resolve().parent
RATE=24000
MAX_CHARS=4000
MAX_SEGMENTS=64
MAX_SECONDS=600
CHUNK_MAX_SECONDS=60
MAX_INPUT=24000
FLITE_VOICES={'awb','kal','kal16','rms','slt'}
# Explicit mappings, not automatic dialect claims.
ESPEAK_LOCALES={'en-US':'en-us','en-GB':'en-gb','zh-TW':'cmn','zh-CN':'cmn','fr-FR':'fr-fr','de-DE':'de','es-ES':'es','it-IT':'it','ja-JP':'ja','ru-RU':'ru','pt-BR':'pt-br'}
class Blocked(ValueError): pass
def require(ok,why):
    if not ok: raise Blocked(why)
def sha256(data): return hashlib.sha256(data).hexdigest()
def file_sha(path): return sha256(path.read_bytes())
def command(argv,timeout=45,**kw):
    p=subprocess.run([str(x) for x in argv],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False,**kw)
    require(p.returncode==0,f'{argv[0]} failed (exit {p.returncode}): '+p.stderr.decode('utf-8','replace')[-1000:])
    return p.stdout
def prepare_segments(raw,languages):
    require(len(raw)<=MAX_INPUT,"UTF-8 input too large")
    s=raw.decode('utf-8','strict')
    require(0<len(s)<=MAX_CHARS,"text length outside 1–4000 characters")
    require(not any(ord(c)<32 and c not in '\t\n\r\f' for c in s),"unsupported control characters")
    lines=s.splitlines(keepends=True)
    require(len(lines)<=MAX_SEGMENTS,"more than 64 source segments")
    require(bool(languages) and len(languages) in (1,len(lines)),"one language or one explicit locale per source line required")
    start=0; cstart=0; rows=[]
    for i,line in enumerate(lines):
        b=line.encode('utf-8'); spoken=line.rstrip('\r\n\f').strip(); require(len(spoken)<=160,"line too long; split into <=160-character lines")
        rows.append(dict(id=i,source_text=line,spoken_input=spoken,source_utf8_start=start,source_utf8_end=start+len(b),source_codepoint_start=cstart,source_codepoint_end=cstart+len(line),source_segment_sha256=sha256(b),language=languages[i] if len(languages)>1 else languages[0],layout_delimiter='form_feed' if '\f' in line else None))
        start+=len(b); cstart+=len(line)
    require(any(r['spoken_input'] for r in rows),"no spoken text")
    require(b''.join(r['source_text'].encode('utf-8') for r in rows)==raw,"segmentation is not lossless")
    return rows
def check_locale(row,engine,voice):
    s=row['spoken_input']; locale=row['language']
    if not s: return
    if engine=='flite':
        require(locale=='en-US' and voice in FLITE_VOICES,"Flite candidate only supports explicit en-US and installed stock voices")
        require(re.fullmatch(r"[A-Za-z0-9 \t,.;:!?()'\-]+",s) is not None,"Flite unsupported characters; no silent substitution")
        require(any(c.isalnum() for c in s),"punctuation-only segment")
    elif engine=='espeak-ng':
        require(locale in ESPEAK_LOCALES,"unregistered eSpeak locale; no silent fallback")
        require(all(c.isalpha() or c.isdigit() or c.isspace() or c in "，。！？；：、（）「」『』《》,.!?;:'()-" for c in s),"unverified eSpeak symbols")
        require(any(c.isalnum() for c in s),"punctuation-only segment")
    elif engine=='melo-onnx':
        require(locale in ('zh-CN','zh-TW'),"pinned Melo adapter supports Mandarin candidate only, not Taiwanese dialect")
    else: raise Blocked('unknown engine')
def ffmpeg_wav(source,target):
    command(['ffmpeg','-v','error','-nostdin','-n','-i',source,'-ar',str(RATE),'-ac','1','-c:a','pcm_s16le',target])
def pcm_info(p):
    with wave.open(str(p),'rb') as w:
        require((w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,RATE),"not canonical PCM")
        n=w.getnframes(); require(0<n<=RATE*CHUNK_MAX_SECONDS,"invalid segment duration")
        data=w.readframes(n); require(len(data)==2*n,"truncated PCM")
    values=struct.iter_unpack('<h',data); peak=max(abs(v[0]) for v in values)
    require(0<peak<32768,"silent or negative rail-clipped audio")
    return n,data,peak
def probe(p):
    return json.loads(command(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]))
def qversion(exe):
    flag='--version' if exe=='espeak-ng' else '-version'
    return command([exe,flag]).decode('utf-8','replace').splitlines()[0]
def render(source,out,*,engine='flite',languages=('en-US',),voice='slt',speed=1.0,formats=('wav','mp3','m4b'),melo_model=None,espeak_bin='espeak-ng',espeak_path=None):
    source=pathlib.Path(source); out=pathlib.Path(out)
    require(source.is_file() and not source.is_symlink(),"source must be a regular local file")
    require(source.stat().st_size<=MAX_INPUT,"input exceeds byte limit")
    raw=source.read_bytes(); rows=prepare_segments(raw,list(languages))
    require(0.5<=speed<=1.5,"speed outside 0.5–1.5")
    require(set(formats)<= {'wav','mp3','m4b'} and len(formats)>0,"invalid output format")
    require(not out.exists() and not out.is_symlink(),"refusing to overwrite output directory")
    require(out.parent.is_dir(),"output parent does not exist")
    for r in rows:check_locale(r,engine,voice)
    t0=time.monotonic()
    metadata={"engine":engine,"voice":voice,"speed":speed}
    if engine=='flite':
        metadata.update(engine_version=qversion('ffmpeg'),voice_note="Stock US English concatenative speech; no perceptual naturalness certification.")
    elif engine=='espeak-ng':
        require(shutil.which(espeak_bin) is not None,"eSpeak NG not installed")
        metadata.update(voice={loc:ESPEAK_LOCALES[loc] for loc in {r['language'] for r in rows if r['spoken_input']}},engine_version=command([espeak_bin,'--version']).decode('utf-8','replace').splitlines()[0],voice_note="Formant speech candidate; locale mapping not dialect certification; no human review.")
        args=[espeak_bin]+(['--path='+str(espeak_path)] if espeak_path else [])
        for loc in {r['language'] for r in rows if r['spoken_input']}:
            voice_arg=ESPEAK_LOCALES[loc]
            # eSpeak may fall back on invalid voice; check voice selection explicitly.
            listing=command(args+['--voices='+voice_arg]).decode('utf-8','replace').splitlines()
            require(len(listing)>1,"requested eSpeak voice unavailable")
    elif engine=='melo-onnx':
        require(melo_model is not None and speed==.75,"explicit pinned Melo model and fixed 0.75 speed required")
    with tempfile.TemporaryDirectory(prefix='.lingua-tts-',dir=out.parent) as tmp:
        d=pathlib.Path(tmp)
        speech=[r for r in rows if r['spoken_input']]
        if engine=='melo-onnx':
            helper=ROOT/'r_omega_baseline'/'engine'/'melo.py'
            result=json.loads(command([sys.executable,helper,pathlib.Path(melo_model).resolve(),d.resolve()],timeout=180,input=json.dumps([r['spoken_input'] for r in speech],ensure_ascii=False).encode('utf-8')))
            metadata.update(result)
        pcm=d/'speech.wav'; cursor=0; idx=0
        with wave.open(str(pcm),'wb') as writer:
            writer.setnchannels(1); writer.setsampwidth(2); writer.setframerate(RATE)
            for r in rows:
                require(time.monotonic()-t0<=180,'speech processing wall-time budget exceeded')
                r['start_sample']=cursor
                if r['spoken_input']:
                    stem=f'segment-{idx:02}'
                    p=d/(stem+'.wav')
                    if engine=='flite':
                        name=stem+'.txt'; (d/name).write_text(r['spoken_input'],encoding='utf-8')
                        # Fixed ASCII basename and allowlisted voice; input content is only file data.
                        flite_input=f'flite=textfile={name}:voice={voice}'
                        command(['ffmpeg','-v','error','-nostdin','-n','-f','lavfi','-i',flite_input,'-af',f'atempo={speed}','-ar',str(RATE),'-ac','1','-c:a','pcm_s16le',p.resolve()],cwd=d)
                    elif engine=='melo-onnx':
                        ffmpeg_wav(d/f'speech-{idx}.wav',p)
                    elif engine=='espeak-ng':
                        x=d/(stem+'-native.wav')
                        cmd=[espeak_bin]+(['--path='+str(espeak_path)] if espeak_path else [])+['-v',ESPEAK_LOCALES[r['language']],'-s',str(round(175*speed)),'-w',x,'--stdin']
                        command(cmd,input=r['spoken_input'].encode('utf-8'))
                        ffmpeg_wav(x,p)
                    n,data,peak=pcm_info(p)
                    cursor+=n; require(cursor<=RATE*MAX_SECONDS,"output duration limit")
                    writer.writeframes(data)
                    r['segment_pcm_sha256']=sha256(data); r['segment_peak_i16']=peak
                    idx+=1
                else:r['segment_pcm_sha256']=sha256(b'');r['segment_peak_i16']=0
                r.update(end_sample=cursor,start_seconds=r['start_sample']/RATE,end_seconds=cursor/RATE,pronunciation_accuracy=None)
        require(cursor>0,"empty PCM")
        with wave.open(str(pcm),'rb') as reader:require(reader.getnframes()==cursor,"PCM master duration mismatch")
        results={}
        for fmt in sorted(set(formats)|{'wav'}):
            p=d/('speech.'+fmt)
            if fmt=='mp3':
                command(['ffmpeg','-v','error','-nostdin','-n','-i',pcm,'-c:a','libmp3lame','-b:a','96k',p])
            elif fmt=='m4b':
                command(['ffmpeg','-v','error','-nostdin','-n','-i',pcm,'-c:a','aac','-b:a','96k','-f','mp4','-movflags','+faststart',p])
            info=probe(p); stream=info['streams'][0]
            require(stream['codec_type']=='audio' and int(stream['sample_rate'])==RATE,"wrong audio stream")
            command(['ffmpeg','-v','error','-nostdin','-xerror','-i',p,'-f','null','-'])
            results[p.name]={'sha256':file_sha(p),'size':p.stat().st_size,'codec':stream['codec_name'],'sample_rate':RATE,'channels':stream['channels'],'container_duration':float(info['format']['duration']),'full_decode_passed':True}
        manifest={'schema':'G-Lingua-TTS/v0.1','input_sha256':sha256(raw),'input_utf8_bytes':len(raw),'input_codepoints':len(raw.decode('utf-8')),'engine':metadata,'pcm_sample_rate':RATE,'pcm_total_samples':cursor,'duration_seconds':cursor/RATE,'segments':rows,'outputs':results,'wall_seconds':round(time.monotonic()-t0,6),'alignment_claim':'Exact boundaries and digests in PCM master only; no word/phoneme alignment. MP3/AAC padding and lossy coding may differ.','quality_claim':'Generated and decodable, not verified pronunciation, intelligibility, human naturalness or dialect. No ASR or human evaluation performed.'}
        (d/'speech-index.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (d/'source.txt').write_bytes(raw)
        created=False
        try:
            out.mkdir(mode=0o700); created=True
            for name in [*results,'speech-index.json','source.txt']:
                with (d/name).open('rb') as src,(out/name).open('xb') as dst:shutil.copyfileobj(src,dst)
        except Exception:
            if created:shutil.rmtree(out)
            raise
    return manifest
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=pathlib.Path);p.add_argument('--out',type=pathlib.Path,required=True)
    p.add_argument('--engine',choices=['flite','espeak-ng','melo-onnx'],default='flite')
    p.add_argument('--language',default='en-US',help='explicit locale or comma-separated locale per source line')
    p.add_argument('--voice',default='slt');p.add_argument('--speed',type=float,default=1.)
    p.add_argument('--format',default='wav,mp3,m4b');p.add_argument('--melo-model',type=pathlib.Path)
    p.add_argument('--espeak-bin',default='espeak-ng');p.add_argument('--espeak-path',type=pathlib.Path)
    a=p.parse_args()
    try:
        report=render(a.source,a.out,engine=a.engine,languages=a.language.split(','),voice=a.voice,speed=a.speed,formats=a.format.split(','),melo_model=a.melo_model,espeak_bin=a.espeak_bin,espeak_path=a.espeak_path)
        print(json.dumps({"output":str(a.out),"pcm_duration_seconds":report['duration_seconds'],"segments":len(report['segments'])},ensure_ascii=False))
    except (OSError,ValueError,subprocess.SubprocessError) as e:
        print('BLOCKED: '+str(e),file=sys.stderr); return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
