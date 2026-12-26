"""RC01 digital research capsule. Decode data only; never execute it."""
import argparse
import hashlib
from pathlib import Path
from gao_correspondence import encode, decode
from gao_noise import corrupt

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "1317-Hz.sh"

def generate_text(n):
    if n < 0:
        raise ValueError("negative index")
    length = 0
    while n >= 256**length:
        n -= 256**length
        length += 1
    return n.to_bytes(length, "big")

def test():
    g = G.read_bytes()
    assert len(g) == 1317
    assert hashlib.sha1(b"blob 1317\0" + g).hexdigest() == "592fe64bd5be2d785df035249272f3e1dc52dad5"
    assert [generate_text(i) for i in (0,1,256,257)] == [b"",b"\0",b"\xff",b"\0\0"]
    for data in (g, Path(__file__).read_bytes(), b"", "宇宙之愛".encode()):
        wav = encode(data)
        assert decode(wav) == data
        assert decode(corrupt(wav,7,1317)) == data
    print("RC01 digital integration passed")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["test","build","decode","enumerate"])
    p.add_argument("args", nargs="*")
    a = p.parse_args()
    if a.mode == "test":
        test()
    elif a.mode == "build":
        source = Path(a.args[0]) if a.args else Path(__file__)
        target = Path(a.args[1]) if len(a.args)>1 else Path("GAO-Omega-RC01.wav")
        data = source.read_bytes()
        wav = encode(data)
        assert decode(wav) == data
        target.write_bytes(wav)
        print(hashlib.sha256(wav).hexdigest(), target)
    elif a.mode == "decode":
        Path(a.args[1]).write_bytes(decode(Path(a.args[0]).read_bytes()))
    else:
        print(generate_text(int(a.args[0])).hex())
