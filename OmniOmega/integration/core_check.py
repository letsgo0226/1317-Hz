"""Immutable G integrity and bounded subprocess checks (no deploy or network)."""
from pathlib import Path
from hashlib import sha256
import subprocess, json, sys, tempfile
EXPECTED="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
def check(path, generations=8):
    if type(generations) is not int or not 1 <= generations <= 16: raise ValueError("generation bound")
    path=Path(path).resolve()
    raw=path.read_bytes()
    if len(raw)!=1317 or sha256(raw).hexdigest()!=EXPECTED: raise ValueError("immutable G mismatch")
    def invoke(p,*args):
        assert p.is_file()
        return subprocess.run(["sh",str(p),*args],check=True,capture_output=True,timeout=5).stdout
    with tempfile.TemporaryDirectory(prefix="omni-core-") as td:
        p=Path(td)/"G.sh";p.write_bytes(raw)
        for _ in range(generations):
            q=invoke(p,"quine")
            assert q==raw
            p.write_bytes(q)
        assert invoke(p,"decode",invoke(p,"self").decode().strip())==raw
        assert invoke(p,"omega").strip()==b"True"
        corpus=["","synthetic convention","知識","αβ 🐬","\n"]
        for s in corpus:
            h=hex(int.from_bytes(b"\x01"+s.encode(),"big"))
            assert invoke(p,"decode",h)==s.encode()
    return {"size":len(raw),"sha256":EXPECTED,"quine_generations":generations,"roundtrip_core":True,"synthetic_utf8_roundtrips":len(corpus),"scope":"EXACT_BYTES_FINITE_EXECUTION"}
if __name__=="__main__":print(json.dumps(check(sys.argv[1]),ensure_ascii=False,indent=2))
