# Procedurally generated, royalty-free upbeat pop bed (no samples, no copyrighted material).
# 112 BPM, D major, I-V-vi-IV, with a catchy pluck melody, offbeat piano stabs, bass, drums
# and a gentle sidechain "pump" on the pads. Also writes a short whoosh+impact SFX for the hook.
import numpy as np, wave, sys
SR = 48000; BPM = 112; beat = 60 / BPM; bar = 4 * beat
dur = float(sys.argv[2]); n = int(SR * dur)
L = np.zeros(n); R = np.zeros(n); rng = np.random.default_rng(11)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def env(t, a, d): return np.minimum(t / a, 1) * np.exp(-t / d)
def add(sig, start, pan=0.5, gain=1.0):
    s = int(start * SR)
    if s >= n: return
    e = min(n, s + len(sig)); sig = sig[:e - s] * gain
    L[s:e] += sig * np.sqrt(1 - pan); R[s:e] += sig * np.sqrt(pan)
def tone(f, d, a=0.005, dec=0.3, harm=(1, .5, .25, .12), detune=0.0):
    t = np.arange(int(d * SR)) / SR
    w = sum(h * np.sin(2 * np.pi * f * (k + 1) * (1 + detune) * t) for k, h in enumerate(harm))
    return w * env(t, a, dec)

prog = [[62, 66, 69], [61, 64, 69], [59, 62, 66], [59, 62, 67]]      # D  A/C#  Bm  G
roots = [38, 33, 35, 31]
# melody motif per 2 bars (beat offset, midi, length in beats)
motif_a = [(0, 74, .5), (.5, 76, .5), (1, 78, 1), (2, 76, .5), (2.5, 74, .5), (3, 73, 1),
           (4, 71, .5), (4.5, 73, .5), (5, 74, 1.5), (6.5, 69, .5), (7, 71, 1)]
motif_b = [(0, 74, .5), (.5, 76, .5), (1, 78, .75), (1.75, 81, .75), (2.5, 78, .5), (3, 76, 1),
           (4, 74, .5), (4.5, 76, .5), (5, 78, 1), (6, 76, .5), (6.5, 74, 1.5)]
nbars = int(dur / bar) + 1
pump = np.ones(n)
for b in range(nbars):
    t0 = b * bar; ch = prog[b % 4]
    # pad (soft, detuned), pumped later
    for m in ch:
        for det, pan in ((-0.003, 0.25), (0.003, 0.75)):
            t = np.arange(int((bar + .2) * SR)) / SR
            w = (np.sin(2 * np.pi * hz(m) * (1 + det) * t) + .3 * np.sin(4 * np.pi * hz(m) * (1 + det) * t))
            w *= np.minimum(t / .08, 1) * np.minimum(1, (bar + .2 - t) / .2).clip(0) * 0.03
            add(w, t0, pan)
    # offbeat piano stabs
    for q in range(4):
        for m in ch:
            add(tone(hz(m + 12), .35, .003, .12, (1, .6, .3, .15)), t0 + (q + .5) * beat, 0.4 + 0.05 * (m % 3), 0.035)
    # bass: driving 8ths with octave pops
    for e8 in range(8):
        m = roots[b % 4] + (12 if e8 % 4 == 3 else 0)
        add(tone(hz(m), beat / 2, .004, .16, (1, .35, .1)), t0 + e8 * beat / 2, 0.5, 0.16)
    # melody (enters at bar 1)
    if b >= 1 and b % 2 == 1:
        mot = motif_a if (b // 2) % 2 == 0 else motif_b
        for off, m, ln in mot:
            ts = t0 - bar + off * beat + bar  # aligned to start of this 2-bar phrase
            add(tone(hz(m), ln * beat + .3, .004, .28, (1, .45, .2, .1, .05)), (b - 1) * bar + off * beat, 0.55, 0.075)
            add(tone(hz(m + 12), ln * beat + .3, .004, .18, (1, .2)), (b - 1) * bar + off * beat + .18, 0.3, 0.018)  # echo
    # drums
    for q in range(4):
        tq = t0 + q * beat
        t = np.arange(int(.32 * SR)) / SR
        f = 48 + 90 * np.exp(-t / .028)
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, .002, .13), tq, .5, 0.34)       # kick 4-on-floor
        s = int(tq * SR); pump[s:s + int(.28 * SR)] = np.minimum(pump[s:s + int(.28 * SR)], 0.35 + 0.65 * (np.arange(min(int(.28 * SR), n - s)) / (.28 * SR)) ** 1.5)
        if q % 2 == 1:                                                                         # clap 2 & 4
            t = np.arange(int(.25 * SR)) / SR
            cl = rng.standard_normal(len(t)) * (env(t, .001, .06) + .5 * env(np.maximum(t - .012, 1e-6), .001, .05))
            cl = np.convolve(cl, [1, -0.85], "same")
            add(cl, tq, .45, 0.07)
        t = np.arange(int(.08 * SR)) / SR                                                      # hats
        hh = np.diff(rng.standard_normal(len(t) + 1)) * env(t, .001, .02)
        add(hh, tq + beat / 2, .6, 0.04); add(hh, tq, .4, 0.015)
# apply pump to everything except drums is ideal; approximate: pump whole mix lightly
mix = np.stack([L, R], 1) * (0.55 + 0.45 * pump)[:, None]
fi, fo = int(.05 * SR), int(2.5 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = np.tanh(mix * 1.4) / 1.4
mix /= np.abs(mix).max() / 0.8
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

# hook SFX: reverse-swell whoosh into a soft sub impact (1.2 s)
t = np.arange(int(1.2 * SR)) / SR
noise = rng.standard_normal(len(t))
from numpy.fft import rfft, irfft
sw = np.zeros(len(t))
whoosh = np.convolve(noise, np.ones(30) / 30, "same") * np.exp(-((t - .02) / .18) ** 2) * 0.5
imp = np.sin(2 * np.pi * np.cumsum(45 + 70 * np.exp(-t / .05)) / SR) * env(t, .002, .35)
sfx = whoosh + imp * 0.9
sfx /= np.abs(sfx).max() / 0.8
st = np.stack([sfx, sfx], 1)
with wave.open(sys.argv[3], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
