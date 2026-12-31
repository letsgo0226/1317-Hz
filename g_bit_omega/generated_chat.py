#!/usr/bin/env python3
# Generated from explicit translator rules. G bytes are source identity only.
# External pinned Akasha retrieval engine required; no model or private data embedded.
import hashlib, pathlib, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
A=pathlib.Path.home()/".g-akasha"/"current"
EXPECTED={'G-chat.py': 'c7736f79dbd23f5c4191b7504e91f7b4871286d6c822ecadf6da87c915ae1fc5', 'G-web.py': 'e29d0c98075463f6e1bb391e1b2cf27b4384acf53943637ffe4bb6ba941031b9', 'G': '067b9f22b5509a08c4d6ff6767b1b5ee9c0a068505c46a8427b2dcf028bd2b90', '1317-Hz.sh': '94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'}
def main():
    for name,digest in EXPECTED.items():
        p=A/name
        if not p.is_file() or p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
            raise SystemExit("Unverified retrieval component")
    print("Retrieval-only assistant; source-attributed public information, not a generative model.",flush=True)
    return subprocess.call([sys.executable,"-I",str(A/"G-chat.py")])
if __name__=="__main__": raise SystemExit(main())
