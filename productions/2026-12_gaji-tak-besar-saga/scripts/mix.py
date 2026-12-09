"""Original synthesized score + SFX + (optional) ElevenLabs VO -> work/mix.wav
All sounds are generated here from scratch (no third-party samples) -> safe for social platforms."""
import json, os, subprocess, numpy as np
from scipy.signal import butter, sosfilt
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SR = 48000
T = json.load(open(P + 'timing.json'))
CUES = json.load(open(P + 'work/cues.json'))
DUR = T['duration'] + 0.6
N = int(DUR * SR)
rng = np.random.default_rng(42)

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def t_(d): return np.arange(int(d * SR)) / SR
def env(d, a=.005, r=None, curve=4):
    t = t_(d); e = np.minimum(1, t / max(a, 1e-4))
    return e * np.exp(-curve * t / d) if r is None else e * np.clip((d - t) / r, 0, 1)
def noise(d): return rng.standard_normal(int(d * SR))
def sine(f, d, ph=0):
    f = np.broadcast_to(f, (int(d * SR),)) if np.ndim(f) else f
    return np.sin(2 * np.pi * np.cumsum(np.full(int(d * SR), f) if np.ndim(f) == 0 else f) / SR + ph)
def sweep(f0, f1, d, kind='exp'):
    n = int(d * SR); k = np.linspace(0, 1, n)
    f = f0 * (f1 / f0) ** k if kind == 'exp' else f0 + (f1 - f0) * k
    return np.sin(2 * np.pi * np.cumsum(f) / SR)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)

