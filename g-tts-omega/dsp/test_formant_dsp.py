import hashlib
import math
import struct
import tempfile
import unittest
import wave
from pathlib import Path
from formant_dsp import Config, Pause, Syllable, sample_count, synthesize, tone_f0, write_wav

def estimate_f0(pcm, sr=24000, lo=80, hi=400):
    """Normalized autocorrelation; returns first strong local peak."""
    count = len(pcm)
    xmin, xmax = round(sr/hi), round(sr/lo)
    corr = []
    for lag in range(xmin,xmax+1):
        a,b=pcm[:-lag],pcm[lag:]
        den=math.sqrt(sum(v*v for v in a)*sum(v*v for v in b))
        corr.append(sum(x*y for x,y in zip(a,b))/den if den else 0.0)
    peaks=[i for i in range(1,len(corr)-1) if corr[i] > corr[i-1] and corr[i]>=corr[i+1]]
    target=max(corr,default=0)*0.88
    eligible=[i for i in peaks if corr[i]>=target]
    selected=eligible[0] if eligible else max(range(len(corr)),key=corr.__getitem__)
    return sr/(selected+xmin)

class FormantTests(unittest.TestCase):
    def test_duration_and_speed(self):
        toks=(Syllable("m",("a",),1,duration=0.3),Pause(0.1))
        a,b=Config(speed=1),Config(speed=0.75)
        self.assertEqual(len(synthesize(toks,a)),sample_count(toks,a))
        self.assertEqual(len(synthesize(toks,b)),sample_count(toks,b))
        self.assertGreater(sample_count(toks,b),sample_count(toks,a))
    def test_reproducibility(self):
        toks=(Syllable("h",("a","u"),3,duration=0.25),)
        a=synthesize(toks,Config(seed=7))
        b=synthesize(toks,Config(seed=7))
        self.assertEqual(a,b)
        self.assertNotEqual(hashlib.sha256(struct.pack(f"<{len(a)}h",*a)).hexdigest(),
                            hashlib.sha256(struct.pack(f"<{len(b)}h",*synthesize(toks,Config(seed=8)))).hexdigest())
    def test_pitch_waveform(self):
        toks=(Syllable(None,("a",),1,duration=0.5),)
        for pitch in (125,200,260):
            s=synthesize(toks,Config(pitch_hz=pitch))
            measured=estimate_f0(s[5000:7200])
            self.assertAlmostEqual(measured,pitch*1.06,delta=5)
    def test_tone_contour_waveform(self):
        for tone, rising in ((2, True),(4,False)):
            s=synthesize((Syllable(None,("a",),tone,duration=0.6),))
            first=estimate_f0(s[1800:3200])
            last=estimate_f0(s[-3200:-1800])
            if rising:self.assertGreater(last,first+30)
            else:self.assertLess(last,first-30)
    def test_vowel_spectral_contrast(self):
        # Compare harmonic energy ratios of two synthesized vowel targets.
        def ratio(v):
            pcm=synthesize((Syllable(None,(v,),1,duration=0.4),),Config(pitch_hz=175))[2400:7200]
            f0=175*1.06
            def power(f):
                w=math.tau*f/24000
                return (sum(x*math.cos(i*w) for i,x in enumerate(pcm))**2+
                        sum(x*math.sin(i*w) for i,x in enumerate(pcm))**2)/len(pcm)**2
            return sum(power(h*f0) for h in range(10,18))/sum(power(h*f0) for h in range(2,6))
        self.assertGreater(ratio("i"),ratio("a")*2.0)
    def test_amplitude_and_silence(self):
        toks=(Syllable("m",("a",),1,duration=0.2),Pause(0.05))
        a=synthesize(toks,Config(gain=0.25)); b=synthesize(toks,Config(gain=0.5))
        self.assertLessEqual(abs(2*max(map(abs,a))-max(map(abs,b))),2)
        self.assertEqual(max(map(abs,synthesize(toks,Config(gain=0)))),0)
        self.assertEqual(a[-1200:],(0,)*1200)
        self.assertLess(max(map(abs,synthesize(toks,Config(gain=0.95)))),32767)
    def test_wav_format(self):
        toks=(Syllable("m",("a",),1,duration=0.2),)
        s=synthesize(toks)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"output.wav"; write_wav(p,s)
            with wave.open(str(p),"rb") as w:
                self.assertEqual((w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes()),(1,2,24000,len(s)))
                self.assertEqual(w.readframes(len(s)),struct.pack(f"<{len(s)}h",*s))
    def test_reject_invalid(self):
        for kwargs in ({"speed":0},{"speed":float("nan")},{"pitch_hz":310},{"gain":1},{"sample_rate":44100}):
            with self.assertRaises(ValueError):Config(**kwargs)
        with self.assertRaises(ValueError): Syllable("bad",("a",),1)
        with self.assertRaises(ValueError): Syllable(None,("bad",),1)
        with self.assertRaises(ValueError): Syllable(None,("a",),0)
        with self.assertRaises(ValueError): synthesize([])
        with self.assertRaises(ValueError): synthesize([Pause(2)]*31,Config(speed=0.5))
        with self.assertRaises(ValueError): synthesize([Pause(0)])
    def test_all_tones_finite(self):
        for tone in range(1,6):
            s=synthesize((Syllable("m",("a",),tone,duration=0.2),))
            self.assertTrue(s)
            self.assertGreater(max(map(abs,s)),0)
            self.assertTrue(all(-32767<=v<=32767 for v in s))
            self.assertTrue(all(0<tone_f0(tone,t,175)<400 for t in (0,0.5,1)))
if __name__=="__main__": unittest.main(verbosity=2)
