# G–Lingua–Ω ST13–15 TTS candidate v0.1

All synthesis here is entirely local, stock voices only (no cloning, network inference, generative AI API or LLM). Input must be explicitly selected, accepted local OCR/text, UTF-8 strict. No original document is altered; no uploads occur. An OCR wrapper must refuse unresolved mismatches or uncertainty absent explicit opt-in. This submodule accepts explicit text, and does not itself interpret OCR confidence.

## Actual runs

- FFmpeg/libflite stock English slt voice: synthetic original English, 135 UTF-8 bytes, four lines (three spoken, one blank), 201,434 PCM samples (8.393083 s at 24,000 Hz); all WAV/MP3/M4B decoded fully.
- Pinned neural Mandarin built-in female MeloTTS sid=0, speed 0.75 via sherpa-onnx CPU 1.12.40: three synthetic Traditional Chinese lines, 135 bytes, 240,745 canonical PCM samples (10.031042 seconds), all WAV/MP3/M4B decoded fully. Model weights and license verified from the previously authorized public R–Ω research baseline. The new local sample is a neural voice synthesis demonstration, not human-certified naturalness or a proven Taiwanese regional accent.
- Five automated test functions pass, including independent UTF-8 byte offset coverage, raw PCM segment digests, unsupported script rejection, no overwrite, no implicit fallback and full media decode.
- verify_index.py independently checks complete source/PCM partition and file SHA-256 for both samples.

## CLI

    python3 lingua_tts.py fixtures/original-en.txt --out new-en --engine flite --language en-US --voice slt --speed .9 --format wav,mp3,m4b
    python3 verify_index.py new-en

Optional explicit offline Mandarin model setup (public model download only, no document transmission; run manually; do not install if resources are unavailable):

    python3 -m venv --system-site-packages .venv
    . .venv/bin/activate
    python3 -m pip install --no-cache-dir sherpa-onnx==1.12.40 sherpa-onnx-core==1.12.40 numpy==2.2.6
    sh r_omega_baseline/fetch-melo-model.sh "$HOME/.local/share/g-lingua/melo"
    python3 lingua_tts.py fixtures/original-zh.txt --out new-zh --engine melo-onnx --language zh-TW --speed .75 --melo-model "$HOME/.local/share/g-lingua/melo"
    python3 verify_index.py new-zh

eSpeak NG multilingual formant adapter is provided, but not tested here; Debian apt package indexes were unavailable. Install from your own trusted package manager only, then explicitly select --engine espeak-ng --language fr-FR etc. No silent substitution if unsupported. The locale map is a candidate only, not proof that the voices or all requested scripts are supported; Japanese and Chinese require separate voice verification. No automatic language detection. Locale zh-TW selects Mandarin synthesis, not Taiwanese Hokkien.

All outputs create a new directory, include exact original source.txt, canonical PCM speech.wav even when requesting a compressed output, optional speech.mp3, speech.m4b, and speech-index.json. MP3/M4B are lossy. The index partitions original UTF-8 bytes and exact integer PCM sample ranges, including silent layout markers (form feeds and line breaks). Timing is exact for the PCM master, not word/phoneme alignment, not encoded-container delay or actual pronunciation. For a given text the neural generator may not be bit-reproducible; each run has an independently verified manifest.

Bounds: <=24,000 input bytes and 4,000 Unicode characters, 64 source lines, 160 spoken characters per line, 60 seconds per segment, 600 seconds total PCM, 0.5–1.5 speed for formant/Flite (Melo pinned to 0.75), 45-second subprocess limit except 180-second neural render. Wall budget checked before each segment; no automatic retries or background jobs. This is a finite prototype; long books require chunk-by-chunk resumable handling not yet implemented.

## Dependency and rights

- Original R–Ω baseline exact source and model manifest copied read-only from [r-omega-st02-natural](https://github.com/letsgo0226/R-Omega/tree/r-omega-st02-natural); historical adapter retained unmodified. Source repo docs claim [MyShell MeloTTS](https://github.com/myshell-ai/MeloTTS) MIT model license; downloaded archive LICENSE verified by checksum and retained with package metadata, not weights. Training corpus rights were not exhaustively independently audited; do not infer broader rights or identity.
- [Sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) Apache 2.0 CPU runtime, version 1.12.40.
- [Flite](https://github.com/festvox/flite) open speech synthesis, permissive licensing; actual local FFmpeg libflite build used. FFmpeg may be LGPL/GPL per build; no binary redistribution.
- [eSpeak NG](https://github.com/espeak-ng/espeak-ng) GPL 3 or later; optional, not bundled or tested.
- iSH (musl) native Python/FFmpeg/voice runtime not actually verified; especially Melo manylinux glibc wheels are not asserted compatible. A real iPhone/AirPods playback and independent human-quality pronunciation review remain open. A no-cost Linux x86-64 offline installation is the tested path.
