"""Experimental explicit-phoneme, deterministic source-filter speech synthesis.

No pretrained model, no external engine/API, no text-to-phoneme conversion.
The hand-authored formants and lexical tones are illustrative, not measured
speaker vocal tract data or clinical/linguistic validation.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import random
import struct
import wave
from pathlib import Path
from typing import Iterable, Sequence

SAMPLE_RATE = 24000
# Frequencies (Hz), bandwidths (Hz). Approximate adult Mandarin vowel targets.
# Values are hand-selected engineering parameters, not a pronunciation corpus.
VOWELS = {
    "a": ((760, 1250, 2550), (100, 160, 210)),
    "i": ((290, 2450, 3200), (70, 150, 230)),
    "u": ((330, 800, 2200), (80, 120, 200)),
    "y": ((310, 1900, 2700), (80, 140, 220)),
    "e": ((470, 1800, 2550), (100, 150, 220)),
    "o": ((500, 900, 2450), (100, 130, 220)),
    "ə": ((510, 1450, 2500), (100, 170, 220)),
}
SONORANTS = {
    "m": ((260, 1050, 2200), (130, 200, 300)),
    "n": ((290, 1700, 2600), (110, 200, 280)),
    "ng": ((280, 1250, 2400), (120, 220, 300)),
    "l": ((350, 1350, 2800), (100, 170, 250)),
}
ONSETS = {None, "m", "n", "l", "h", "s", "sh", "x", "p", "t", "k"}
CODAS = {None, "n", "ng"}
TONES = {
    1: (1.06, 1.06, 1.06),
    2: (0.82, 0.96, 1.23),
    3: (0.89, 0.67, 1.06),
    4: (1.27, 0.97, 0.72),
    5: (0.96, 0.88, 0.91),
}

@dataclass(frozen=True)
class Syllable:
    onset: str | None
    vowels: tuple[str, ...]
    tone: int
    coda: str | None = None
    duration: float = 0.44  # nominal seconds before rate scaling
    def __post_init__(self):
        if self.onset not in ONSETS or self.coda not in CODAS:
            raise ValueError("unsupported onset/coda")
        if (not isinstance(self.vowels, tuple) or not 1 <= len(self.vowels) <= 3
            or any(v not in VOWELS for v in self.vowels)):
            raise ValueError("vowels must be 1–3 symbols from VOWELS")
        if type(self.tone) is not int or self.tone not in TONES:
            raise ValueError("tone must be integer 1..5")
        if not math.isfinite(self.duration) or not 0.15 <= self.duration <= 1.2:
            raise ValueError("duration must be 0.15..1.2 seconds")

@dataclass(frozen=True)
class Pause:
    duration: float
    def __post_init__(self):
        if not math.isfinite(self.duration) or not 0 <= self.duration <= 2:
            raise ValueError("pause must be 0..2 seconds")

@dataclass(frozen=True)
class Config:
    sample_rate: int = SAMPLE_RATE
    speed: float = 1.0
    pitch_hz: float = 175.0
    gain: float = 0.65
    seed: int = 1317
    def __post_init__(self):
        if self.sample_rate != SAMPLE_RATE:
            raise ValueError("only 24000 Hz supported")
        if not math.isfinite(self.speed) or not 0.5 <= self.speed <= 2.0:
            raise ValueError("speed must be 0.5..2")
        if not math.isfinite(self.pitch_hz) or not 90 <= self.pitch_hz <= 300:
            raise ValueError("pitch_hz must be 90..300")
        if not math.isfinite(self.gain) or not 0 <= self.gain <= 0.95:
            raise ValueError("gain must be 0..0.95")
        if type(self.seed) is not int or not 0 <= self.seed < (1 << 64):
            raise ValueError("seed must be uint64")

def _smoothstep(t: float) -> float:
    t = max(0.0, min(t, 1.0))
    return t * t * (3 - 2 * t)

def _mix(a: float, b: float, t: float) -> float:
    return a + (b-a)*t

def _piecewise(values: Sequence[float], t: float) -> float:
    if len(values) == 1:
        return values[0]
    pos = max(0.0, min(1.0, t)) * (len(values)-1)
    i = min(len(values)-2, int(pos))
    return _mix(values[i], values[i+1], _smoothstep(pos-i))

def tone_f0(tone: int, position: float, base_pitch: float) -> float:
    """Desired instantaneous fundamental frequency; position normalized [0,1]."""
    return base_pitch * _piecewise(TONES[tone], position)

def _vowel_target(vowels: Sequence[str], t: float):
    return tuple(_piecewise([VOWELS[v][0][i] for v in vowels], t) for i in range(3)), tuple(_piecewise([VOWELS[v][1][i] for v in vowels], t) for i in range(3))

def _blend_target(left, right, t):
    return tuple(tuple(_mix(a, b, t) for a,b in zip(x,y, strict=True)) for x,y in zip(left,right, strict=True))

def _target(syl: Syllable, t: float):
    """Formant target + voiced/noise strength along explicit segment schedule."""
    onset_end = 0.17 if syl.onset else 0.0
    coda_start = 0.83 if syl.coda else 1.0
    v = max(0.0, min(1.0, (t-onset_end)/(coda_start-onset_end)))
    nucleus = _vowel_target(syl.vowels, v)
    if syl.onset and t < onset_end:
        p = t / onset_end
        if syl.onset in SONORANTS:
            return _blend_target(SONORANTS[syl.onset], nucleus, _smoothstep(p)), _mix(0.4, 1, p), 0.0
        # Audible aspiration/frication; stops have closure then a brief burst.
        if syl.onset in {"p", "t", "k"}:
            noise = 0.02 if p < 0.58 else 0.62 * (1 - (p-0.58)/0.42)
        else:
            noise = (0.36 if syl.onset == "h" else 0.55) * math.sin(math.pi * p)
        voice = _smoothstep((p-0.55)/0.45)
        return nucleus, voice, noise
    if syl.coda and t >= coda_start:
        p = (t-coda_start)/(1-coda_start)
        return _blend_target(nucleus, SONORANTS[syl.coda], _smoothstep(p)), _mix(1, 0.48, p), 0.0
    return nucleus, 1.0, 0.0

def _harmonic_weights(f0: float, formants, widths, rate: int) -> tuple[float, ...]:
    """Source (1/sqrt(h)) × three Lorentzian resonant filter magnitudes."""
    count = min(32, int(0.45 * rate / f0))
    result = []
    for h in range(1, count+1):
        f = f0 * h
        # Broad formant peaks; background floor retains low harmonics.
        envelope = 0.035 + sum(w / math.sqrt(1 + ((f - fc) / bw)**2)
                              for fc, bw, w in zip(formants,widths,(1.0,0.7,0.5),strict=True))
        result.append(envelope / math.sqrt(h))
    # Absolute sum bound means oscillatory output remains [-1, 1].
    scale = max(sum(result), 1e-10)
    return tuple(v / scale for v in result)

def _syllable(syl: Syllable, cfg: Config, n: int, rng: random.Random) -> list[float]:
    data = []
    phase = 0.0
    old_noise = 0.0
    weights: tuple[float, ...] = ()
    fade = max(1, round(cfg.sample_rate * 0.008))
    for i in range(n):
        pos = i / max(n-1, 1)
        f0 = tone_f0(syl.tone, pos, cfg.pitch_hz)
        phase = (phase + 2*math.pi * f0/cfg.sample_rate) % (2*math.pi)
        (formants, widths), voice, noise = _target(syl, pos)
        if i % 32 == 0:
            weights = _harmonic_weights(f0, formants, widths, cfg.sample_rate)
        # Harmonic glottal source filtered by resonances; no learned model.
        source = sum(w * math.sin((idx+1)*phase) for idx,w in enumerate(weights))
        white = rng.uniform(-1.0,1.0) if noise > 0 else 0.0
        # First-difference noise for fricatives, raw breath noise for /h/.
        shaped = white if syl.onset == "h" else 0.5*(white-old_noise)
        old_noise = white
        attack_release = min(1.0, i/fade, (n-1-i)/fade)
        value = attack_release * ((source * 0.82 * voice) + shaped * noise * 0.18)
        data.append(value)
    return data

def sample_count(tokens: Iterable[Syllable | Pause], cfg: Config) -> int:
    return sum(round(t.duration * cfg.sample_rate / cfg.speed) for t in tokens)

def synthesize(tokens: Sequence[Syllable | Pause], cfg: Config = Config()) -> tuple[int, ...]:
    """Mono signed PCM16; finite 100-token/30-second limit, no external calls."""
    if not 1 <= len(tokens) <= 100 or any(not isinstance(t, (Syllable, Pause)) for t in tokens):
        raise ValueError("provide 1..100 explicit syllables/pauses")
    n_total = sample_count(tokens,cfg)
    if n_total < 1 or n_total > 30 * cfg.sample_rate:
        raise ValueError("output must be >0 and <=30 seconds")
    rng = random.Random(cfg.seed)
    output: list[int] = []
    for token in tokens:
        n = round(token.duration*cfg.sample_rate/cfg.speed)
        signal = [0.0]*n if isinstance(token, Pause) else _syllable(token,cfg,n,rng)
        output.extend(round(x * cfg.gain * 32767) for x in signal)
    assert len(output) == n_total and max(abs(v) for v in output) <= 32767
    return tuple(output)

def write_wav(path: Path | str, pcm: Sequence[int], cfg: Config = Config()) -> None:
    with wave.open(str(path),"wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(cfg.sample_rate)
        out.writeframes(struct.pack(f"<{len(pcm)}h", *pcm))
