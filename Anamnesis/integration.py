import json,pathlib,zlib,sys
import anamnesis as a
from global_adapter.global_sim import Simulation
R=pathlib.Path(__file__).resolve().parent
k=json.loads((R/'fixture.json').read_bytes())
p=a.archive(k)
s=Simulation()
assert s.apply('node-A','put','memory-head',p['sha256'])['ok']
assert s.transfer('node-A','node-B','memory-head')['ok']
assert not s.transfer('node-A','node-C','memory-head')['ok']
r=s.apply('node-B','read','memory-head')
assert r['ok'] and a.restore(p,r['payload'])==k
assert s.apply('node-B','revoke')['ok']
assert not s.transfer('node-A','node-B','memory-head')['ok']
assert not s.apply('node-B','resume')['ok']
cp=s.checkpoint();s2=Simulation.restore(cp,cp['digest'])
assert s2.snapshot()==s.snapshot()
assert not s2.apply('node-B','read','memory-head')['ok']
raw=a.canonical(k);derived=a.canonical(a.infer(k));packet=a.canonical(p)
report={'offline_fixture_checks':10,'actual_transfer':'NONE; local synthetic digest reference only','external_authentication':'NOT_IMPLEMENTED','raw_kb_bytes':len(raw),'proof_bytes':len(derived),'hex_checkpoint_bytes':len(packet),'zlib_checkpoint_bytes':len(zlib.compress(packet,9)),'reconstruction_steps':a.infer(k)['rounds'],'derived':a.infer(k)['derived'],'limitations':'rule basis can reconstruct conditional closure, not independent facts; digest is not authentication; compressed bytes are reversible but size benefits depend on data'}
assert zlib.decompress(zlib.compress(packet,9))==packet
print(json.dumps(report,indent=2))
