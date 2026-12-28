"""Two open-license neural voices; synthetic fixtures only. No external TTS API."""
from pathlib import Path
import os,subprocess,hashlib,wave,struct,math,json,sys
ROOT=Path(__file__).resolve().parent
PIPER=os.environ.get("PIPER_PYTHON",sys.executable)
rows=[("eng","en_US-ljspeech-medium","LJ Speech dataset public domain", "https://keithito.com/LJ-Speech-Dataset/"),("fra","fr_FR-siwis-low","SIWIS dataset CC BY 4.0", "https://datashare.is.ed.ac.uk/handle/10283/2353")]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
out=[]
for lang,voice,lic,source in rows:
 model=ROOT/'models'/(voice+'.onnx');config=model.with_suffix('.onnx.json')
 text=ROOT/'fixtures'/(lang+'.txt'); audio=text.with_suffix('.wav')
 proc=subprocess.run([PIPER,"-m","piper_tts","-m",str(model),"-c",str(config),"--input-file",str(text),"--output-file",str(audio),"--length-scale","1.15","--volume","0.8"],capture_output=True,timeout=90,check=True)
 subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(audio),"-f","null","-"],check=True,timeout=30)
 with wave.open(str(audio),'rb') as w:
  rate=w.getframerate();n=w.getnframes();channels=w.getnchannels();sw=w.getsampwidth();raw=w.readframes(n)
 assert channels==1 and sw==2 and n>rate
 values=struct.unpack("<"+"h"*n,raw)
 rms=math.sqrt(sum(x*x for x in values)/n); peak=max(abs(x) for x in values)
 assert rms>0 and peak<=32768
 logs=proc.stderr.decode(errors='replace')
 out.append({"lang":lang,"voice":voice,"model_sha256":sha(model),"config_sha256":sha(config),"input_sha256":sha(text),"wav_sha256":sha(audio),"sample_rate":rate,"frames":n,"seconds":n/rate,"peak_pcm":peak,"rms_pcm":rms,"voice_dataset":lic,"dataset_source":source,"warning_missing_phoneme":'Missing phoneme' in logs,"decode":"PASS","quality":"not evaluated by human listener"})
 (ROOT/(lang+"-tts.log")).write_text(logs)
(ROOT/'tts-evidence.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(out,ensure_ascii=False,indent=2))
