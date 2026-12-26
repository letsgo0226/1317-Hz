from pathlib import Path
import subprocess
import random

root = Path(__file__).resolve().parents[1]
g = root / "1317-Hz.sh"
source = g.read_bytes()
def call(*args):
    return subprocess.check_output(["sh", str(g), *args], cwd=root)
def encode(data):
    n = 1
    for b in data:
        n = 256*n+b
    return n
assert len(source) == 1317
assert call("quine") == source
assert int(call("self"), 16) == encode(source)
assert call("decode", hex(encode(source))) == source
assert call("omega").strip() == b"True"
rng = random.Random(1317)
for s in ["", "abc", "宇宙之愛", "\x00", *["".join(chr(rng.randrange(32,127)) for _ in range(n)) for n in range(64)]]:
    data = s.encode()
    assert call("decode", hex(encode(data))) == data
for p in [2,3,5,7,11,257]:
    for k,v in enumerate([p,p*p,1]):
        assert int(call("mark",str(p),str(k))) == v
print("G integration checks passed")
