import subprocess,pathlib,hashlib,json
core=pathlib.Path(__file__).resolve().parents[2]/'1317-Hz.sh'
def g(*a):return subprocess.check_output(['sh',str(core),*a],timeout=5)
q=g('quine');e=g('self').strip();enc=int(e,16).to_bytes((int(e,16).bit_length()+7)//8,'big');d=g('decode',e.decode())
assert q==d==core.read_bytes() and enc==b'\x01'+q and g('omega')==b'True\n'
seed=g('seed'); assert len(seed)==44 and seed.endswith(b'\n')
def write(name,b):pathlib.Path(name).write_text(''.join(f'{v:02x}\n' for v in b))
write('quine.hex',q);write('self.hex',enc);write('seed.hex',seed[:-1])
pvals=[2,3,4,7,255,256,32767,32768,65535]
marks=[]
for n in pvals:
 for k in range(3):marks.append((n,k,int(g('mark',str(n),str(k)))))
pathlib.Path('mark-p.hex').write_text(''.join(f'{n:04x}\n' for n,k,v in marks))
pathlib.Path('mark-k.hex').write_text(''.join(f'{k:x}\n' for n,k,v in marks))
pathlib.Path('mark-result.hex').write_text(''.join(f'{v:08x}\n' for n,k,v in marks))
print(json.dumps({'mark_samples':len(marks),'quine_bytes':len(q),'encoded_bytes':len(enc),'seed_payload_bytes':len(seed)-1,'actual_G':True}))