# ---------------- SFX LIBRARY ----------------
def sfx(type_, dur=None):
    if type_ in ('whoosh', 'swoosh_big', 'transition', 'transition_dark', 'transition_bright'):
        d = {'whoosh': .45, 'swoosh_big': .7, 'transition': .5, 'transition_dark': .9, 'transition_bright': .9}[type_]
        n = noise(d); k = np.linspace(0, 1, len(n)); cen = 400 + 3500 * np.sin(np.pi * k) ** 2
        out = np.zeros_like(n)
        for i, (a, b) in enumerate([(200, 600), (600, 1500), (1500, 4000), (4000, 9000)]):
            w = np.exp(-((np.log(cen) - np.log((a + b) / 2)) ** 2) / .5); out += bp(n, a, b) * w
        out *= np.sin(np.pi * k) ** 1.5
        if type_ == 'transition_dark': out = lp(out, 1500) * 1.6 + .4 * sweep(220, 55, d) * np.exp(-3 * k)
        if type_ == 'transition_bright': out += .25 * sum(np.sin(2 * np.pi * mtof(m) * t_(d)) for m in (84, 88, 91)) * np.sin(np.pi * k) ** 2
        return out * .8
    if type_ in ('impact', 'reveal_hit', 'logo_hit', 'boom_soft', 'bass_drop'):
        d = {'impact': 1.2, 'reveal_hit': 1.8, 'logo_hit': 2.2, 'boom_soft': 1.4, 'bass_drop': 1.6}[type_]
        k = sweep(140, 38, d) * np.exp(-t_(d) * (3 if type_ != 'bass_drop' else 1.6))
        nz = lp(noise(d), 2500) * np.exp(-t_(d) * 18)
        out = k * 1.1 + nz * (.6 if type_ != 'boom_soft' else .15)
        if type_ in ('reveal_hit', 'logo_hit'):
            sh = hp(noise(d), 5000) * np.exp(-t_(d) * 2.5) * .25
            ch = sum(np.sin(2 * np.pi * mtof(m) * t_(d)) for m in (60, 64, 67, 72)) * np.exp(-t_(d) * 1.2) * .18
            out += sh + ch
        return out
    if type_ in ('hit', 'pop_hit', 'neg_hit', 'thud'):
        d = .45; k = sweep(180, 60, d) * np.exp(-t_(d) * 12)
        out = k + lp(noise(d), 3000) * np.exp(-t_(d) * 30) * .5
        if type_ == 'pop_hit': out += np.sin(2 * np.pi * 880 * t_(d)) * np.exp(-t_(d) * 25) * .4
        if type_ == 'neg_hit': out += (np.sign(np.sin(2 * np.pi * 110 * t_(d)))) * np.exp(-t_(d) * 8) * .25
        return out
    if type_ in ('pop', 'pop_low', 'step', 'key'):
        d = .14; f0 = {'pop': 900, 'pop_low': 420, 'step': 260, 'key': 2400}[type_]
        if type_ == 'key':
            return hp(noise(.05), 2000) * np.exp(-t_(.05) * 120) * .9
        return sweep(f0 * 1.8, f0, d) * np.exp(-t_(d) * 35)
    if type_ in ('stamp', 'stamp_small'):
        d = .5 if type_ == 'stamp' else .25
        return (sweep(200, 70, d) * np.exp(-t_(d) * 20) + lp(noise(d), 1800) * np.exp(-t_(d) * 40)) * (1 if type_ == 'stamp' else .7)
    if type_ in ('tick', 'tick_low'):
        d = .06; f = 3200 if type_ == 'tick' else 1200
        return np.sin(2 * np.pi * f * t_(d)) * np.exp(-t_(d) * 90)
    if type_ in ('ding', 'check', 'notify', 'positive', 'warm_chime'):
        notes = {'ding': [88], 'check': [84, 91], 'notify': [86, 93], 'positive': [72, 76, 79, 84], 'warm_chime': [72, 79, 84, 88]}[type_]
        d = 1.4; out = np.zeros(int(d * SR))
        for i, m in enumerate(notes):
            o = int(i * .07 * SR); tt = t_(d - i * .07)
            tone = (np.sin(2 * np.pi * mtof(m) * tt) + .3 * np.sin(2 * np.pi * mtof(m) * 2.01 * tt)) * np.exp(-tt * 3.5)
            out[o:o + len(tone)] += tone * .5
        return out
    if type_ in ('sparkle', 'shine', 'dream'):
        d = 1.6 if type_ != 'dream' else 2.4; out = np.zeros(int(d * SR))
        scale = [84, 86, 88, 91, 93, 96, 98]
        for i in range(10 if type_ != 'dream' else 7):
            m = scale[(i * 3) % len(scale)] - (12 if type_ == 'dream' else 0); o = int(i * (.08 if type_ != 'dream' else .2) * SR)
            tt = t_(.8); tone = np.sin(2 * np.pi * mtof(m) * tt) * np.exp(-tt * 6) * .3
            out[o:o + len(tone)] += tone[:len(out) - o]
        return out
    if type_ in ('riser', 'riser_short', 'tension'):
        d = {'riser': 1.6, 'riser_short': .8, 'tension': 1.5}[type_]; k = np.linspace(0, 1, int(d * SR))
        out = sweep(200, 1600 if type_ != 'tension' else 300, d) * .25 + bp(noise(d), 800, 6000) * .5
        if type_ == 'tension': out = sweep(70, 90, d) * .6 + np.sin(2 * np.pi * 73.5 * t_(d)) * .4
        return out * k ** 2
    if type_ in ('cash', 'cash_out'):
        d = .9; out = np.zeros(int(d * SR))
        for i in range(6):
            o = int(i * .07 * SR); tt = t_(.25)
            tone = sum(np.sin(2 * np.pi * f * tt) for f in (2800 + i * 120, 4100, 5300)) * np.exp(-tt * 25) * .25
            out[o:o + len(tone)] += tone
        if type_ == 'cash_out': out += sweep(500, 150, d) * np.exp(-t_(d) * 3) * .35
        return out
    if type_ in ('sad_down', 'neg_buzz', 'buzz'):
        d = {'sad_down': 1.0, 'neg_buzz': .45, 'buzz': .18}[type_]
        if type_ == 'sad_down':
            out = np.zeros(int(d * SR))
            for i, m in enumerate([67, 66, 65, 62]):
                o = int(i * .2 * SR); tt = t_(.35); out[o:o + len(tt)] += lp(np.sign(np.sin(2 * np.pi * mtof(m - 12) * tt)), 1800) * np.exp(-tt * 5) * .3
            return out
        return lp(np.sign(np.sin(2 * np.pi * 140 * t_(d))), 2500) * env(d, .005, .05) * .35
    if type_ == 'flip':
        d = .8; out = np.zeros(int(d * SR))
        for i in range(10):
            o = int(i * .07 * SR); b = hp(noise(.05), 1500) * np.exp(-t_(.05) * 70); out[o:o + len(b)] += b * .5
        return out
    if type_ in ('paper', 'paper_small'):
        d = .5 if type_ == 'paper' else .2; n = bp(noise(d), 1500, 7000)
        return n * env(d, .02, d * .6) * .6
    if type_ == 'sizzle':
        d = 1.2; return hp(noise(d), 4000) * env(d, .1, .6) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t_(d))) * .35
    if type_ == 'thunder':
        d = 2.5; return lp(noise(d), 300, 4) * env(d, .05, 1.6) * 2.5
    if type_ == 'rain':
        d = dur or 3; return (bp(noise(d), 1500, 9000) * .25 + lp(noise(d), 600) * .2) * env(d, .5, .8)
    if type_ == 'birds':
        d = 1.4; out = np.zeros(int(d * SR))
        for i in range(5):
            o = int((.1 + i * .22) * SR); tt = t_(.12); f = 3200 + 900 * np.sin(np.pi * tt / .12)
            out[o:o + len(tt)] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / .12) * .2
        return out
    if type_ == 'draw':
        d = dur or 1; return bp(noise(d), 2000, 6000) * .12 * env(d, .05, .2)
    if type_ == 'heartbeat':
        d = dur or 10; out = np.zeros(int(d * SR)); per = .95
        for k in np.arange(0, d - .4, per):
            for off, g in ((0, 1), (.22, .7)):
                o = int((k + off) * SR); tt = t_(.25); b = np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 18) * g
                out[o:o + len(b)] += b[:len(out) - o]
        return lp(out, 200) * env(d, 1.0, 1.5) * 1.3
    if type_ == 'pen':
        d = .8; return bp(noise(d), 2500, 6000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 6 * t_(d)))) * env(d, .02, .2) * .3
    if type_ == 'chain':
        d = 1.0; out = np.zeros(int(d * SR))
        for i in range(7):
            o = int(i * .09 * SR); tt = t_(.2); out[o:o + len(tt)] += sum(np.sin(2 * np.pi * f * tt) for f in (1900 + 300 * (i % 3), 3300, 4700)) * np.exp(-tt * 30) * .2
        return out + lp(noise(d), 400) * env(d, .01, .5) * .4
    if type_ == 'crowd_cheer':
        d = 1.6; return bp(noise(d), 500, 3500) * env(d, .3, .8) * .4
    if type_ == 'scratch':
        d = .5; k = t_(d); f = 300 + 900 * np.abs(np.sin(2 * np.pi * 3 * k))
        return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) + noise(d) * .4, 3000) * env(d, .01, .1) * .4
    if type_ == 'alarm':
        d = .9; f = np.where((t_(d) * 6).astype(int) % 2 == 0, 880, 660)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .01, .2) * .22
    if type_ == 'car_pass':
        d = 1.2; k = np.linspace(0, 1, int(d * SR)); f = 90 + 40 * np.exp(-((k - .35) ** 2) / .02)
        return (lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 600) * .3 + lp(noise(d), 1200) * .3) * np.exp(-((k - .35) ** 2) / .05)
    if type_ == 'send':
        d = .35; return sweep(600, 2400, d) * env(d, .01, .2) * .35
    raise ValueError(type_)

