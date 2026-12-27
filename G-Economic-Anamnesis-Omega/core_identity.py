#!/usr/bin/env python3
"""Bounded executable identity/codec evidence. Core equality is not income."""
from pathlib import Path
import hashlib, subprocess, itertools, json, random, os, time
ROOT=Path(__file__).resolve().parent
PIN='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
def sha(b):return hashlib.sha256(b).hexdigest()
def g(src,*a):
    if len(src)!=1317 or sha(src)!=PIN: raise ValueError('core not pinned; refuse execution')
    return subprocess.check_output(['bash','--noprofile','--norc','-c',src,'G',*a],env={'PATH':os.defpath},timeout=10)
def encode(b):return int.from_bytes(b'\x01'+b,'big')
def decode(n):
    if type(n)!=int or n<=0:raise ValueError('invalid code')
    b=n.to_bytes((n.bit_length()+7)//8,'big')
    if not b.startswith(b'\x01'):raise ValueError('invalid prefix')
    return b[1:]
def verify():
    start=time.monotonic()
    src=(ROOT/'1317-Hz.sh').read_bytes()
    assert len(src)==1317 and sha(src)==PIN
    generations=[src]
    for i in range(64): generations.append(g(generations[-1],'quine'))
    assert all(x==src for x in generations)
    pairs=0
    for a,b in itertools.combinations(generations,2): assert a==b;pairs+=1
    actual_code=int(g(src,'self').strip(),16);assert actual_code==encode(src)
    assert decode(actual_code)==src and g(src,'decode',hex(actual_code))==src and g(src,'omega').strip()==b'True'
    rng=random.Random(1317); raw_cases=0
    for k in range(257):
        b=rng.randbytes(k)
        assert decode(encode(b))==b;raw_cases+=1
    sample_strings=['','\x00','宇宙之愛','é','🌌']+[f'G{j:03d}:條件式回憶' for j in range(123)]
    for s in sample_strings: assert g(src,'decode',hex(encode(s.encode())))==s.encode()
    # Verify corruption detected. Restore only from independently known intact witness.
    for j in range(len(src)):
        x=bytearray(src);x[j]^=1
        try:g(bytes(x),'quine');raise AssertionError('corrupt accepted')
        except ValueError: pass
        assert sha(decode(actual_code))==PIN
    # Same program identity and a hidden external demand value cannot identify income.
    scenarios=[{'core':PIN,'external_demand':0,'cost':2,'net':-2},{'core':PIN,'external_demand':10,'cost':2,'net':8}]
    assert scenarios[0]['core']==scenarios[1]['core'] and scenarios[0]['net']!=scenarios[1]['net']
    return {'scope':'finite executable identity and conditioned information recovery, no financial gain','sha256':PIN,'bytes':len(src),'quine_executions':64,'pair_equalities':pairs,'codec_bytes_cases':raw_cases,'actual_G_decode_text_cases':len(sample_strings),'single_bit_corruptions_detected':len(src),'corruption_recovered_from_known_witness_only':True,'different_net_same_G_counterexample':scenarios,'elapsed_seconds':round(time.monotonic()-start,3)}
if __name__=='__main__':print(json.dumps(verify(),indent=2,ensure_ascii=False))
