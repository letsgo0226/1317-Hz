"""Generate labeled synthetic phoneme demonstration and verification metrics."""
from __future__ import annotations
from dataclasses import asdict
import hashlib,json,math,platform,struct,time,sys,wave
from pathlib import Path
from formant_dsp import Config,Pause,Syllable,synthesize,sample_count,write_wav
from test_formant_dsp import estimate_f0

base=Path(__file__).parent
cfg=Config(speed=0.75,pitch_hz=175,gain=.65,seed=1317)
# Explicit phoneme program; the Chinese labels specify intended examples only.
tokens=[]
for tone in (1,2,3,4):
    tokens += [Syllable("m",("a",),tone,duration=.43),Pause(.12)]
tokens += [
    Pause(.32),Syllable("n",("i",),2,duration=.34),
    Syllable("h",("a","u"),3,duration=.48),Pause(.25),
    Syllable(None,("a","i"),4,duration=.45)
]
start=time.perf_counter(); pcm=synthesize(tokens,cfg); elapsed=time.perf_counter()-start
path=base/"DSP_explicit_phonemes_demo.wav";write_wav(path,pcm,cfg)
assert pcm==synthesize(tokens,cfg)
with wave.open(str(path),"rb") as w:
    assert w.getnframes()==sample_count(tokens,cfg)==len(pcm)
    assert w.readframes(w.getnframes())==struct.pack(f"<{len(pcm)}h",*pcm)

f0={}
for tone in (1,2,3,4):
    example=synthesize((Syllable(None,("a",),tone,duration=.6),),Config())
    f0[str(tone)]={"early_Hz":round(estimate_f0(example[1800:3200]),1),
                  "late_Hz":round(estimate_f0(example[-3200:-1800]),1)}
peak=max(map(abs,pcm))/32767
rms=math.sqrt(sum(v*v for v in pcm)/len(pcm))/32767
meta={
    "status":"EXPERIMENTAL independent source-filter DSP; not natural TTS",
    "intended_sound_sequence":"ma1 ma2 ma3 ma4; ni2 hao3; ai4 (媽、麻、馬、罵；你好；愛)",
    "input_is_explicit_phonemes_not_text":True,
    "config":asdict(cfg),
    "tokens":[{"token_type":type(t).__name__,**asdict(t)} for t in tokens],
    "wave":{
        "filename":path.name,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"sample_rate":cfg.sample_rate,
        "channels":1,"bits_per_sample":16,"samples":len(pcm),"duration_seconds":len(pcm)/cfg.sample_rate,
        "peak_normalized":peak,"rms_dBFS":round(20*math.log10(rms),2),
        "clipped_samples":sum(abs(v)>=32767 for v in pcm),
        "exact_same_runtime_repeat":True,"wave_roundtrip_pcm_verified":True
    },
    "tone_waveform_estimate_autocorrelation_Hz":f0,
    "compute":{"elapsed_seconds":round(elapsed,3),"real_time_factor":round(elapsed/(len(pcm)/cfg.sample_rate),3),
               "python":sys.version.split()[0],"platform":platform.platform()},
    "limits":["Hand-authored resonant formants; no trained acoustic model or general text frontend.",
              "Autocorrelation estimates tone pitch, not intelligibility, pronunciation or naturalness.",
              "No human listening assessment performed; no Mandarin coverage claim.",
              "Determinism measured within one runtime only; cross-platform floating-point equality unproven.",
              "No formal claim equating this DSP module to G's own instruction semantics."]
}
(base/"DSP_demo_verification.json").write_text(json.dumps(meta,ensure_ascii=False, indent=2)+"\n")
print(json.dumps(meta["wave"],indent=2));print(meta["tone_waveform_estimate_autocorrelation_Hz"]);print(meta["compute"])
