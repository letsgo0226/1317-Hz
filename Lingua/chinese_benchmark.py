#!/usr/bin/env python3
import os,json,time,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from lingua_ocr import process,metrics,edit_distance,sha256
HERE=Path(__file__).resolve().parent
os.environ['TESSDATA_PREFIX']=str(HERE/'models')
D=HERE/'benchmarks-zh';D.mkdir(exist_ok=False)
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',64)
im=Image.new('RGB',(960,360),'white');draw=ImageDraw.Draw(im)
lines=['讀書重在理解。','保留原文，審慎辨識。','知識需要證據。']
for i,s in enumerate(lines):draw.text((40,20+i*110),s,font=font,fill='black')
p=D/'synthetic-zh.png';im.save(p);r=process(p,D/'candidate','chi_tra',True,False,dpi=180);truth='\n'.join(lines); actual=(D/'candidate/text.txt').read_text(); raw=metrics(truth,actual)
compact=lambda s:''.join(s.split());ref=compact(truth);out=compact(actual)
q={'model':'tesseract-ocr/tessdata_fast 4.1.0 chi_tra','local_tessdata_env_only':True,'sha256':sha256((HERE/'models/chi_tra.traineddata').read_bytes()),'language_models':r['ocr_models_installed'],'engine':r['engine'],'truth':truth,'actual':actual,'whitespace_normalized_score':raw,'ignore_all_whitespace_character_edits':edit_distance(ref,out),'ignore_all_whitespace_reference_characters':len(ref),'ignore_all_whitespace_CER':edit_distance(ref,out)/len(ref),'raster_exact':r['pages'][0]['saved_pdf_render_exact_same_dpi'],'pdf_text':r['pages'][0]['saved_pdf_text'],'source_unmodified':r['source_unmodified'],'duration_seconds':r['elapsed_seconds']}
(D/'chinese-benchmark.json').write_text(json.dumps(q,ensure_ascii=False,indent=2));print(json.dumps(q,ensure_ascii=False,indent=2))
