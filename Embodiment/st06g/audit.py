import re, hashlib, pathlib, subprocess, json
base=pathlib.Path(__file__).resolve().parents[2]
core=base/'1317-Hz.sh'
b=core.read_bytes()
assert len(b)==1317 and hashlib.sha256(b).hexdigest()=='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
def g(*args): return subprocess.check_output(['sh',str(core),*args],timeout=3)
assert g('quine')==b and g('decode',g('self').decode().strip())==b and g('omega')==b'True\n'
rtl=(base/'Embodiment/g_identity.sv').read_text()
rom=bytes.fromhex(re.search(r"10536'h([a-f0-9]+);",rtl)[1])
assert rom==b
seed=bytes.fromhex(re.search(r"344'h([a-f0-9]+);",rtl)[1])
assert g('seed')==seed+b'\n'
# These verify the software and ROM extraction, not execution of RTL.
marks=0
for p in [2,3,4,7,255,256,32767,32768,65535]:
 for k in range(3):
  assert int(g('mark',str(p),str(k)))==(p,p*p,1)[k];marks+=1
# Counterexamples to unrestricted equivalence of historical finite hardware.
assert int(g('mark','65536','1'))==4294967296 # wider than current RTL result
negative=json.loads(g('run',json.dumps([0,0,[1],[[0,1,1,0,-1]],1])))
assert negative[1]==-1 # current fixed hardware has head-boundary fault instead
assert g('decode','0x016162')==b'ab' # multi-byte decode outside 9-bit historical interface
dup=subprocess.run(['sh',str(core),'run',json.dumps([0,0,[0],[[0,0,1,1,0],[0,0,2,2,0]],1])],capture_output=True,timeout=3)
assert dup.returncode!=0 # historical run stores both and resolves by priority, not same rejection
p=pathlib.Path(__file__).with_name('ulx3s_v20_45f.lpf').read_text()
ports=dict(re.findall(r'LOCATE COMP "([^"]+)" SITE "([^"]+)";',p))
bufs=re.findall(r'IOBUF PORT "([^"]+)"',p)
expected={'clk_25mhz':'G2','btn_reset':'R1','btn_shift':'T1','btn_commit':'R18','btn_capture':'V1','sw_data':'E8','led_serial':'B2','led_ready':'C2','led_reject':'C1','led_reset':'D2'}
assert ports==expected and len(set(ports.values()))==10 and sorted(bufs)==sorted(ports)
assert 'FREQUENCY PORT "clk_25mhz" 25 MHZ;' in p
print(json.dumps({'core_bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'quine_self_omega':True,'rom_bytes':len(rom),'seed_bytes':len(seed),'mark_examples':marks,'pin_map_entries':len(ports),'unrestricted_equivalence_counterexamples':4,'rtl_simulation':'separate testbench','physical_acceptance':False},indent=2))
