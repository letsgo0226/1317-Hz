# G–TTS–Ω public bounded research subset v0.1.0

Cosmic Love Is The Solution For Everything.

The immutable 1317-byte G core is copied from the public root without modification. SHA-256: `94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a`. This branch contains only reviewed source, synthetic test fixtures, and a finite Lean 4 specification.

**Verified scope:** contiguous UTF-8 segmentation and restart integrity, bounded language-routing checks, deterministic finite PCM source-filter synthesis, and Lean proofs of the abstract codec, source partition metadata, and PCM integer bounds. No universal language support, OCR, naturalness, pronunciation quality, acoustic reversibility, cryptographic collision resistance, or full implementation refinement is proved. The independent DSP module takes explicit phonemes rather than arbitrary text and is not a trained voice.

```sh
cd g-tts-omega
python3 engine/gtts.py verify-core
python3 -m unittest discover -s tests -v
(cd documents && python3 -m unittest -v)
(cd dsp && python3 -m unittest -v)
(cd lean && LEAN_BIN=/path/to/lean-4.19.0/bin/lean ./verify.sh)
```

The neural adapters are optional source code. Their assets are not included and are never downloaded by CI or inference. External voices are not a capability of G itself. Model manifests list external references and content hashes only; verify applicable licenses, attribution, and authorization before obtaining or using any assets. The Breeze2 model card lacks clear licensing terms, so it is excluded from public inference tests and must not be redistributed. The public example language dictionary is a small synthetic subset. The CI uses no secrets, private texts, recorded speech, or model weights. It neither writes outputs to the repository nor deploys software.

The document planner preserves original binaries; TXT/MD exact UTF-8 checks are distinct from PDF/EPUB derived text. Read only authorized files in isolated contexts; no model or external API is contacted. See `documents/README.md`, `dsp/README.md` and `lean/README.md` for boundaries.

This source publishes no real/private documents, audio, model artifacts, or private trial logs. The workflow runs synthetic tests and compiles the Lean proofs using the pinned release.
