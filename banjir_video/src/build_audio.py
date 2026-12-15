"""Build the timeline + full soundtrack for the BANG TAF flood-safety reel.

Inputs : audio/vo_altaf_ai_95_v4_emotive_raw.mp3  (ElevenLabs eleven_v4 + emotion tags, voice "Altaf Ai 95")
         audio/vo_words_v4_emotive_raw.json       (ElevenLabs word timestamps)
         (previous flat take: VO_RAW=vo_altaf_ai_95_raw.mp3 VO_WORDS=vo_words_raw.json)
Outputs: build/timeline.js   (window.TL: scene + word + subtitle timing for the film)
         build/subtitles.srt
         build/vo_timeline.wav (voice only, placed on the final timeline)
         build/mix.wav         (voice + music + SFX, mastered -14 LUFS / -1 dBTP)

Everything (music, rain, whooshes, alarms, impacts) is synthesised here, so the
soundtrack is copyright-free.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
AUD, BUILD = ROOT / "audio", ROOT / "build"
BUILD.mkdir(exist_ok=True)
SR = 48000
RNG = np.random.default_rng(7)
import os
LEAD, GAPS, TAIL = 0.35, [0.7, 0.75, 0.8, 0.8, 0.8, 1.0], 2.7

# ---------------------------------------------------------------- voice
raw = AUD / os.environ.get("VO_RAW", "vo_altaf_ai_95_v4_emotive_raw.mp3")
words_raw = json.load(open(AUD / os.environ.get("VO_WORDS", "vo_words_v4_emotive_raw.json")))
# drop audio tags / lone punctuation that some models return as tokens
words_raw = [w for w in words_raw if not w[0].startswith("[") and any(ch.isalpha() for ch in w[0])]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(raw)],
                           capture_output=True, text=True).stdout)
# pace: slow slightly (x0.94) when there is room, never past 59.4 s total
fixed = LEAD + sum(GAPS) + TAIL
TEMPO = float(os.environ.get("VO_TEMPO", 0)) or min(1.06, max(0.94, (words_raw[-1][2] + 0.1) / (59.4 - fixed)))
print(f"VO {raw.name}: {dur:.2f}s, tempo x{TEMPO:.3f}")
tempo_wav = BUILD / "vo_tempo.wav"
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
    f"atempo={TEMPO},highpass=f=75,equalizer=f=3200:t=q:w=1.2:g=2.5,"
    "equalizer=f=250:t=q:w=1:g=-1.5,"
    "acompressor=threshold=-21dB:ratio=2.6:attack=6:release=90:makeup=2",
    "-ar", str(SR), "-ac", "1", str(tempo_wav)], check=True)


def read_wav(p):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1",
                          "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.float32).copy()


def write_wav(p, x, ch=1):
    x = np.asarray(x, dtype=np.float32)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", str(ch),
                    "-i", "-", "-c:a", "pcm_s24le", str(p)], input=x.tobytes(), check=True)


vo = read_wav(tempo_wav)

# segment boundaries in the ORIGINAL VO: cut in the middle of the pause before each section's first word
STARTERS = ["pertama", "kedua", "ketiga", "keempat", "kelima", "ingat"]
BOUNDS = [0.0]
for kw in STARTERS:
    i = next(j for j, w in enumerate(words_raw) if w[0].lower().strip(",.!?…") == kw and words_raw[j][1] > BOUNDS[-1])
    BOUNDS.append(round((words_raw[i - 1][2] + words_raw[i][1]) / 2, 3))
BOUNDS.append(words_raw[-1][2] + 0.12)  # slicing clamps to the audio length
SEG_NAMES = ["hook", "tip1", "tip2", "tip3", "tip4", "tip5", "close"]

segs, t = [], LEAD
for k in range(7):
    a, b = BOUNDS[k] / TEMPO, BOUNDS[k + 1] / TEMPO
    segs.append(dict(name=SEG_NAMES[k], src0=a, src1=b, start=t, end=t + (b - a)))
    t += (b - a) + (GAPS[k] if k < 6 else 0)
T = round(segs[-1]["end"] + TAIL, 3)
assert T <= 60.0, T

vo_tl = np.zeros(int(T * SR) + 1, dtype=np.float32)
fade = int(0.008 * SR)
for s in segs:
    i0, i1 = int(s["src0"] * SR), min(len(vo), int(s["src1"] * SR))
    clip = vo[i0:i1].copy()
    clip[:fade] *= np.linspace(0, 1, fade)
    clip[-fade:] *= np.linspace(1, 0, fade)
    o = int(s["start"] * SR)
    vo_tl[o:o + len(clip)] += clip


def map_time(x):
    """original VO time -> final timeline time"""
    xs = x / TEMPO
    for s in segs:
        if s["src0"] - 1e-6 <= xs <= s["src1"] + 1e-6:
            return round(s["start"] + xs - s["src0"], 3)
    raise ValueError(x)


words = [dict(w=w, s=map_time(a), e=map_time(b)) for w, a, b in words_raw]
for w in words:
    w["seg"] = next(i for i, s in enumerate(segs) if s["start"] - 0.01 <= w["s"] <= s["end"] + 0.01)

# scenes: each tip scene starts a beat before its narration (whip transition lands there)
scenes = []
for k, s in enumerate(segs):
    start = 0.0 if k == 0 else round(s["start"] - 0.28, 3)
    scenes.append(dict(name=s["name"], start=start, vo0=round(s["start"], 3), vo1=round(s["end"], 3)))
for k in range(7):
    scenes[k]["end"] = scenes[k + 1]["start"] if k < 6 else T

# ---------------------------------------------------------------- subtitles
MAXC = 34  # two lines of ~17 characters at subtitle size


def txt(ws):
    return " ".join(x["w"] for x in ws)


# 1) clauses: split at sentence ends and commas
clauses, cur = [], []
for w in words:
    if cur and w["seg"] != cur[-1]["seg"]:
        clauses.append(cur)
        cur = []
    cur.append(w)
    if w["w"][-1] in ".!?,":
        clauses.append(cur)
        cur = []
if cur:
    clauses.append(cur)
# 2) merge a short clause into the next one of the same segment when it fits
merged = []
for c in clauses:
    if merged and (merged[-1][-1]["w"][-1] not in ".!?" or merged[-1][-1]["w"].endswith("...")) \
            and merged[-1][-1]["seg"] == c[0]["seg"] \
            and len(txt(merged[-1] + c)) <= MAXC and (len(txt(merged[-1])) < 12 or len(txt(c)) < 12):
        merged[-1] = merged[-1] + c
    else:
        merged.append(c)
# 3) split long clauses into balanced parts (no orphan single words)
chunks = []
for c in merged:
    n = -(-len(txt(c)) // MAXC)
    if n <= 1:
        chunks.append(c)
        continue
    best = None
    for k in range(2, len(c) - 1):
        if c[k - 1]["w"].lower() in ("pusat", "jalan") and c[k]["w"].lower().strip(",.!?") in ("servis", "lain", "banjir"):
            continue  # keep word pairs together
        a, b = c[:k], c[k:]
        sc = max(len(txt(a)), len(txt(b)))
        if best is None or sc < best[0]:
            best = (sc, a, b)
    chunks += [best[1], best[2]]
subs = []
for j, c in enumerate(chunks):
    s0 = c[0]["s"]
    nxt = chunks[j + 1][0]["s"] if j + 1 < len(chunks) else T
    e0 = min(nxt - 0.08, c[-1]["e"] + 0.45)
    subs.append(dict(s=round(s0 - 0.05, 3), e=round(e0, 3), words=[(x["w"], x["s"], x["e"]) for x in c]))


def srt_t(x):
    ms = int(round(x * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap2(text, maxl=22):
    """split into at most 2 balanced lines"""
    ws = text.split()
    if len(text) <= maxl or len(ws) == 1:
        return text
    best = None
    for k in range(1, len(ws)):
        a, b = " ".join(ws[:k]), " ".join(ws[k:])
        sc = max(len(a), len(b))
        if best is None or sc < best[0]:
            best = (sc, a + "\n" + b)
    return best[1]


with open(BUILD / "subtitles.srt", "w", encoding="utf-8") as f:
    for j, sb in enumerate(subs, 1):
        txt = " ".join(w for w, _, _ in sb["words"])
        f.write(f"{j}\n{srt_t(max(0, sb['s']))} --> {srt_t(sb['e'])}\n{wrap2(txt)}\n\n")

W = {w["w"].lower().strip(",.!?"): w for w in words}  # last occurrence wins; use list lookups below


def wt(word, n=1, after=0.0):
    """time of the n-th occurrence of word (after time `after`)"""
    c = 0
    word = word.strip(",.!?")
    for w in words:
        if w["w"].lower().strip(",.!?") == word and w["s"] >= after:
            c += 1
            if c == n:
                return w["s"]
    raise KeyError(word)


cues = {
    "hook_title": 0.12,
    "hook_presenter": wt("kalau"),
    "t1_gauge": wt("redah", 1, scenes[1]["vo0"]),
    "t1_q": wt("kedalamannya."),
    "t2_current": wt("deras,"),
    "t2_risk": wt("risiko."),
    "t2_route": wt("cari"),
    "t3_engine": wt("enjin", 1, scenes[3]["vo0"]),
    "t3_mati": wt("mati,"),
    "t3_nostart": wt("start"),
    "t3_damage": wt("kerosakan"),
    "t4_safe": wt("keselamatan"),
    "t4_out": wt("keluar"),
    "t4_trapped": wt("terperangkap,"),
    "t4_999": wt("hubungi"),
    "t5_nostart": wt("jangan", 1, scenes[5]["vo0"]),
    "t5_tow": wt("panggil"),
    "t5_check": wt("pusat"),
    "c_quote1": wt("kereta", 1, scenes[6]["vo0"]),
    "c_quote2": wt("nyawa"),
    "c_bangtaf": wt("saya"),
    "c_save": wt("save"),
    "c_share": wt("share"),
}

TL = dict(T=T, fps=30, scenes=scenes, words=words, subs=subs, cues=cues)
(BUILD / "timeline.js").write_text("window.TL = " + json.dumps(TL, indent=1) + ";\n")
json.dump(TL, open(BUILD / "timeline.json", "w"), indent=1)
write_wav(BUILD / "vo_timeline.wav", vo_tl)
print(f"T = {T:.2f}s  scenes:", [(s['name'], round(s['start'], 2)) for s in scenes])

# ---------------------------------------------------------------- synthesis helpers
N = len(vo_tl)
tt = np.arange(N) / SR


def env_ad(n, a, d):
    e = np.ones(n)
    na, nd = int(a * SR), int(d * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nd:
        e[-nd:] *= np.linspace(1, 0, nd) ** 2
    return e


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    # vectorised via lfilter-like cumulative trick is overkill; scipy if present
    try:
        from scipy.signal import lfilter
        return lfilter([1 - a], [1, -a], x)
    except ImportError:
        for i, v in enumerate(x):
            acc = (1 - a) * v + a * acc
            y[i] = acc
        return y


from scipy.signal import butter, sosfilt  # noqa: E402


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def place(buf, x, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    buf[i:j] += gain * x[: j - i]


def stereoize(m, width=0.0, seed=0):
    return np.stack([m, m], 1)


# ---------------------------------------------------------------- SFX
sfx = np.zeros(N)
amb = np.zeros(N)

# rain ambience: pink-ish noise + sparse droplets; louder in the outdoor scenes
white = RNG.standard_normal(N)
rain = bp(white, 600, 9000) * 0.5 + lp(white, 500) * 0.35
drops = np.zeros(N)
idx = RNG.integers(0, N, int(T * 90))
drops[idx] = RNG.uniform(0.3, 1.0, len(idx))
drops = hp(drops, 2500)
rain = rain + drops * 0.6
lvl = np.full(N, 0.10)
sc = {s["name"]: s for s in scenes}


def seglvl(name, v, ramp=0.25):
    s = sc[name]
    i0, i1 = int(s["start"] * SR), int(s["end"] * SR)
    lvl[i0:i1] = v


seglvl("hook", 0.30)
seglvl("tip1", 0.16)
seglvl("tip2", 0.15)
seglvl("tip3", 0.05)
seglvl("tip4", 0.18)
seglvl("tip5", 0.07)
seglvl("close", 0.03)
lvl = lp(lvl, 3)  # smooth the level changes
amb += rain * lvl

# rushing water for tip 2
s2 = sc["tip2"]
n2 = int((s2["end"] - s2["start"]) * SR)
rush = lp(bp(RNG.standard_normal(n2), 120, 2200), 1800) * env_ad(n2, 0.4, 0.6)
mod = 0.75 + 0.25 * np.sin(2 * np.pi * 0.7 * np.arange(n2) / SR)
place(amb, rush * mod, s2["start"], 0.55)

# thunder at the very start (and a softer roll in tip 4)


def thunder(dur, seed):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    x = lp(r.standard_normal(n), 160) * 3.0 + lp(r.standard_normal(n), 900) * 0.6
    e = np.exp(-np.arange(n) / SR / (dur * 0.35))
    crack = np.zeros(n)
    nc = int(0.12 * SR)
    crack[:nc] = hp(r.standard_normal(nc), 1500) * np.exp(-np.arange(nc) / SR / 0.03)
    return (x * e + crack * 0.8) * env_ad(n, 0.005, 0.4)


place(sfx, thunder(3.2, 1), 0.0, 0.55)
place(sfx, thunder(2.6, 2), sc["tip4"]["vo0"] + 0.75, 0.16)  # rolls in after "Keempat"


def whoosh(dur=0.5, f0=300, f1=4000):
    n = int(dur * SR)
    x = RNG.standard_normal(n)
    # sweep a band through the noise in 8 blocks
    out = np.zeros(n)
    nb = 12
    for b in range(nb):
        a0, a1 = b * n // nb, (b + 1) * n // nb
        fc = f0 * (f1 / f0) ** (b / (nb - 1))
        out[a0:a1] = bp(x, fc * 0.6, min(fc * 1.6, SR / 2 - 100))[a0:a1]
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return out * e


def impact(dur=1.2, pitch=55):
    n = int(dur * SR)
    tt_ = np.arange(n) / SR
    f = pitch * (1 + 1.5 * np.exp(-tt_ / 0.04))
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt_ / 0.35)
    click = hp(RNG.standard_normal(n), 1200) * np.exp(-tt_ / 0.015) * 0.5
    body = lp(RNG.standard_normal(n), 400) * np.exp(-tt_ / 0.12) * 0.6
    return np.tanh((sub * 1.2 + click + body) * 1.4)


def alarm(beeps=3, f_hi=1046, f_lo=784, on=0.16, gap=0.07):
    out = []
    for b in range(beeps):
        for f in (f_hi, f_lo):
            n = int(on * SR)
            tt_ = np.arange(n) / SR
            tone = np.sign(np.sin(2 * np.pi * f * tt_)) * 0.35 + np.sin(2 * np.pi * f * tt_) * 0.65
            out.append(lp(tone, 4000) * env_ad(n, 0.004, 0.03))
            out.append(np.zeros(int(gap * SR)))
    return np.concatenate(out)


def bell(f=1318.5, dur=1.0):
    n = int(dur * SR)
    tt_ = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * tt_) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt_) * np.exp(-tt_ / 0.15)
         + 0.25 * np.sin(2 * np.pi * f * 5.4 * tt_) * np.exp(-tt_ / 0.06))
    return x * np.exp(-tt_ / 0.35) * env_ad(n, 0.002, 0.05)


def pop(f0=900, f1=300, dur=0.12):
    n = int(dur * SR)
    tt_ = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (tt_ / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt_ / 0.04)


def dtmf9(dur=0.13):
    n = int(dur * SR)
    tt_ = np.arange(n) / SR
    return (np.sin(2 * np.pi * 852 * tt_) + np.sin(2 * np.pi * 1477 * tt_)) * 0.5 * env_ad(n, 0.003, 0.01)


def tick():
    n = int(0.05 * SR)
    return hp(RNG.standard_normal(n), 3000) * np.exp(-np.arange(n) / SR / 0.008)


cu = cues
# hook
place(sfx, impact(1.4, 48), cu["hook_title"], 0.55)
place(sfx, alarm(2), cu["hook_title"] + 0.15, 0.10)
place(sfx, pop(700, 1100, 0.14), cu["hook_presenter"], 0.25)
# scene transitions: whoosh peaking on the cut, impact under the headline
for s in scenes[1:]:
    w = whoosh(0.55)
    place(sfx, w, s["start"] - 0.30, 0.35)
    place(sfx, impact(0.9, 60), s["start"] - 0.02, 0.22)  # on the cut, clear of the first word
# tip specifics
place(sfx, pop(500, 900), cu["t1_gauge"], 0.20)
place(sfx, pop(900, 500), cu["t1_q"], 0.25)
place(sfx, whoosh(0.4, 200, 2000), cu["t2_current"] - 0.2, 0.25)
place(sfx, bell(1568, 0.8), cu["t2_route"], 0.16)
place(sfx, alarm(3, 988, 740), cu["t3_mati"], 0.13)
place(sfx, impact(1.6, 42), cu["t3_nostart"], 0.55)
place(sfx, impact(1.0, 50), cu["t3_damage"] - 0.05, 0.16)
place(sfx, pop(600, 1200), cu["t4_out"], 0.2)
for k in range(3):
    place(sfx, dtmf9(), cu["t4_999"] + 0.05 + k * 0.2, 0.16)
place(sfx, bell(1318, 1.0), cu["t4_999"] + 0.7, 0.14)
place(sfx, pop(400, 800), cu["t5_nostart"], 0.2)
for k in range(4):
    place(sfx, tick(), cu["t5_check"] + 0.15 + k * 0.32, 0.35)
    place(sfx, bell(1760 + k * 120, 0.4), cu["t5_check"] + 0.15 + k * 0.32, 0.06)
place(sfx, impact(1.2, 45), cu["c_quote1"], 0.35)
place(sfx, impact(1.4, 40), cu["c_quote2"], 0.45)
place(sfx, bell(1046, 1.4), cu["c_bangtaf"], 0.18)
place(sfx, pop(700, 1300), cu["c_save"] + 0.32, 0.12)
place(sfx, pop(800, 1500), cu["c_share"] + 0.3, 0.12)

# ---------------------------------------------------------------- music
BPM = 96
beat = 60 / BPM
mus = np.zeros(N)
# D minor cinematic loop: Dm - Bb - F - C (one chord per bar)
chords = [[146.83, 174.61, 220.0], [116.54, 146.83, 174.61], [174.61, 220.0, 261.63], [130.81, 164.81, 196.0]]
roots = [73.42, 58.27, 87.31, 65.41]
bar = 4 * beat
nbars = int(T / bar) + 2
intensity = np.interp(tt, [0, sc["tip1"]["start"], sc["tip3"]["start"], sc["tip3"]["end"],
                           sc["close"]["start"], T - 2, T], [0.7, 0.8, 1.0, 0.85, 0.9, 0.8, 0.0])
for b in range(nbars):
    t0 = b * bar
    ch, rt = chords[b % 4], roots[b % 4]
    n = int(bar * SR)
    tb = np.arange(n) / SR
    # pad: detuned saws, low-passed
    pad = np.zeros(n)
    for f in ch:
        for det in (-0.12, 0.12):
            ph = (f * (1 + det / 100)) * tb
            pad += 2 * (ph - np.floor(ph + 0.5))
    pad = lp(pad, 1100) * env_ad(n, 0.25, 0.3) * 0.06
    place(mus, pad, t0)
    # pulsing bass on 8ths
    for e in range(8):
        n8 = int(beat / 2 * SR)
        t8 = np.arange(n8) / SR
        bs = np.sin(2 * np.pi * rt * t8) + 0.3 * np.sin(2 * np.pi * rt * 2 * t8)
        place(mus, bs * np.exp(-t8 / 0.16) * 0.16, t0 + e * beat / 2)
    # kick on 1 and 3, soft tick hats on offbeats
    for k in (0, 2):
        nk = int(0.4 * SR)
        tk = np.arange(nk) / SR
        fk = 50 * (1 + 2.5 * np.exp(-tk / 0.03))
        place(mus, np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / 0.18) * 0.35, t0 + k * beat)
    for e in range(4):
        nh = int(0.06 * SR)
        place(mus, hp(RNG.standard_normal(nh), 7000) * np.exp(-np.arange(nh) / SR / 0.012) * 0.05,
              t0 + e * beat + beat / 2)
mus = mus * intensity

# duck music under the voice (sidechain from VO envelope)
venv = lp(np.abs(vo_tl), 6)
venv = venv / (venv.max() + 1e-9)
duck = 1 - 0.55 * np.clip(venv * 4, 0, 1)
mus *= duck
amb *= 1 - 0.6 * np.clip(venv * 4, 0, 1)

# ---------------------------------------------------------------- mix + master


def db(x):
    return 10 ** (x / 20)


L = vo_tl * db(0) + mus * db(-9) + sfx * db(-4) + amb * db(-8)
R_ = vo_tl * db(0) + mus * db(-9) + sfx * db(-4) + amb * db(-8)
# light stereo: decorrelate ambience + pad a little
amb2 = np.roll(amb, int(0.011 * SR))
R_ = R_ - amb * db(-8) + amb2 * db(-8)
st = np.stack([L, R_], 1).astype(np.float32)
st /= max(1e-9, np.abs(st).max()) / 0.7
pre = BUILD / "mix_premaster.wav"
write_wav(pre, st.reshape(-1), ch=2)

# two-pass loudnorm to -14 LUFS / -1 dBTP
meas = subprocess.run(["ffmpeg", "-v", "info", "-i", str(pre), "-af",
                       "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                      capture_output=True, text=True).stderr
js = json.loads(meas[meas.rfind("{"):meas.rfind("}") + 1])
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(pre), "-af",
                f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
                f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,"
                "alimiter=limit=0.89:level=false",
                "-ar", str(SR), "-c:a", "pcm_s24le", str(BUILD / "mix.wav")], check=True)
print("mix written", BUILD / "mix.wav")
