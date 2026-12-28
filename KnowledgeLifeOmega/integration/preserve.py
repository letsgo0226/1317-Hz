"""Reconstruct public-domain UTF-8 source via actual immutable G decoder."""
import json,pathlib,hashlib
from model import encode_text,decode_via_g,core_bytes
ROOT=pathlib.Path(__file__).resolve().parent
SOURCE=ROOT.parent/'access/open-corpus/Meno-PG1643.txt'
DEST=ROOT/'meno-recovery.json'
def run():
    core_bytes(); original=SOURCE.read_bytes(); text=original.decode('utf-8')
    chunks=[]; buf=[]; size=0
    for c in text:
        n=len(c.encode('utf-8'))
        if size+n>2048:
            chunks.append(''.join(buf));buf=[];size=0
        buf.append(c);size+=n
    if buf:chunks.append(''.join(buf))
    assert len(chunks)<=256
    encoded=[encode_text(c) for c in chunks]
    reconstruct=''.join(decode_via_g(c) for c in encoded).encode('utf-8')
    assert reconstruct==original
    digest=hashlib.sha256(original).hexdigest()
    obj={"source_url":"https://www.gutenberg.org/ebooks/1643","source_sha256":digest,"recovered_sha256":hashlib.sha256(reconstruct).hexdigest(),"bytes":len(original),"chunks":len(chunks),"actual_G_decode_calls":len(chunks),"chunk_records":[{"index":i,"bytes":len(c.encode()),"sha256":hashlib.sha256(c.encode()).hexdigest(),"encoding":encoded[i]} for i,c in enumerate(chunks)],"limitations":"UTF-8 sentinel encoding, byte recovery, not translation or comprehension, not identity of persons; no public redistribution."}
    DEST.write_text(json.dumps(obj,ensure_ascii=False,indent=2))
    print({k:v for k,v in obj.items() if k!="chunk_records"})
if __name__=='__main__':run()
