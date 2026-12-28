"""Offline acceptance for local pilot; formal compilation requires pinned toolchain."""
import argparse,hashlib,json,os,pathlib,subprocess,re,sys
ROOT=pathlib.Path(__file__).resolve().parent
def run(args,cwd):
 p=subprocess.run(args,cwd=cwd,capture_output=True,text=True,check=False,timeout=180)
 print(p.stdout,end='');print(p.stderr,end='')
 if p.returncode:raise RuntimeError(f"{args[0]} exit {p.returncode}")
 return p.stdout,p.stderr
def audit(source,output):
 src=source.read_text()
 src=re.sub(r"(?s)/-.*?-/|--[^\n]*","",src)
 assert not re.search(r"\b(sorry|admit|axiom|native_decide)\b",src),source
 expected=len(re.findall(r"(?m)^\s*(?:private\s+)?theorem\s+",src))
 a=re.findall(r"'([^']+)' (depends on axioms: \[([^]]*)\]|does not depend on any axioms)",output)
 assert len(a)==expected,(source,expected,len(a))
 assert len(set(x[0] for x in a))==len(a)
 for _,_,axs in a:
  assert set(x.strip() for x in axs.split(",") if x.strip())<={"propext","Classical.choice","Quot.sound"}
 return expected
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_access():
 a=ROOT/'access';data=json.loads((a/'ocr-evidence.json').read_text())
 assert len(data['results'])==3
 for r in data['results']:
  l=r['lang'];assert digest(a/'fixtures'/f'{l}.png')==r['image_sha256']
  assert digest(a/'fixtures'/f'{l}.txt')==r['text_sha256']
  assert r['normalized_cer']>=0 and r['edit_count']>=0
  assert r['mean_word_confidence'] is not None
 assert digest(a/'fixtures'/'synthetic.epub')==data['epub_sha256']
 assert digest(a/'fixtures'/'original-utf8.txt')==data['txt_sha256']
 voices=json.loads((a/'tts-evidence.json').read_text())
 for r in voices:
  w=a/'fixtures'/(r['lang']+'.wav');assert digest(w)==r['wav_sha256']
  assert digest(a/'fixtures'/(r['lang']+'.txt'))==r['input_sha256']
  assert r['peak_pcm']<32767 and r['rms_pcm']>0
  if os.environ.get('VERIFY_AUDIO','1')=='1':
   run(['ffmpeg','-v','error','-xerror','-i',str(w),'-f','null','-'],ROOT)
 print("ACCESS_ARTIFACT_RECONCILIATION_PASS; TTS decode not listener certification")
def main():
 p=argparse.ArgumentParser();p.add_argument('--lean');p.add_argument('--mathlib');p.add_argument('--skip-media',action='store_true');p.add_argument('--core',default=str(ROOT/'integration'/'1317-Hz.sh'));args=p.parse_args()
 assert pathlib.Path(args.core).stat().st_size==1317 and digest(pathlib.Path(args.core))=="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
 for sub in ['knowledge','life','integration']:
  run([sys.executable,'-B','-m','unittest','discover','-v'],ROOT/sub)
 if not args.skip_media: verify_access()
 else: print("MEDIA_TESTS_NOT_RUN (public verification excludes media assets)")
 if (ROOT/'access/open-corpus/Meno-PG1643.txt').is_file():
  run([sys.executable,'-B','preserve.py'],ROOT/'integration')
 else: print("CORPUS_NOT_PACKAGED: public CI omits optional complete source")
 if args.lean and args.mathlib:
  assert subprocess.check_output(["git","-C",args.mathlib,"rev-parse","HEAD"],text=True).strip()=="f897ebcf72cd16f89ab4577d0c826cd14afaafc7"
  counts={}
  paths=[ROOT/'knowledge/Funding.lean',ROOT/'integration/Safety.lean']+sorted(p for p in (ROOT/'formal').glob('*.lean') if p.name in {'Core.lean','Risks.lean','Series.lean','PriceLimit.lean','SurvivalEquivalence.lean'})
  for source in paths:
   if source.parent.name=='formal':
    lake=str(pathlib.Path(args.lean).parent/'lake')
    output,_=run([lake,'env','lean','-DwarningAsError=true',str(source)],pathlib.Path(args.mathlib))
   else:output,_=run([args.lean,'-DwarningAsError=true',str(source)],source.parent)
   counts[source.name]=audit(source,output)
  print("FORMAL_AUDIT_PASS",json.dumps(counts),sum(counts.values()))
 else: print("FORMAL_NOT_RERUN: use --lean AND --mathlib")
 print("BOUNDED_OFFLINE_ACCEPTANCE_PASS; clinical, global deployment, OCR generality and public CI independent")
if __name__=='__main__':main()
