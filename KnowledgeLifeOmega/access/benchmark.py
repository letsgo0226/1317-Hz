"""Local multilingual OCR and reversible source alignment, no third-party text."""
from pathlib import Path
import io,csv,json,hashlib,subprocess,unicodedata,zipfile,html
from PIL import Image,ImageFont,ImageDraw
ROOT=Path(__file__).resolve().parent
MODELS=ROOT/'models';OUT=ROOT/'fixtures';OUT.mkdir(exist_ok=True)
CJK="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
LATIN="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
ROWS=[
 ("eng","Knowledge belongs to everyone. Public support does not erase production costs.","知識應屬於每一個人。公共資助不會消除生產成本。"),
 ("chi_tra","知識應屬於每一個人。公共資助不會消除生產成本。","知識應屬於每一個人。公共資助不會消除生產成本。"),
 ("fra","La connaissance est un bien commun. La lecture exige du temps.","知識是公共財。閱讀需要時間。"),
]
def norm(s,lang):
 s=unicodedata.normalize("NFC",s).strip()
 return "".join(s.split()) if lang=="chi_tra" else " ".join(s.split())
def edit(a,b):
 p=list(range(len(b)+1))
 for x in a:
  q=[p[0]+1]
  for j,y in enumerate(b,1): q.append(min(q[-1]+1,p[j]+1,p[j-1]+(x!=y)))
  p=q
 return p[-1]
def sha(b):return hashlib.sha256(b).hexdigest()
def run():
 results=[]
 for lang,truth,translation in ROWS:
  font=ImageFont.truetype(CJK if lang=="chi_tra" else LATIN,52,index=3 if lang=="chi_tra" else 0)
  im=Image.new("RGB",(2500,220),"white");d=ImageDraw.Draw(im)
  d.text((75,65),truth,fill="black",font=font)
  assert d.textbbox((75,65),truth,font=font)[2]<im.width
  p=OUT/(lang+".png");im.save(p,dpi=(300,300))
  raw=subprocess.run(["tesseract",str(p),"stdout","--tessdata-dir",str(MODELS),"-l",lang,"--psm","7"],check=True,capture_output=True,timeout=45).stdout.decode()
  out=norm(raw,lang);ref=norm(truth,lang)
  q=edit(ref,out)
  tsv=subprocess.run(["tesseract",str(p),"stdout","--tessdata-dir",str(MODELS),"-l",lang,"--psm","7","tsv"],check=True,capture_output=True,timeout=45).stdout.decode()
  (OUT/(lang+".tsv")).write_text(tsv)
  conf=[float(row["conf"]) for row in csv.DictReader(io.StringIO(tsv),delimiter="\t") if row["text"] and float(row["conf"])>=0]
  (OUT/(lang+".txt")).write_text(raw,encoding="utf-8")
  # Only fixed paired, author-created sample translations, not an AI translator.
  known=raw.strip()==truth or out==ref
  results.append({"lang":lang,"text":truth,"ocr":raw.strip(),"normalized_cer":q/max(len(ref),1),"characters":len(ref),"edit_count":q,"mean_word_confidence":sum(conf)/len(conf) if conf else None,
   "translation_status":"CURATED_ALIGNMENT" if known else "REVIEW_REQUIRED","zh_hant_translation":translation if known else None,
   "image_sha256":sha(p.read_bytes()),"text_sha256":sha(raw.encode()),"model_sha256":sha((MODELS/(lang+".traineddata")).read_bytes())})
  im.save(OUT/(lang+".pdf"),"PDF",resolution=300)
 # Minimal standards-readable EPUB with original synthetic content.
 data=("<?xml version='1.0' encoding='UTF-8'?><html xmlns='http://www.w3.org/1999/xhtml'><head><title>Knowledge pilot</title></head><body>"+''.join("<p>"+html.escape(x[1])+"</p>" for x in ROWS)+"</body></html>").encode()
 ep=OUT/"synthetic.epub"
 with zipfile.ZipFile(ep,"w") as z:
  z.writestr("mimetype","application/epub+zip",compress_type=zipfile.ZIP_STORED)
  z.writestr("META-INF/container.xml","<container version='1.0' xmlns='urn:oasis:names:tc:opendocument:xmlns:container'><rootfiles><rootfile full-path='content.opf' media-type='application/oebps-package+xml'/></rootfiles></container>")
  z.writestr("content.opf","<package xmlns='http://www.idpf.org/2007/opf' unique-identifier='id' version='3.0'><metadata xmlns:dc='http://purl.org/dc/elements/1.1/'><dc:identifier id='id'>urn:uuid:13170000-0000-4000-8000-000000000001</dc:identifier><dc:title>Knowledge pilot</dc:title><dc:language>en</dc:language><meta property='dcterms:modified'>2026-12-28T15:00:00Z</meta></metadata><manifest><item id='nav' href='nav.xhtml' media-type='application/xhtml+xml' properties='nav'/><item id='text' href='text.xhtml' media-type='application/xhtml+xml'/></manifest><spine><itemref idref='text'/></spine></package>")
  z.writestr("nav.xhtml","<html xmlns='http://www.w3.org/1999/xhtml' xmlns:epub='http://www.idpf.org/2007/ops'><head><title>Contents</title></head><body><nav epub:type='toc'><ol><li><a href='text.xhtml'>Pilot</a></li></ol></nav></body></html>")
  z.writestr("text.xhtml",data)
 with zipfile.ZipFile(ep) as z: assert z.read("text.xhtml")==data and z.testzip() is None
 path=OUT/'original-utf8.txt';path.write_text("\n".join(x[1] for x in ROWS))
 assert path.read_text()=="\n".join(x[1] for x in ROWS)
 evidence={"method":"synthetic single line, 300 DPI rendered, Tesseract psm 7; CER after documented NFC/space normalization","results":results,"epub_sha256":sha(ep.read_bytes()),"txt_sha256":sha(path.read_bytes()),"limitations":["model confidence not measured error probability","not a full translation engine","three synthetic lines not general OCR assurance","PDF fixtures are raster only"]}
 (ROOT/'ocr-evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
 print(json.dumps(evidence,ensure_ascii=False,indent=2))
if __name__=="__main__":run()
