#!/usr/bin/env python3
import io,json,hashlib,tempfile,unittest,sys,time,unicodedata
from pathlib import Path
import fitz
from PIL import Image, ImageFont, ImageDraw, ImageFilter
from lingua_ocr import *

LATIN='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
CJK='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FONTS=[LATIN,CJK]
def image_text(lines,blur=0):
    im=Image.new('RGB',(1152,432),'white');d=ImageDraw.Draw(im);f=ImageFont.truetype(LATIN,48)
    for i,s in enumerate(lines):d.text((20,30+i*74),s,font=f,fill='black')
    if blur:im=im.filter(ImageFilter.GaussianBlur(blur))
    b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def fixtures(path):
    doc=fitz.open();truth=[]
    p=doc.new_page(width=612,height=400); lines=['The route is a finite sequence.','Keep the original record.'];
    for i,s in enumerate(lines):p.insert_text((35,50+i*40),s,fontsize=20)
    truth.append('\n'.join(lines))
    p=doc.new_page(width=612,height=400);lines=['A stable method preserves evidence.','Observe and test the result.'];p.insert_image(fitz.Rect(20,20,596,236),stream=image_text(lines));truth.append('\n'.join(lines))
    p=doc.new_page(width=612,height=400);a='Native heading';p.insert_text((35,35),a,fontsize=20);lines=['A scanned paragraph is separate.','It needs an independent review.'];p.insert_image(fitz.Rect(20,70,596,286),stream=image_text(lines));truth.append(a+'\n'+'\n'.join(lines))
    p=doc.new_page(width=612,height=400);lines=['Truth is not a score.'];p.insert_image(fitz.Rect(20,20,596,236),stream=image_text(lines));p.insert_text((30,54),'Truth is not a stone.',fontsize=24,render_mode=3);truth.append('\n'.join(lines))
    p=doc.new_page(width=612,height=400);lines=['Philosophy and reason','讀者：宇宙之愛。','α + β = γ']; p.insert_font(fontname='myCJK',fontfile=CJK);p.insert_font(fontname='myLatin',fontfile=LATIN);
    p.insert_text((35,45),lines[0],fontsize=20,fontname='myLatin');p.insert_text((35,95),lines[1],fontsize=20,fontname='myCJK');p.insert_text((35,145),lines[2],fontsize=20,fontname='myLatin');truth.append('\n'.join(lines))
    p=doc.new_page(width=612,height=400);lines=['A tiny dot may disappear.'];p.insert_image(fitz.Rect(20,20,596,236),stream=image_text(lines,blur=3));truth.append('\n'.join(lines))
    doc.save(str(path));doc.close();return truth

class Tests(unittest.TestCase):
    def test_utf8(self):
        for x in ['', 'e\u0301','é','讀者','日本語','العربية','नमस्ते','Ἀριστοτέλης','😀𠀀𝛑','a\x00b']:
            self.assertTrue(utf8_roundtrip(x))
        self.assertNotEqual('e\u0301'.encode(),'é'.encode())
    def test_metric(self):
        self.assertEqual(metrics('ab','ac')['CER'],.5);self.assertEqual(metrics('one two','one')['WER'],.5)
    def test_overlap(self): self.assertEqual(region_overlap([0,0,10,10],[2,2,4,4]),1)
    def test_conflict(self):
        n=[dict(id='n',text='wrong',box=[0,0,10,10],source='native',confidence=None)]
        v=[dict(id='v',text='right',box=[0,0,10,10],source='ocr',confidence=95)]
        a=reconcile(n,v,None)[0];b=reconcile(n,v,v,True)[0]
        self.assertEqual(a['text'],'wrong');self.assertEqual(a['status'],'CONFLICT_REVIEW');self.assertEqual(b['text'],'right');self.assertTrue('REVIEW' in b['status']);self.assertEqual(a['secondary_status'],'NOT_RUN')
    def test_missing_regions(self):
        n=[dict(id='n',text='first',box=[0,0,10,10], source='native',confidence=None)]
        v=[dict(id='v',text='second',box=[0,20,10,30],source='ocr',confidence=98)]
        self.assertEqual([x['text'] for x in reconcile(n,v,None)],['first','second'])
    def test_language_model_failclosed(self):
        with self.assertRaises(ValueError): validate_lang('chi_tra',['eng'])
        self.assertEqual(validate_lang('auto',['eng'])[0],'eng')
    def test_noninjective_counterexample(self):
        # A fixed binary threshold loses grayscale distinctions: two distinct images, same result.
        f=lambda data:tuple(x>=128 for x in data)
        a=(1,129);b=(127,255);self.assertNotEqual(a,b);self.assertEqual(f(a),f(b))
    def test_segmentation(self):
        s='文字\u0301😀\n𝛑'; b=s.encode();parts=[b[:3],b[3:7],b[7:]];self.assertEqual(b''.join(parts).decode(),s)
    def test_input_collision(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);p=d/'x.pdf';fixtures(p)
            with self.assertRaises(FileExistsError):process(p,d,'eng')
    def test_image_input(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);p=d/'image.png';p.write_bytes(image_text(['Original image.']));r=process(p,d/'out','eng')
            self.assertEqual(r['source_original_type'],'image converted for OCR');self.assertTrue(r['source_unmodified']);self.assertTrue(r['pages'][0]['saved_pdf_render_exact_same_dpi']);self.assertIn('Original image.',r['pages'][0]['saved_pdf_text'])
    def test_cjk_cid_long_spaces(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);doc=fitz.open();p=doc.new_page(width=520,height=170);layer=PdfLayer()
            lines=[{'text':'我 們 保留 原 文 , 也 記錄 不 確定 的 文 字 。','box':[25.2,63.2,397.2,94.4]}, {'text':'讀書 的 目的 之 一 , 是 提出 更 好 的 問題 。','box':[24.8,109.6,397.2,140.0]}]
            for line in lines:self.assertTrue(layer.insert(p,line))
            file=d/'cid.pdf';doc.save(file);doc.close();saved=fitz.open(file)
            self.assertEqual(saved[0].get_text('text').rstrip('\n'),'\n'.join(l['text'] for l in lines));saved.close()
    def test_bounded(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);p=d/'x.pdf';fixtures(p)
            with self.assertRaises(ValueError):process(p,d/'out','eng',dpi=900)

