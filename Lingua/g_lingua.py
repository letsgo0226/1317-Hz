"""G–Lingua bounded local CLI. Source and outputs never transmitted."""
import argparse, hashlib, json, sys, os, subprocess
from pathlib import Path
from core_bridge import credential_free_gate, a
BASE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path,nargs='?')
    p.add_argument('--out',type=Path)
    p.add_argument('--verify-core',action='store_true')
    p.add_argument('--ocr',action='store_true')
    p.add_argument('--reverify',action='store_true')
    p.add_argument('--lang',default='auto')
    p.add_argument('--tts',action='store_true')
    p.add_argument('--tts-lang',default='en-US')
    p.add_argument('--tts-engine',choices=['flite','espeak-ng','melo-onnx'],default='flite')
    p.add_argument('--voice',default='slt')
    p.add_argument('--melo-model',type=Path)
    p.add_argument('--espeak-bin',default='espeak-ng')
    p.add_argument('--espeak-path',type=Path)
    p.add_argument('--read-conflicts',action='store_true',help='explicitly permit narration of unresolved provisional text')
    p.add_argument('--prefer-visual',action='store_true',help='propose high-confidence visual alternative while retaining original')
    p.add_argument('--format',choices=['wav','mp3','m4b','all'],default='mp3')
    p.add_argument('--speed',type=float,default=1.0)
    p.add_argument('--start',type=int,default=1)
    p.add_argument('--end',type=int)
    p.add_argument('--dpi',type=int,default=180)
    args=p.parse_args()
    g=a.check_g()
    if (BASE/'core/1317-Hz.sh').read_bytes()!=g:raise ValueError('immutable core mismatch')
    if args.verify_core:
        if a.g('quine')!=g or a.g('omega').strip()!=b'True' or a.g('decode',a.g('self').strip().decode())!=g:raise ValueError('G verification failed')
        print(json.dumps({'bytes':len(g),'sha256':a.H(g),'quine':True,'omega':True,'self_decode':True}))
        return
    if not args.source or not args.out or not (args.ocr or args.tts):p.error('source, --out, and --ocr and/or --tts required')
    src=args.source.resolve(); out=args.out.resolve()
    if not src.is_file():p.error('source is not a regular file')
    if out.exists():p.error('output already exists; use a fresh directory')
    if args.ocr:
        from lingua_ocr import process
        report=process(src,out,args.lang,args.reverify,args.prefer_visual,args.dpi,args.start,args.end)
        cache={}
        for page in report['pages']:
            for line in page['selected_lines']:
                # corroboration only exact text; engine segmentation/confidence never confers truth.
                alts={v['source']:v['text'] for v in line['alternatives']}
                flags=('native' in alts)+2*('visual' in alts)+4*('native' in alts and 'visual' in alts and alts['native']==alts['visual'])
                if flags not in cache:cache[flags]=credential_free_gate(flags)
                line['G_evidence_gate']=cache[flags]
        report['G_gate_policy']='same exact observations may corroborate a candidate, not establish ground truth'
        (out/'analysis.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        candidate=out/'text.txt'
    else:
        if src.suffix.lower() not in ('.txt','.md'):p.error('TTS only accepts UTF-8 text; PDF needs --ocr')
        if src.stat().st_size>65536:p.error('text input exceeds 64 KiB pilot cap')
        src.read_text(encoding='utf-8',errors='strict')
        out.mkdir(parents=True,exist_ok=False)
        candidate=src
    # Subprocess receives a fixed program and structured argv, not a shell string.
    if args.tts:
        if args.ocr and any(p['conflicts'] for p in report['pages']) and not args.read_conflicts:
            raise ValueError('OCR contains unresolved conflicts; candidate preserved. Review text or explicitly use --read-conflicts.')
        # The TTS adapter is called with exact candidate text (which may contain OCR errors).
        command=tts_command(candidate,out,args)
        subprocess.run(command,check=True,timeout=240)
    outputs={}
    for f in sorted(out.rglob('*')):
        if f.is_file():outputs[str(f.relative_to(out))]=a.H(f.read_bytes())
    print(json.dumps({'status':'CANDIDATE_REVIEW_REQUIRED' if args.ocr else 'DIGITAL_TTS_ONLY',
        'input_sha256':a.H(src.read_bytes()),'output_sha256':outputs,'private_local_only':True,
        'tts_note':'OCR candidate may contain errors; segment timing is not proof of pronunciation.' if args.tts else None},ensure_ascii=False,indent=2))

def tts_command(candidate,out,args):
    command=[sys.executable,str(BASE/'lingua_tts.py'),str(candidate),'--out',str(out/'audio'),'--engine',args.tts_engine,'--language',args.tts_lang,'--voice',args.voice,'--speed',str(args.speed),'--format', 'wav,mp3,m4b' if args.format=='all' else args.format,'--espeak-bin',args.espeak_bin]
    if args.melo_model:command+=['--melo-model',str(args.melo_model)]
    if args.espeak_path:command+=['--espeak-path',str(args.espeak_path)]
    return command
if __name__=='__main__':main()
