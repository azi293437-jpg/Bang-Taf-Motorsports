import json, sys, subprocess, numpy as np, wave
S = sys.argv[1]; SR = 48000
tl = json.load(open(S + "/timeline.json"))
total = tl["total"]; N = int(round(total * SR))
# full source audio, processed for voice clarity (highpass, denoise, presence, gentle compression)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", S + "/dl_footage/IMG_0985.MOV", "-vn", "-ac", "1", "-ar", str(SR),
    "-af", "highpass=f=85,lowpass=f=12000,afftdn=nf=-30:nr=14:tn=1,equalizer=f=250:t=q:w=1.2:g=-2,"
           "equalizer=f=3200:t=q:w=1.0:g=2.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=3",
    "-f", "f32le", "-"], capture_output=True, check=True).stdout
src = np.frombuffer(raw, np.float32)
voice = np.zeros(N, np.float32); speech = np.zeros(N, np.float32)
fade = int(0.012 * SR)
for a, d, s0, s1 in tl["segments"]:
    o = int(round(a * SR)); n = int(round(d * SR)); i0 = int(round(s0 * SR))
    seg = src[i0:i0 + n].copy()
    ramp = np.linspace(0, 1, fade); seg[:fade] *= ramp; seg[-fade:] *= ramp[::-1]
    voice[o:o + len(seg)] += seg; speech[o:o + len(seg)] = 1
# loudness-match voice via RMS of active parts (final loudnorm done in ffmpeg)
voice /= np.sqrt(np.mean(voice[speech > 0] ** 2)) / 0.1
# music bed with ducking: low under speech, lifted for photo + CTA
w = wave.open(S + "/music.wav"); m = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
m = m[:N] if len(m) >= N else np.pad(m, ((0, N - len(m)), (0, 0)))
g = np.where(speech > 0, 0.16, 0.55).astype(np.float32)
k = int(0.25 * SR); g = np.convolve(np.pad(g, k, mode="edge"), np.ones(k * 2 + 1) / (k * 2 + 1), mode="valid").astype(np.float32)
fo = int(1.2 * SR); env = np.ones(N, np.float32); env[-fo:] = np.linspace(1, 0, fo) ** 1.5
mix = np.stack([voice, voice], 1) + m * (g * env)[:, None] * 0.55
mix = mix.astype(np.float32)
open(S + "/mix.f32", "wb").write(mix.tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", S + "/mix.f32",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), "-c:a", "pcm_s16le", S + "/mix.wav"], check=True)
print("audio ok", total)
