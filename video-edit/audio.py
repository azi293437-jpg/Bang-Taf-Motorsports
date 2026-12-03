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
# music: the client's song (dl_song/song.mp3).  Verse 1 under the interview (ducked),
# then a cut into the chorus for the photo + end card, so that "Bangtaf, Bangtaf" lands as the
# logo appears and "Confirm lulus" lands with the CONFIRM LULUS banner.
song = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", S + "/dl_song/song.mp3", "-ac", "2", "-ar", str(SR),
                     "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
T_PH = tl["photo"][0]; n_ph = int(round(T_PH * SR))
SONG_A = 0.0          # verse start ("Dulu aku ragu layak ke tak...")
SONG_B = 84.50        # chorus section start, placed at the photo beat
m = np.zeros((N, 2), np.float32)
xf = int(0.35 * SR)
partA = song[int(SONG_A * SR): int(SONG_A * SR) + n_ph + xf].copy()
partB = song[int(SONG_B * SR): int(SONG_B * SR) + (N - n_ph)].copy()
partA[-xf:] *= np.linspace(1, 0, xf)[:, None]
m[:len(partA)] += partA[:N]
fin = int(0.05 * SR); partB[:fin] *= np.linspace(0, 1, fin)[:, None]
m[n_ph:n_ph + len(partB)] += partB
# gain: song RMS made relative to voice RMS (0.1): -17 dB under speech, -4 dB on photo/end card
srms = np.sqrt(np.mean(song[int(30 * SR):int(90 * SR)] ** 2))
under, open_ = 0.1 * 10 ** (-14 / 20) / srms, 0.1 * 10 ** (1 / 20) / srms
g = np.where(speech > 0, under, open_).astype(np.float32)
g[:n_ph] = np.minimum(g[:n_ph], 0.1 * 10 ** (-9 / 20) / srms)   # short gaps between interview clips stay modest
k = int(0.2 * SR); g = np.convolve(np.pad(g, k, mode="edge"), np.ones(k * 2 + 1) / (k * 2 + 1), mode="valid").astype(np.float32)
fo = int(0.9 * SR); env = np.ones(N, np.float32); env[-fo:] = np.linspace(1, 0, fo) ** 1.5
# hook impact SFX at 0 s
import wave as _w
sw = _w.open(S + "/sfx_hook.wav"); sfx = np.frombuffer(sw.readframes(sw.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
mix = np.stack([voice, voice], 1) + m * (g * env)[:, None]
mix[:len(sfx)] += sfx[:N] * 0.12
mix = mix.astype(np.float32)
open(S + "/mix.f32", "wb").write(mix.tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", S + "/mix.f32",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), "-c:a", "pcm_s16le", S + "/mix.wav"], check=True)
print("audio ok", total)