# ---------------- MUSIC (original) ----------------
BPM = 100; beat = 60 / BPM; bar = 4 * beat
sc = {s['id']: (s['start'], s['end']) for s in T['scenes']}
t = np.arange(N) / SR
def gate(a, b, fade=.6):
    g = np.clip((t - a + fade) / fade, 0, 1) * np.clip((b - t + fade) / fade, 0, 1); return g
CH = {  # chord progressions (MIDI roots + triads) per section
    'tense': [(57, 'm'), (53, 'M'), (55, 'M'), (52, 'm')],
    'warm':  [(60, 'M'), (55, 'M'), (57, 'm'), (53, 'M')],
    'sad':   [(57, 'm'), (53, 'M'), (48, 'M'), (55, 'M')],
    'glam':  [(57, 'm'), (57, 'm'), (53, 'M'), (55, 'M')],
    'hope':  [(53, 'M'), (55, 'M'), (57, 'm'), (60, 'M')],
}
def chord_at(prog, x):
    r, q = CH[prog][int(x // bar) % 4]; return [r, r + (3 if q == 'm' else 4), r + 7]
SEC = [('s1', 'tense'), ('s2', 'warm'), ('s3', 'sad'), ('s4', 'glam'), ('s5', 'hope'), ('s6', 'hope')]
music = np.zeros(N)
def add_layer(fn, prog, a, b, gain):
    i0, i1 = max(0, int((a - .8) * SR)), min(N, int((b + .8) * SR))
    seg = fn(prog, t[i0:i1]); music[i0:i1] += seg * gate(a, b)[i0:i1] * gain
def pad(prog, tt):
    out = np.zeros_like(tt)
    nb = np.floor(tt / bar)
    for ni in range(3):
        f = np.array([mtof(chord_at(prog, x)[ni]) for x in nb * bar + 1e-3])
        for det in (-0.08, 0.08):
            ph = 2 * np.pi * np.cumsum(f * 2 ** (det / 12)) / SR
            out += (2 * ((ph / (2 * np.pi)) % 1) - 1) * .12
    return lp(out, 1400) * (0.85 + 0.15 * np.sin(2 * np.pi * tt / 4))
def bass(prog, tt):
    nb = np.floor(tt / bar); f = np.array([mtof(chord_at(prog, x)[0] - 24) for x in nb * bar + 1e-3])
    e8 = np.exp(-((tt % (beat / 2)) * 6)) if prog in ('tense', 'glam') else np.exp(-((tt % beat) * 2.5))
    return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * e8 * .45
def pluck(prog, tt):
    step = beat / 2; idx = np.floor(tt / step).astype(int); ph = tt % step
    pattern = [0, 1, 2, 1, 0, 2, 1, 2]
    f = np.array([mtof(chord_at(prog, i * step + 1e-3)[pattern[i % 8]] + 12) for i in idx])
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + .25 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.exp(-ph * 9) * .22
def piano(prog, tt):
    step = beat; idx = np.floor(tt / step).astype(int); ph = tt % step
    f = np.array([mtof(chord_at(prog, i * step + 1e-3)[[2, 1, 0, 1][i % 4]] + 12) for i in idx])
    x = np.cumsum(f) / SR
    return (np.sin(2 * np.pi * x) + .4 * np.sin(4 * np.pi * x) + .15 * np.sin(6 * np.pi * x)) * np.exp(-ph * 3) * .2
def drums(kind):
    def f(prog, tt):
        out = np.zeros_like(tt); pb = tt % beat; pq = tt % (beat / 2)
        kick = np.sin(2 * np.pi * (45 + 90 * np.exp(-pb * 30)) * pb) * np.exp(-pb * 9)
        if kind == 'four': out += kick * .7
        if kind == 'trap':
            out += kick * .8 * ((np.floor(tt / beat) % 2) == 0)
            sn_ph = (tt - beat) % (2 * beat); out += hp(rng.standard_normal(len(tt)), 1500) * np.exp(-sn_ph * 22) * .35
        hat = hp(rng.standard_normal(len(tt)), 7000) * np.exp(-pq * 60) * (.10 if kind != 'pulse' else .06)
        return out + hat
    return f
# arrange
a, b = sc['s1']; add_layer(pad, 'tense', a - .3, b, .55); add_layer(bass, 'tense', a + .2, b, .5); add_layer(drums('pulse'), 'tense', a, b, 1)
a, b = sc['s2']; add_layer(pad, 'warm', a, b, .45); add_layer(pluck, 'warm', a, b, .8); add_layer(bass, 'warm', a, b, .35); add_layer(drums('four'), 'warm', a + bar, b, .55)
a, b = sc['s3']; add_layer(pad, 'sad', a, b, .55); add_layer(piano, 'sad', a, b, .8)
a, b = sc['s4']; l16 = T['lines']['l16']
add_layer(pad, 'glam', a, l16['start'] - .15, .4); add_layer(bass, 'glam', a, l16['start'] - .15, .55); add_layer(drums('trap'), 'glam', a, l16['start'] - .15, .9)
add_layer(pad, 'sad', l16['end'], b, .5); add_layer(bass, 'tense', T['lines']['l17']['start'], b, .35)
a, b = sc['s5']; add_layer(pad, 'hope', a, b, .5); add_layer(pluck, 'hope', a, b, .8); add_layer(bass, 'hope', a, b, .4); add_layer(drums('four'), 'hope', T['lines']['l20']['start'], b, .6)
a, b = sc['s6']; add_layer(pad, 'hope', a, b, .5); add_layer(pluck, 'hope', a, b - 2.5, .6); add_layer(piano, 'hope', a, b, .5); add_layer(bass, 'hope', a, b - 2.5, .35)
music = lp(music, 9000)
fade_end = np.clip((DUR - t) / 1.6, 0, 1); music *= fade_end

# ---------------- VO ----------------
vo = np.zeros(N)
def load(path):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'])
    return np.frombuffer(raw, np.float32).astype(np.float64)
for v in T.get('vo', []):
    x = load(P + v['file']); o = int(v['start'] * SR); vo[o:o + len(x)] += x[:N - o]
has_vo = np.abs(vo).max() > 0

# speech activity (real VO or estimated line windows) -> ducking
act = np.zeros(N)
if has_vo:
    e = np.sqrt(np.maximum(lp(vo ** 2, 15), 0)); act = np.clip(e / (e.max() * .25 + 1e-9), 0, 1)
else:
    for l in T['lines'].values(): act[int(l['start'] * SR):int(l['end'] * SR)] = 1
act = lp(act, 6)
duck = 1 - .55 * np.clip(act, 0, 1)  # -7 dB under speech

# ---------------- SFX placement ----------------
fxbus = np.zeros(N)
for c in CUES:
    try: x = sfx(c['type'], c.get('dur'))
    except Exception as ex: print('sfx fail', c, ex); continue
    o = int(max(0, c['t']) * SR); n = min(len(x), N - o)
    if n > 0: fxbus[o:o + n] += x[:n] * c['g']

mix_m = music * .32 * duck + fxbus * .42 * (1 - .3 * act) + vo * 1.0
# stereo widen music a little
L = mix_m + music * .03 * np.sin(2 * np.pi * .1 * t); R = mix_m - music * .03 * np.sin(2 * np.pi * .1 * t)
st = np.stack([L, R], 1)
# master: soft clip + normalize to -1 dBFS peak
st = np.tanh(st * 1.2) / np.tanh(1.2)
st = st / np.abs(st).max() * .89
# env for puppet (per 30fps frame) if real VO
if has_vo:
    fr = int(DUR * 30); envf = [float(np.sqrt(np.mean(vo[int(i / 30 * SR):int((i + 1) / 30 * SR)] ** 2) + 1e-12)) for i in range(fr)]
    mx = max(envf) or 1; json.dump([round(min(1, v / (mx * .6)), 3) for v in envf], open(P + 'work/env.json', 'w'))
import wave
with wave.open(P + 'work/mix.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes())
# stems for the editor
for name, sig in (('music', music * .32), ('sfx', fxbus * .42)):
    s2 = sig / (np.abs(sig).max() + 1e-9) * .89
    with wave.open(P + f'work/stem_{name}.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s2 * 32767).astype('<i2').tobytes())
print('mix ok', DUR, 'vo' if has_vo else 'no-vo', len(CUES), 'cues')
