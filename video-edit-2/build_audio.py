"""Audio: cleaned dialogue + original procedurally-generated music bed (ducked). NO sound effects (client request).

usage: python3 build_audio.py <speech_raw.wav> <workdir>
outputs <workdir>/mix_music.wav (with bed) and <workdir>/mix_voice_only.wav (voice + SFX, for adding
TikTok/IG in-app trending sound instead).
"""
import sys, subprocess, json, numpy as np, wave

SRC, WD = sys.argv[1:3]
SR = 48000
edl = json.load(open("edl.json"))
SPEECH = edl["duration"]; TOTAL = SPEECH + 3.0
N = int(TOTAL * SR)
rng = np.random.default_rng(7)

def write(path, x):
    x = np.clip(x, -1, 1)
    st = np.stack([x, x], 1) if x.ndim == 1 else x
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())

def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); z = 0.0
    for i in range(len(x)): z = (1 - a) * x[i] + a * z; y[i] = z
    return y

# ---------------- music bed: 100 BPM, Am - F - C - G ----------------
BPM = 108; beat = 60 / BPM; bar = 4 * beat
mus = np.zeros((N, 2))
t_all = np.arange(N) / SR
def midi(m): return 440 * 2 ** ((m - 69) / 12)
CHORDS = [(48, [55, 60, 64]), (55, [55, 59, 62]), (57, [57, 60, 64]), (53, [53, 57, 60])]  # C - G - Am - F

def add(buf, start, sig, pan=0.0, gain=1.0):
    i0 = int(start * SR)
    if i0 >= N: return
    sig = sig[: N - i0] * gain
    buf[i0:i0 + len(sig), 0] += sig * (1 - pan) ** .5
    buf[i0:i0 + len(sig), 1] += sig * (1 + pan) ** .5

def env_adsr(n, a, d, s, r):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na); e[na:na + nd] = np.linspace(1, s, nd)[: max(0, min(nd, n - na))]
    e[-nr:] *= np.linspace(1, 0, nr)
    return e

nbars = int(TOTAL / bar) + 1
for b in range(nbars):
    t0 = b * bar
    root, voic = CHORDS[b % 4]
    n = int(bar * SR); tt = np.arange(n) / SR
    # warm pad (detuned soft saws via few harmonics)
    pad = np.zeros(n)
    for m in voic:
        for det in (-0.12, 0.12):
            f = midi(m + 12) * 2 ** (det / 12)
            for h in range(1, 5): pad += np.sin(2 * np.pi * f * h * tt) / h ** 1.6
    pad *= env_adsr(n, 0.35, 0.3, 0.8, 0.35) * 0.018
    add(mus, t0, pad, -0.2); add(mus, t0, pad, 0.2, 0.8)
    # sub bass on beats 1 and 3 (+ an off-beat)
    for bt in (0, 2, 2.5):
        nn = int(beat * 0.9 * SR); tb = np.arange(nn) / SR
        bs = np.sin(2 * np.pi * midi(root - 12) * tb) * np.exp(-tb * 3.5) * 0.16
        add(mus, t0 + bt * beat, bs)
    # pluck arpeggio, 8th notes
    arp = [voic[0] + 12, voic[1] + 12, voic[2] + 12, voic[1] + 24]
    for k in range(8):
        nn = int(0.4 * SR); tp = np.arange(nn) / SR; f = midi(arp[k % 4])
        pl = (np.sin(2 * np.pi * f * tp) + 0.3 * np.sin(4 * np.pi * f * tp)) * np.exp(-tp * 9) * 0.035
        add(mus, t0 + k * beat / 2, pl, 0.35 if k % 2 else -0.35)
    # drums: soft kick 4-on-floor, off-beat hats, clap on 2 & 4
    for bt in range(4):
        nn = int(0.3 * SR); tk = np.arange(nn) / SR
        f = 45 + 80 * np.exp(-tk * 30)
        kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tk * 11) * 0.30
        add(mus, t0 + bt * beat, kick)
        nn = int(0.05 * SR); hat = rng.standard_normal(nn); hat = np.diff(np.r_[0, hat]) * np.exp(-np.arange(nn) / SR * 90) * 0.03
        add(mus, t0 + (bt + 0.5) * beat, hat, 0.25)
        if bt in (1, 3):
            nn = int(0.18 * SR); cl = rng.standard_normal(nn) * np.exp(-np.arange(nn) / SR * 25) * 0.05
            add(mus, t0 + bt * beat, np.diff(np.r_[0, cl]), -0.1)
# intro filter sweep feel: fade music in quickly, swell at end card, fade out
g = np.ones(N)
g[: int(0.25 * SR)] = np.linspace(0, 1, int(0.25 * SR))
fo = int(1.2 * SR); g[-fo:] *= np.linspace(1, 0, fo) ** 1.5
mus *= g[:, None]
write(f"{WD}/music2.wav", mus / (np.abs(mus).max() + 1e-9) * 0.7)

# ---------------- mix with ffmpeg ----------------
voice = ("[0:a]pan=mono|c0=0.5*c0+0.5*c1,highpass=f=85,lowpass=f=14500,"
         "afftdn=nr=14:nf=-42:tn=1,"
         "equalizer=f=220:t=o:w=1.2:g=-2.5,equalizer=f=3200:t=o:w=1.4:g=3,equalizer=f=9000:t=o:w=1.5:g=1.5,"
         "acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=3,"
         f"loudnorm=I=-15:TP=-2:LRA=6,aresample=48000,apad=whole_dur={TOTAL:.3f},"
         "asplit=3[v1][v2][key]")
music_vol = 0.85
fc_music = (voice + ";"
            f"[1:a]volume={music_vol}[mus];"
            "[mus][key]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=400:makeup=1[ducked];"
            "[v1]pan=stereo|c0=c0|c1=c0[vs];[v2]anullsink;"
            "[vs][ducked]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=false[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", f"{WD}/music2.wav",
                "-filter_complex", fc_music, "-map", "[out]", "-t", f"{TOTAL:.3f}", "-ar", "48000",
                f"{WD}/mix2_music.wav"], check=True)
fc_voice = (voice + ";[v2]pan=stereo|c0=c0|c1=c0[vs];[key]anullsink;[v1]anullsink;"
            "[vs]alimiter=limit=0.89:level=false[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc_voice, "-map", "[out]",
                "-t", f"{TOTAL:.3f}", "-ar", "48000", f"{WD}/mix2_voice_only.wav"], check=True)
print("audio done")
