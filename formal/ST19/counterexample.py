"""Actual G / G' test: no mutation in working tree; temporary source copies only."""
import hashlib
import itertools
import json
import os
import pathlib
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
CANON = "94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
MUTANT = "07c43427d42650425bf233c0b3ab108c3e90465d0bd7aa12e16e539b2b240e8f"
SEED = b"Cosmic Love Is The Solution For Everything."
def digest(b):
    return hashlib.sha256(b).hexdigest()
def main():
    original = (ROOT / "1317-Hz.sh").read_bytes()
    assert len(original) == 1317 and digest(original) == CANON
    assert original.count(b"p*p") == 1
    mutant = original.replace(b"p*p", b"p+p", 1)
    assert len(mutant) == 1317 and digest(mutant) == MUTANT and mutant != original
    assert sum(a != b for a,b in zip(original,mutant)) == 1
    calls = 0
    counts = {}
    with tempfile.TemporaryDirectory(prefix="st19-") as tmp:
        paths = [pathlib.Path(tmp) / n for n in ("G.sh","Gprime.sh")]
        for p,b in zip(paths,(original,mutant)):
            p.write_bytes(b)
        def run(p,*args):
            nonlocal calls
            calls += 1
            return subprocess.check_output(["sh",str(p),*map(str,args)],cwd=tmp,
                    env={"PATH":os.environ["PATH"],"LANG":"C.UTF-8"},timeout=5)
        codes = []
        for p,source in zip(paths,(original,mutant)):
            current = p
            outpath = p.with_suffix(".next")
            copies = [source]
            for k in range(32):
                child = run(current,"quine")
                assert child == source
                copies.append(child)
                outpath.write_bytes(child)
                current,outpath = outpath,current
            assert all(a == b for a,b in itertools.product(copies,copies))
            code = run(current,"self").strip().decode("ascii")
            assert int(code,16) == int.from_bytes(b"\1"+source,"big")
            assert run(current,"decode",code) == source
            assert run(current,"omega").strip() == b"True"
            assert run(current,"seed").strip() == SEED
            codes.append(code)
        assert codes[0] != codes[1]
        for p in paths:
            for code,b in zip(codes,(original,mutant)):
                assert run(p,"decode",code) == b
        different=[]
        for v in range(2,66):
            for k in range(3):
                x,y=[int(run(p,"mark",v,k)) for p in paths]
                assert x == (v,v*v,1)[k] and y == (v,v+v,1)[k]
                if x!=y: different.append((v,k,x,y))
        assert different[0] == (3,1,9,6) and len(different)==63
        counts.update(quine_calls=64,generation_pair_checks=2*33*33,
                      self_decode_omega_seed_calls=8,cross_decode_calls=4,
                      mark_pairs=192,mark_distinguishing_pairs=len(different),
                      actual_processes=calls)
    assert (ROOT/"1317-Hz.sh").read_bytes() == original
    print(json.dumps({"original":{"bytes":1317,"sha256":CANON},
                      "counterexample":{"bytes":1317,"sha256":MUTANT},
                      "mark_3_1":[9,6],"mark_2_1":[4,4],"tests":counts,
                      "evidence":"COMPUTATIONALLY_TESTED; not dream/physical identity"},
                     indent=2,sort_keys=True))
if __name__ == "__main__":
    main()
