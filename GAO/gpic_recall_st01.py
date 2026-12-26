import json, subprocess, wave, struct
from pathlib import Path
G=Path('1317-Hz.sh')
T=((0,588,951,951,588,0,-588,-951,-951,-588),(0,1176,1902,1902,1176,0,-1176,-1902,-1902,-1176))
def encode(data,path):
    with wave.open(str(path),'wb') as w:
        w.setparams((1,2,13170,0,'NONE','not compressed'))
        w.writeframes(b''.join(struct.pack('<10h',*T[(b>>k)&1]) for b in data for k in range(7,-1,-1)))
def decode(path):
    with wave.open(str(path),'rb') as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,13170)
        raw=w.readframes(w.getnframes())
    assert len(raw)%160==0
    bits=[T.index(x) for x in struct.iter_unpack('<10h',raw)]
    return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
def run(n):
    return json.loads(subprocess.check_output(['sh',str(G),'run',json.dumps([0,0,[0],[[0,0,0,1,1]],n])]))
def acquire(memory,path):
    a,b,c=json.loads(decode(path))
    if not all(type(x)==int and x>=0 for x in (a,b,c)) or a+b!=c:
        raise ValueError('invalid fact')
    return {**memory,(a,b):c}
if __name__=='__main__':
    trace=[run(n) for n in range(9)]
    payload=json.dumps(trace,separators=(',',':')).encode()
    encode(payload,'G-trace.wav')
    assert json.loads(decode('G-trace.wav'))==trace
    assert all(s[1]==n for n,s in enumerate(trace))
    memory={}
    encode(b'[17,25,42]','G-fact.wav')
    assert (17,25) not in memory
    memory=acquire(memory,'G-fact.wav')
    assert memory[(17,25)]==42
    encode(b'[17,25,43]','G-invalid.wav')
    try: acquire(memory,'G-invalid.wav')
    except ValueError: pass
    else: raise AssertionError('false fact accepted')
    print('G execution trace recall and checked fact acquisition passed')
