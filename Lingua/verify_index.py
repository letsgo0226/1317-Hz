#!/usr/bin/env python3
"""Independent read-back verifier for the lossless PCM speech index."""
import hashlib,json,pathlib,sys,wave
def digest(b):return hashlib.sha256(b).hexdigest()
def require(c,m):
    if not c:raise ValueError(m)
def verify(directory):
    directory=pathlib.Path(directory)
    raw=(directory/'source.txt').read_bytes()
    m=json.loads((directory/'speech-index.json').read_text())
    require(digest(raw)==m['input_sha256'],'source hash mismatch')
    require(len(raw)==m['input_utf8_bytes'],'source size mismatch')
    raw.decode('utf-8','strict')
    cursor=0; sample=0; nspoken=0
    with wave.open(str(directory/'speech.wav'),'rb') as w:
        require(w.getnchannels()==1 and w.getsampwidth()==2,'PCM format')
        require(w.getframerate()==m['pcm_sample_rate'],'PCM rate')
        for row in m['segments']:
            require(row['source_utf8_start']==cursor and row['source_utf8_end']>=cursor,'source index gap or overlap')
            b=raw[cursor:row['source_utf8_end']]
            require(b==row['source_text'].encode('utf-8') and digest(b)==row['source_segment_sha256'],'segment text mismatch')
            cursor+=len(b)
            require(row['start_sample']==sample and row['end_sample']>=sample,'PCM index gap or overlap')
            n=row['end_sample']-sample; b=w.readframes(n)
            require(len(b)==2*n and digest(b)==row['segment_pcm_sha256'],'segment PCM mismatch')
            require(bool(n)==bool(row['spoken_input']),'silent/spoken segment mismatch')
            sample+=n; nspoken+=bool(n)
        require(cursor==len(raw) and sample==w.getnframes()==m['pcm_total_samples'],'coverage not complete')
    for name,v in m['outputs'].items():
        require(name in ('speech.wav','speech.mp3','speech.m4b'),'unrecognized output name')
        p=directory/name
        require(p.is_file() and p.stat().st_size==v['size'] and digest(p.read_bytes())==v['sha256'],'media hash mismatch')
    return {'source_bytes':cursor,'pcm_samples':sample,'segments':len(m['segments']),'spoken_segments':nspoken,'media_files_verified':len(m['outputs']),'complete_coverage':True}
if __name__=='__main__':print(json.dumps(verify(sys.argv[1]),indent=2))
