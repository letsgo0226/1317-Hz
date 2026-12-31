"""Explicit externally authored generation rules and pinned local retrieval launcher."""
import hashlib,sys,ast
from pathlib import Path
from bit_encoder import encode
from bit_decoder import decode
from segmented_runner import scan,emit_from_blank
ROOT=Path(__file__).resolve().parent
G=ROOT.parent/"1317-Hz.sh"
SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
TEMPLATE='''#!/usr/bin/env python3
# Generated from explicit translator rules. G bytes are source identity only.
# External pinned Akasha retrieval engine required; no model or private data embedded.
import hashlib, pathlib, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
A=pathlib.Path.home()/".g-akasha"/"current"
EXPECTED={hashes}
def main():
    for name,digest in EXPECTED.items():
        p=A/name
        if not p.is_file() or p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
            raise SystemExit("Unverified retrieval component")
    print("Retrieval-only assistant; source-attributed public information, not a generative model.",flush=True)
    return subprocess.call([sys.executable,"-I",str(A/"G-chat.py")])
if __name__=="__main__": raise SystemExit(main())
'''
# Pinned public interface from Akasha commit 18814098d96e9889893d6a67dd753a77bda8d2bb.
PINNED_HASHES={'G-chat.py': 'c7736f79dbd23f5c4191b7504e91f7b4871286d6c822ecadf6da87c915ae1fc5', 'G-web.py': 'e29d0c98075463f6e1bb391e1b2cf27b4384acf53943637ffe4bb6ba941031b9', 'G': '067b9f22b5509a08c4d6ff6767b1b5ee9c0a068505c46a8427b2dcf028bd2b90', '1317-Hz.sh': '94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'}
def verify_g(g=G):
    data=Path(g).read_bytes()
    if len(data)!=1317 or hashlib.sha256(data).hexdigest()!=SHA: raise ValueError("G identity")
    return data
def generate(g=G):
    verify_g(g)
    data=TEMPLATE.format(hashes=repr(PINNED_HASHES)).encode()
    ast.parse(data)
    report=emit_from_blank(encode(data),g)
    recovered=decode(report["bits"])
    if recovered!=data: raise AssertionError("generated output mismatch")
    return recovered
if __name__=="__main__":
    # Explicit stdout only; no module execution or installation.
    sys.stdout.buffer.write(generate())
