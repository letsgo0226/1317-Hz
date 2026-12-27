#!/usr/bin/env python3
"""Bounded offline candidate OCR: original bytes are never modified.
Native and visual interpretations are separately retained. Never a claim of truth.
"""
from __future__ import annotations
import argparse,csv,hashlib,io,json,os,re,subprocess,tempfile,time,unicodedata
from pathlib import Path
from collections import defaultdict
import fitz

DPI=180; MAX_PAGES=120; MAX_INPUT=100*1024*1024; MAX_PIXELS=14_000_000; MAX_TOTAL_PIXELS=150_000_000; MAX_SECONDS=300
FONT_DIR=Path('/usr/share/fonts/truetype/noto')
FONT_FILES=[FONT_DIR/'NotoSans-Regular.ttf', Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'), FONT_DIR/'NotoSansMath-Regular.ttf', FONT_DIR/'NotoNaskhArabic-Regular.ttf', FONT_DIR/'NotoSansHebrew-Regular.ttf', FONT_DIR/'NotoSansDevanagari-Regular.ttf', FONT_DIR/'NotoSansBengali-Regular.ttf', FONT_DIR/'NotoSansThai-Regular.ttf']

def sha256(data): return hashlib.sha256(data).hexdigest()
def score_normalize(s): return ' '.join(s.split())
def edit_distance(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1): row.append(min(row[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=row
    return prev[-1]
def metrics(truth, candidate):
    a,b=score_normalize(truth),score_normalize(candidate)
    cw=edit_distance(a,b); ww=edit_distance(a.split(),b.split())
    return {'character_edits':cw,'reference_characters':len(a),'CER':cw/max(1,len(a)), 'word_edits':ww,'reference_words':len(a.split()),'WER':ww/max(1,len(a.split())),'exact_raw':truth==candidate,'exact_whitespace_normalized':a==b}
def utf8_roundtrip(s): return s.encode('utf-8').decode('utf-8')==s

def languages():
    p=subprocess.run(['tesseract','--list-langs'],capture_output=True,text=True,timeout=20,check=True)
    return sorted(x.strip() for x in p.stdout.splitlines()[1:] if x.strip() and x.strip()!='osd')

def validate_lang(lang,available):
    if lang=='auto':
        if not available: raise ValueError('no OCR recognizer installed')
        # Not language identification; choose available models, explicitly reported.
        return '+'.join(available[:8]), 'available-model fallback, not language detection'
    if not re.fullmatch(r'[a-zA-Z0-9_+/\-]{1,80}',lang): raise ValueError('invalid OCR language')
    requested=lang.split('+')
    if any(x not in available for x in requested): raise ValueError(f'Unavailable OCR model: {lang}; installed: {available}')
    return lang,'explicit model selection'

def bbox_union(boxes):
    return [min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)]
def region_overlap(a,b):
    x=max(0,min(a[2],b[2])-max(a[0],b[0])); y=max(0,min(a[3],b[3])-max(a[1],b[1]));
    area=lambda r:max(0,r[2]-r[0])*max(0,r[3]-r[1]);
    return x*y/max(1,min(area(a),area(b)))

def native_lines(page):
    lines=[]
    # Raw text also retained separately because words/line spans cannot preserve every original glyph mapping.
    for bi,block in enumerate(page.get_text('dict',flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']):
        if block.get('type')!=0: continue
        for li,line in enumerate(block.get('lines',[])):
            text=''.join(s['text'] for s in line.get('spans',[]))
            if text.strip():
                lines.append({'id':f'n{bi}.{li}','text':text,'box':list(line['bbox']),'source':'native','direction':list(line['dir']),'confidence':None})
    return lines

def tesseract_lines(png,lang,sx,sy,x0,y0,psm):
    env=dict(os.environ,OMP_THREAD_LIMIT='2')
    p=subprocess.run(['tesseract','stdin','stdout','-l',lang,'--psm',str(psm),'-c','tessedit_create_tsv=1'],input=png,capture_output=True,timeout=45,env=env)
    if p.returncode: raise RuntimeError('Tesseract failure: '+p.stderr.decode('utf-8','replace')[:2000])
    groups=defaultdict(list)
    reader=csv.DictReader(io.StringIO(p.stdout.decode('utf-8','strict')),delimiter='\t')
    if not reader.fieldnames or 'level' not in reader.fieldnames or 'text' not in reader.fieldnames:raise RuntimeError('invalid Tesseract TSV output')
    for r in reader:
        if r['level']!='5' or not r['text'].strip():continue
        x,y,w,h=map(int,(r['left'],r['top'],r['width'],r['height']))
        box=[x/sx+x0,y/sy+y0,(x+w)/sx+x0,(y+h)/sy+y0]
        groups[(r['block_num'],r['par_num'],r['line_num'])].append({'text':r['text'],'box':box,'confidence':float(r['conf'])})
    result=[]
    for key,words in groups.items():
        result.append({'id':f'o{psm}.{".".join(key)}','text':' '.join(w['text'] for w in words),'box':bbox_union([w['box'] for w in words]),'source':f'tesseract-psm-{psm}','confidence':sum(w['confidence'] for w in words)/len(words),'words':words})
    return result,p.stderr.decode('utf-8','replace')[:2000]

def reconcile(native,visual,second,prefer_visual=False):
    """Conservative candidate merge; coordinate heuristics not semantic verification."""
    selected=[]; matched=set()
    for n in native:
        hits=[v for v in visual if region_overlap(n['box'],v['box'])>=0.40]
        matched.update(v['id'] for v in hits)
        hits_sorted=sorted(hits,key=lambda v:(v['box'][1],v['box'][0]))
        s=' '.join(v['text'] for v in hits_sorted)
        if not hits: status='NATIVE_ONLY_UNVERIFIED'; preferred=n
        elif score_normalize(n['text'])==score_normalize(s): status='NATIVE_OCR_AGREE_NOT_PROOF'; preferred=n
        else:
            status='CONFLICT_REVIEW'; preferred=n
            if prefer_visual and len(hits)==1 and hits[0]['confidence'] >= 70:
                cross=[z for z in (second or []) if region_overlap(hits[0]['box'],z['box'])>=0.4]
                if score_normalize(' '.join(z['text'] for z in cross))==score_normalize(s): preferred=hits[0]; status='CONFLICT_VISUAL_CANDIDATE_REVIEW'
        selected.append({**preferred,'status':status,'native_id':n['id'],'visual_ids':[v['id'] for v in hits], 'alternatives':[{'source':'native','text':n['text']},{'source':'visual','text':s}] if hits else [{'source':'native','text':n['text']}]})
    for v in visual:
        if v['id'] not in matched:
            selected.append({**v,'status':'OCR_ONLY_REVIEW','native_id':None,'visual_ids':[v['id']],'alternatives':[{'source':'visual','text':v['text']}]})
    for s in selected:
        sec=[z for z in (second or []) if region_overlap(s['box'],z['box'])>=0.4]
        s['secondary_candidates']=[{'text':z['text'],'box':z['box'],'confidence':z['confidence'],'id':z['id']} for z in sec]
        s['secondary_status']='NOT_RUN' if second is None else ('AGREE' if score_normalize(' '.join(z['text'] for z in sec))==score_normalize(s['text']) else 'DISAGREE_OR_NO_MATCH')
    return sorted(selected,key=lambda l:(round(l['box'][1]/10),l['box'][0],l['box'][1]))

class PdfLayer:
    def __init__(self):
        self.candidates=[]
        self.cjk=fitz.Font("china-t")
        for i,p in enumerate(FONT_FILES):
            if p.exists():
                try:self.candidates.append((f'lf{i}',str(p),fitz.Font(fontfile=str(p))))
                except RuntimeError:pass
    def insert(self,page,line):
        text=line['text']; box=line['box']; x0,y0,x1,y1=box
        # Predefined CJK CID encoding avoids ambiguous reverse glyph-to-Unicode mapping for common BMP CJK.
        if any(0x3400<=ord(c)<=0x9fff for c in text) and all(c.isspace() or (ord(c)<65536 and self.cjk.has_glyph(ord(c),fallback=False)) for c in text):
            try:
                # Predefined CID spaces may consume a full em even when Font.text_length reports less.
                # Bound every BMP code point by one em; leave a margin within the page and original box.
                width=min(x1,page.rect.x1)-x0
                if width<=0:return False
                size=min(max(.05,y1-y0)*.8,.9*width/max(1,len(text),self.cjk.text_length(text,fontsize=1)))
                if size<.05:return False
                page.insert_text((x0,y1-size*.15),text,fontname='china-t',fontsize=size,render_mode=3,overlay=True)
                return True
            except Exception:pass
        # No fallback substitutions: unsupported scripts must be reported and retained in JSON/TXT.
        for name,path,font in self.candidates:
            if all(c.isspace() or font.has_glyph(ord(c),fallback=False) for c in text):
                try:
                    page.insert_font(fontname=name,fontfile=path)
                    width=max(1,font.text_length(text,fontsize=1)); size=min(max(1,y1-y0)*0.8,max(1,x1-x0)/width)
                    page.insert_text((x0,y1-size*.15),text,fontname=name,fontsize=max(.5,size),render_mode=3,overlay=True)
                    return True
                except Exception: continue
        return False

def process(source:Path,output:Path,lang='auto',reverify=False,prefer_visual=False,dpi=DPI,start=1,end=None):
    start_time=time.monotonic(); source=source.resolve(); output=output.resolve()
    if source.stat().st_size>MAX_INPUT:raise ValueError('input exceeds 100 MiB cap')
    if prefer_visual and not reverify:raise ValueError('--prefer-visual requires --reverify')
    if not 120<=dpi<=300:raise ValueError('DPI must be 120..300')
    before=sha256(source.read_bytes()); available=languages(); chosen,policy=validate_lang(lang,available)
    # New directory only prevents collision with original or past results.
    output.mkdir(parents=True,exist_ok=False)
    doc=fitz.open(str(source)); original_is_pdf=doc.is_pdf
    if not original_is_pdf:
        original=doc; doc=fitz.open('pdf',original.convert_to_pdf()); original.close()
    if doc.needs_pass:raise ValueError('encrypted PDF not supported; no password collection')
    if end is None:end=len(doc)
    if not 1<=start<=end<=len(doc) or end-start+1>MAX_PAGES:raise ValueError('invalid or excessive page range')
    outdoc=fitz.open(); layer=PdfLayer(); reports=[]; perpage=[]; total_pixels=0
    for i in range(start-1,end):
        if time.monotonic()-start_time>MAX_SECONDS:raise ValueError('processing time budget exceeded')
        page=doc[i]; rect=page.rect; scale=dpi/72
        if rect.width*rect.height*scale**2>MAX_PIXELS:raise ValueError('page pixel cap exceeded')
        # Rotation may invalidate native coordinates; keep raw native but never merge mismapped boxes.
        n=native_lines(page); raw=page.get_text('text',sort=False); rotation=page.rotation
        pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False,colorspace=fitz.csRGB)
        total_pixels+=pix.width*pix.height
        if total_pixels>MAX_TOTAL_PIXELS:raise ValueError('total raster pixel cap exceeded')
        png=pix.tobytes('png'); sx=pix.width/rect.width; sy=pix.height/rect.height
        v,err=tesseract_lines(png,chosen,sx,sy,0,0,3)
        second=None; err2=''
        if reverify: second,err2=tesseract_lines(png,chosen,sx,sy,0,0,6)
        selected=reconcile(n if rotation==0 else [],v,second,prefer_visual)
        new=outdoc.new_page(width=rect.width,height=rect.height); new.insert_image(new.rect,stream=png)
        for l in selected:l['pdf_indexed']=layer.insert(new,l)
        # Compare source render and output render at same DPI; identical pixels are required.
        output_pix=new.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False,colorspace=fitz.csRGB)
        same=pix.width==output_pix.width and pix.height==output_pix.height and pix.samples==output_pix.samples
        candidate='\n'.join(x['text'] for x in selected); perpage.append(candidate)
        reports.append({'page':i+1,'native_raw':raw,'native_lines':n,'visual_lines':v,'secondary_lines':second,'selected_lines':selected,'reading_order':'approximate rows; verify columns, vertical and RTL','rotation':rotation,'rotation_warning':bool(rotation),'render_exact_same_dpi':same,'source_raster_sha256':sha256(pix.samples),'output_raster_sha256':sha256(output_pix.samples),'native_count':len(n),'ocr_count':len(v),'conflicts':sum('CONFLICT' in x['status'] for x in selected),'ocr_only':sum(x['status']=='OCR_ONLY_REVIEW' for x in selected),'native_only':sum(x['status']=='NATIVE_ONLY_UNVERIFIED' for x in selected),'stderr_primary':err,'stderr_secondary':err2})
    outdoc.save(str(output/'searchable-candidate.pdf'),garbage=4,deflate=True); outdoc.close(); doc.close()
    # Read back the saved PDF. Render integrity is an independent property from OCR accuracy.
    saved=fitz.open(str(output/'searchable-candidate.pdf'))
    for p,r in zip(saved,reports):
        rendered=p.get_pixmap(matrix=fitz.Matrix(dpi/72,dpi/72),alpha=False,colorspace=fitz.csRGB)
        r['saved_pdf_raster_sha256']=sha256(rendered.samples)
        r['saved_pdf_render_exact_same_dpi']=r['source_raster_sha256']==r['saved_pdf_raster_sha256']
        r['saved_pdf_text']=p.get_text('text')
        selected_text='\n'.join(x['text'] for x in r['selected_lines'])
        r['saved_pdf_text_matches_candidate_whitespace_normalized']=score_normalize(r['saved_pdf_text'])==score_normalize(selected_text)
        r['saved_pdf_text_exact_except_terminal_newline']=r['saved_pdf_text'].rstrip('\n')==selected_text
    saved.close()
    text='\n\f\n'.join(perpage); (output/'text.txt').write_text(text, encoding='utf-8')
    (output/'text.md').write_text('\n\n'.join(f'## 頁 {i+start}\n\n{v}' for i,v in enumerate(perpage)),encoding='utf-8')
    after=sha256(source.read_bytes()); assert before==after
    report={'source_sha256':before,'source_unmodified':True,'source_original_type':'PDF' if original_is_pdf else 'image converted for OCR','language_requested':lang,'language_selected':chosen,'language_policy':policy,'ocr_models_installed':available,'engine':subprocess.run(['tesseract','--version'],capture_output=True,text=True,check=True).stdout.splitlines()[0],'dpi':dpi,'page_range':[start,end],'candidate_policy':'visual on high-confidence conflict with same-engine secondary agreement; review required' if prefer_visual else 'native on conflict; review required','review_required':True,'secondary_same_engine_not_independent':bool(reverify),'pages':reports, 'candidate_text_sha256':sha256(text.encode()),'utf8_roundtrip':utf8_roundtrip(text),'elapsed_seconds':round(time.monotonic()-start_time,4),'limitations':['No automatic semantic correction, normalization or translation.','Confidence is an engine score, not calibrated probability.','Raster candidate is visually checked at selected DPI; source PDF vectors, annotations, structure, signatures and metadata are not preserved in derivative. Keep original.','PDF invisible text may omit unsupported fonts and may not preserve RTL/vertical shaping; JSON and TXT retain extracted strings.','OCR has only installed models; auto means bounded installed-model fallback. Reading order is heuristic.','No general OCR exactness, language detection or independent-engine guarantee.']}
    (output/'analysis.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--lang',default='auto');p.add_argument('--ocr',action='store_true');p.add_argument('--reverify',action='store_true');p.add_argument('--prefer-visual',action='store_true');p.add_argument('--dpi',type=int,default=DPI);p.add_argument('--start',type=int,default=1);p.add_argument('--end',type=int)
    a=p.parse_args(); r=process(a.source,a.out,a.lang,a.reverify,a.prefer_visual,a.dpi,a.start,a.end);print(json.dumps({k:r[k] for k in ['source_sha256','language_selected','page_range','elapsed_seconds','review_required']},ensure_ascii=False))
if __name__=='__main__':main()