def benchmark(out):
    out=Path(out);out.mkdir(exist_ok=False);pdf=out/'synthetic.pdf';truth=fixtures(pdf);before=sha256(pdf.read_bytes());r=process(pdf,out/'candidate',lang='eng',reverify=True,prefer_visual=False);v=process(pdf,out/'visual-candidate',lang='eng',reverify=True,prefer_visual=True,start=4,end=4)
    results=[]
    candidate=fitz.open(str(out/'candidate/searchable-candidate.pdf'))
    for t,p,cp in zip(truth,r['pages'],candidate):
        native=p['native_raw'];ocr='\n'.join(x['text'] for x in p['visual_lines']);merged='\n'.join(x['text'] for x in p['selected_lines']);n2='\n'.join(x['text'] for x in p['secondary_lines']);pdf_text=cp.get_text()
        results.append({'page':p['page'],'truth':t,'native':native,'primary_visual':ocr,'secondary_visual':n2,'selected':merged,'pdf_text':pdf_text,'native_scores':metrics(t,native),'primary_visual_scores':metrics(t,ocr),'secondary_visual_scores':metrics(t,n2),'selected_scores':metrics(t,merged),'searchable_pdf_scores':metrics(t,pdf_text),'conflicts':p['conflicts'],'ocr_only':p['ocr_only'],'native_only':p['native_only'],'render_exact_same_dpi':p['saved_pdf_render_exact_same_dpi'],'all_selected_lines_indexed':all(l['pdf_indexed'] for l in p['selected_lines'])})
    candidate.close();v4=v['pages'][0];vis='\n'.join(x['text'] for x in v4['selected_lines']);
    result={'scope':'original synthetic six-page English/mixed native CJK/math, one distorted scan; no private documents','source_sha256':before,'source_unmodified':before==sha256(pdf.read_bytes()), 'engine':r['engine'],'recognized_language_models':r['ocr_models_installed'],'pages':results,'visual_mode_page4_candidate':vis,'visual_mode_page4_score':metrics(truth[3],vis),'default_seconds':r['elapsed_seconds'],'visual_mode_seconds':v['elapsed_seconds'],'same_engine_crosschecking':True,'independent_engines_executed':1}
    (out/'OCR-TTS-BENCHMARKS-ocr.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:result[k] for k in ['source_unmodified','engine','recognized_language_models','visual_mode_page4_candidate','visual_mode_page4_score','default_seconds']},ensure_ascii=False));
    for x in results:print(x['page'],x['selected_scores']['CER'],x['selected_scores']['WER'],x['conflicts'],x['render_exact_same_dpi'],repr(x['selected']))
    assert result['source_unmodified'];assert all(x['render_exact_same_dpi'] for x in results);assert results[3]['conflicts']>=1;assert results[2]['ocr_only']>=1;assert result['visual_mode_page4_score']['CER']<results[3]['selected_scores']['CER']
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='benchmark':benchmark(sys.argv[2])
    else:unittest.main()
