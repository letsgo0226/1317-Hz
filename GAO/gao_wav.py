"""Lossless digital PCM transport; not a neural or acoustic-channel decoder."""
import argparse
import io
import random
import wave
from pathlib import Path

RATE = 16000
REPEAT = 16

def encode(data):
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setparams((1, 1, RATE, 0, "NONE", "not compressed"))
        w.writeframes(bytes(v for b in data for v in [b]*REPEAT))
    return out.getvalue()

def decode(blob):
    with wave.open(io.BytesIO(blob), "rb") as w:
        if (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getcomptype()) != (1,1,RATE,"NONE"):
            raise ValueError("unsupported PCM format")
        n = w.getnframes()
        samples = w.readframes(n)
    if len(samples) != n or n % REPEAT:
        raise ValueError("truncated symbol")
    data = samples[::REPEAT]
    if any(samples[i*REPEAT:(i+1)*REPEAT] != bytes([b])*REPEAT for i,b in enumerate(data)):
        raise ValueError("noncanonical symbol")
    return data

def test():
    rng = random.Random(1317)
    g = Path(__file__).resolve().parents[1] / "1317-Hz.sh"
    cases = [b"", bytes(range(256)), "宇宙之愛".encode(), g.read_bytes()]
    cases += [rng.randbytes(n) for n in (1,2,31,256,4096)]
    for data in cases:
        assert decode(encode(data)) == data
    print("WAV roundtrip passed:", len(cases), "cases")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["encode","decode","test"])
    p.add_argument("source", nargs="?")
    p.add_argument("target", nargs="?")
    a = p.parse_args()
    if a.mode == "test":
        test()
    else:
        if not a.source or not a.target:
            p.error("source and target required")
        data = Path(a.source).read_bytes()
        Path(a.target).write_bytes(encode(data) if a.mode == "encode" else decode(data))
