"""User-independent, original short multilingual fixture for reversible UTF-8 and local OCR.
No publication text downloaded; OCR enabled only where local language model is present."""
import json,hashlib,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).parent
sample={'zh-Hant':'知識可以共享，勞動仍需合理補償。','en':'Open knowledge still requires resources.','fr':'Le savoir ouvert exige des ressources.'}
raw=json.dumps(sample,ensure_ascii=False,sort_keys=True).encode()
assert json.loads(raw)==sample
img=Image.new('RGB',(1100,110),'white')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',42)
ImageDraw.Draw(img).text((20,25),sample['en'],fill='black',font=font)
path=ROOT/'ocr-fixture.png';img.save(path)
r=subprocess.run(['tesseract',str(path),'stdout','-l','eng','--psm','7'],capture_output=True,text=True,check=True)
result=r.stdout.strip()
assert result==sample['en'],repr(result)
x={'source':'original synthetic sample, no publication excerpts','utf8_roundtrip_languages':sorted(sample),'encoding_sha256':hashlib.sha256(raw).hexdigest(),
   'english_ocr':{'text':sample['en'],'decoded':result,'exact':True,'image_sha256':hashlib.sha256(path.read_bytes()).hexdigest()},
   'other_ocr_languages':'NOT_EXECUTED: local model list eng,osd only','tts':'NOT_EXECUTED: no authorized local natural-speech engine or model found'}
print(json.dumps(x,ensure_ascii=False,indent=2))
