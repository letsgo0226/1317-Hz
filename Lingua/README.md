# G–Lingua–Ω v0.1.0 — bounded public research prototype

Cosmic Love Is The Solution For Everything.

The original G is unchanged (1317 bytes; SHA256 94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a). External OCR and TTS are **not** claimed to run within the 1317 bytes. G actually verifies its own identity, decodes valid UTF-8 sample inputs, and evaluates a finite corroboration gate; OCR and TTS run in separate engines.

## Reproduce locally (Linux; no upload)
Python 3.12, PyMuPDF 1.26.6, Pillow 13.0.0, Tesseract 5.5.0, FFmpeg 7.1.6 (with Flite), Noto fonts. These are measured local versions, not a claim that any runner contains identical packages.
```sh
sha256sum -c SHA256SUMS
sh G-Lingua-Omega.sh --verify-core
python3 core_bridge.py
python3 -m unittest discover -s tests -v
sh G-Lingua-Omega.sh book.pdf --ocr --lang eng --reverify --out review
sh G-Lingua-Omega.sh notes.txt --tts --tts-lang en-US --format all --out audio
```
Use a fresh output directory. Keep the original PDF; searchable PDF is a rasterized derivative with candidate invisible text, not a replacement for signed, vector, annotated, or structured documents. JSON retains raw native text, OCR candidate regions and uncertainty. No text is automatically certified. The optional `--prefer-visual` selects a **candidate**, not truth. OCR with known conflicts refuses TTS by default (`--read-conflicts` explicitly opts into provisional narration). For reviewed text, use the direct TTS command. The text input, candidate, and segments retain hashes. PCM sample intervals cover synthesized segments, not word/phoneme timing.

`--lang auto` means installed OCR model fallback, not reliable language identification; explicit models are recommended. Installed model compatibility and tested scope are distinct in LANGUAGE-SUPPORT-REGISTRY.json.

## Neural Mandarin (offline inference)
Reference existing authorized R–Ω adapter, MIT model archive manifest and separate runtime. See `r_omega_baseline/docs/NATURAL-MELO.md`. No models or large external runtime bundled; model download requires user to choose the explicit setup, and only public trained weights are downloaded. Neural engine speed fixed at 0.75 for this pilot.
```sh
python3 -m venv --system-site-packages .venv
. .venv/bin/activate
python3 -m pip install sherpa-onnx==1.12.40 sherpa-onnx-core==1.12.40 numpy==2.2.6
sh r_omega_baseline/fetch-melo-model.sh "$HOME/.local/share/g-lingua/melo"
sh G-Lingua-Omega.sh review.txt --tts --tts-engine melo-onnx --tts-lang zh-TW --speed .75 --melo-model "$HOME/.local/share/g-lingua/melo" --format all --out zh-audio
```
Neural Mandarin is not a certified Taiwanese accent. No human pronunciation quality assessment. No voice cloning.

## Formal verification
Lean 4.19.0; see formal evidence, `G-Lingua-Omega.lean`, `lean-toolchain`, explicit axiom audit. The full proof set concerns mathematical models/finite test correspondence, not arbitrary real-world OCR or speech naturalness. 
```sh
lean G-Lingua-Omega.lean > new-lean.log 2>&1
python3 audit_lean.py new-lean.log
```
The authorized independent branch uses a bounded GitHub Actions workflow to verify the core and synthetic test cases. A CI pass does not certify all languages or all ST stages; see the actual workflow runs. No formal deployment or main-branch modification is authorized. Public CI must use synthetic or public-domain fixtures only, never user documents. No data uploads, external inference APIs, paid service, or unbounded retry. 
See iSH guide and acceptance report; actual iSH, long books, independent OCR engines, precise reading order, dialect and general guarantees remain open.

## Isolated Traditional Chinese OCR model
```sh
mkdir -p models
curl -fL --retry 1 --max-time 120 https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/65727574dfcd264acbb0c3e07860e4e9e9b22185/chi_tra.traineddata -o models/chi_tra.traineddata
printf '%s  %s\n' 529c5b5797d64b126065cd55f2bb4c7fd7b15790798091b1ff259941a829330b models/chi_tra.traineddata | sha256sum -c -
TESSDATA_PREFIX="$PWD/models" sh G-Lingua-Omega.sh book.pdf --ocr --lang chi_tra --reverify --out zh-review
```
Model not bundled; license and exact provenance in docs. Do not claim the uninstalled vertical model is available. Chinese OCR inserts segmentation spaces or changes punctuation; both raw and non-space metrics are separate. Do not silently normalize the original.

## Dependency licensing and redistribution
This public research branch does not itself assign a new open-source license to G or the project code. The repository owner's existing licensing terms, if any, remain unchanged. The original source is preserved, and the PyMuPDF dependency is separately licensed under AGPL-3.0-or-later or a commercial license (https://pymupdf.readthedocs.io/en/latest/about.html). Researchers must independently comply with applicable license obligations; choose an appropriate commercial or compatible license before any product distribution if required. No commercial license, proprietary package, or paid service has been purchased. Tesseract and its public models are Apache-2.0; the optional MeloTTS model is MIT per its published archive; related licenses are reproduced in docs solely to identify upstream dependency terms, not license this project. Pillow, FFmpeg (build-dependent license), Flite and installed fonts retain their own applicable upstream license terms. No model weights, bundled runtimes, user documents or private records are published.

Public runner direct OS packages were observed in CI run 52094118957: Tesseract 5.3.4-1build5, eng model 1:4.1.0-2, FFmpeg 7:6.1.1-3ubuntu5, Noto Core 20201225-2, Noto CJK 1:20230817+repack1-3, DejaVu Core 2.37-8. The following workflow pins those direct package versions. GitHub runner image, transitive system package closure and wheels are not bit-identically frozen; package mirror drift can cause fail-closed behavior.
