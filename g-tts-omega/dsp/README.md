# G–TTS–Ω experimental independent DSP source-filter module

This **experimental** module implements actual speech-like waveform generation
using only the Python standard library and hand-authored engineering parameters.
It is not a third-party TTS wrapper, a trained Mandarin voice, a general
text-to-phoneme frontend, or evidence that the 1317-byte G core directly
synthesizes speech. Original G remains unchanged. The system's independent
acoustic research component is explicitly separate from G and from pretrained
TTS baselines.

## Reproduce

Python 3.12.16 was used; only standard-library Python is required for synthesis.
From this directory:

```sh
python -m unittest -v test_formant_dsp
python make_demo.py
ffprobe -v error -show_entries format=duration,size:stream=codec_name,sample_rate,channels,bits_per_sample -of json DSP_explicit_phonemes_demo.wav
ffmpeg -v error -xerror -i DSP_explicit_phonemes_demo.wav -f null -
```

The generated report contains timing and platform-specific fields, so a new run
will normally change its report hash. Private archival report and manifest are retained separately. The WAV hash is reproducible in the tested
runtime, not promised across platforms.

## Algorithm

An explicit sequence of syllable tokens consists of optional onset, one to
three Mandarin-inspired vowel symbols, lexical tone number (1–5), optional
nasal coda and nominal duration. No semantic or text-to-phoneme processing is
claimed. A Pause has a finite specified duration. Controls: sample rate fixed
24 kHz, speed 0.5–2.0, base pitch 90–300 Hz, gain 0–0.95, unsigned 64-bit
random seed. Input limited to 100 tokens and 30 seconds decoded PCM.

For each sample, interpolate a hand-authored tone ratio r(t) and calculate
F0(t) = base_pitch × r(t). Accumulate oscillator phase by 2πF0/fs. Harmonic
amplitudes are a 1/√h glottal source spectrum multiplied by three Lorentzian
formant responses and a background floor. Formant and bandwidth targets
interpolate across explicit vowels; a voiced nasal approximation changes
targets, and simple noise models approximate aspiration/frication or a stop
burst. Harmonics are bounded to at most 32 and to below 45% of sample rate at
each weight calculation. The sum of absolute harmonic weights is normalized.
An 8 ms attack/release, bounded deterministic noise and output gain constrain
amplitude. Samples are rounded to signed PCM16 and written as mono WAV.
The implementation processes the specified number of samples; it performs no
network operation. The selected targets are engineering approximations,
not calibrated vocal tract measurements.

## Evaluation

The original local tests showed 9 passing tests: tone range/PCM bounds, amplitude
and silence, duration and rate, actual waveform pitch, rejection of invalid
inputs, same-runtime reproduction, rising/falling tone contrast, vowel spectral
contrast, WAV encoding. These tests measure properties of the generated waveform,
not human perception. The Vowel /i/ high/low harmonic energy ratio measured
0.588, vs /a/ 0.174 in a separate finite measurement; the test requires a
greater-than-twofold ratio rather than exact numbers.

The 5.386667-second demonstration has an intended phoneme sequence:
ma1 ma2 ma3 ma4; ni2 hao3; ai4 (媽、麻、馬、罵；你好；愛). The 2 in ni2 is explicit
tone-sandhi input rather than automatic linguistic inference. The examples
are intended correspondence labels, not a validated transcription of what a
human listener hears. They are deliberately **not** a natural voice or a natural-language passage. The purpose is to establish
independent waveform synthesis and quantifiable speech-signal controls.

At 0.75× rate, 175 Hz base pitch, and gain 0.65, the demo had 129,280 PCM
samples, zero clipping, full ffmpeg decode, exact same-runtime repetition,
and a cryptographic hash. Autocorrelation on separate 0.6s vowels estimates
tone 1 stable 186→186 Hz, tone 2 rising 150→201.7 Hz, tone 4 falling
206.9→137.9 Hz. The 3rd tone contour is set to falling−rising in code, but
only the finite range is explicitly tested; no third-tone perception claim.

## Limitations and next research

This is a source-filter research prototype, **not** a finished natural speech
engine. No prosodic coarticulation corpus, learned model, human listening
rating, intelligibility/WER test, automatic polyphone disambiguation, complete
phoneme inventory, multilingual support, mobile native implementation or
clinical/physiological claim is present. Objective tone/formant/PCM measures
do not establish naturalness. To improve genuinely: independently design a
complete lexical/phoneme inventory; derive phonetic timing and context rules
from lawfully licensed speech data; calibrate acoustic models; compare
independent and licensed third-party engines on held-out texts; use
consented listening evaluations. Do not extrapolate synthetic examples to a
general language system.

---

## 繁體中文摘要

本模組是以手工指定音素及聲調為輸入的獨立數位訊號合成原型，不調用既有
TTS 引擎、不用大型語言模型、不改動原始 G。使用聲門諧波、三組共振峰、簡化鼻音
與噪音濾波產生 24kHz、16-bit 單聲道 PCM，並以有限樣本與幅度限制確保數值範圍。
9 項獨立測試實際通過，包括波形基頻及升降調、自身可重現性、速度、振幅、
母音頻譜差異、WAV 還原。試聽檔僅是音素工程展示（預期「媽麻馬罵；你好；愛」），
不等同自然朗讀，更不代表已完成通用繁體中文 TTS。尚未經人工發音或自然度驗證，
亦未以完整詞典、文本語義或跨語言訓練模型進行實作。
