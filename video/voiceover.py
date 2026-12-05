#!/usr/bin/env python3
"""Prepare the recorded voiceover for the video.

1. Splice the re-recorded "tayar spare" fix into the main recording.
2. Drop earlier takes that were recorded again (keep the last take).
3. Shorten long pauses so the pacing suits TikTok.
4. Write vo.wav plus timeline.json (when each caption line starts, in VO time).

All times in LINES / CUTS / SPLICE are seconds in the ORIGINAL main recording.

Usage: python3 voiceover.py <main.m4a> <fix.m4a> <out_dir>
"""
import json
import os
import subprocess
import sys

import numpy as np

SR = 48000

# "tayar spare" in the main take is replaced by the re-recorded clip
SPLICE = dict(orig=(34.80, 35.72), fix=(1.04, 2.24), gain_db=-3.0)

# earlier takes that were recorded again (orig seconds, removed entirely)
CUTS = [
    (21.92, 29.61),  # tayar: first take of "Tekanan angin ikut stiker pintu" + false start
    (51.70, 54.70),  # minyak: false starts "check... check dip-" before the full "check dipstick"
    (75.30, 92.85),  # bateri: first take of the whole bateri section (re-recorded at 93s)
]

# caption lines: (orig start time, text).  *word* = highlighted
LINES = {
    "hook": [(3.15, "Nak balik kampung cuti sekolah ni?"), (6.06, "Check *5 benda* ni dulu.")],
    "save": [(10.98, "*Save* video ni,"), (12.66, "nanti tak lupa.")],
    "item0": [(15.83, "Satu, *tayar.*"), (18.47, "Bunga tayar jangan bawah *1.6mm.*"),
              (29.91, "Tekanan angin ikut stiker pintu."), (33.32, "Jangan lupa check *tayar spare* sekali.")],
    "item1": [(39.20, "Dua, *minyak hitam.*"), (42.21, "Tukar setiap *5 hingga 10 ribu km.*"),
              (47.31, "Dah hitam pekat? *Tukar.*"), (50.73, "Buka bonet, check *dipstick.*")],
    "item2": [(60.36, "Tiga, *brek.*"), (63.22, "Bunyi *berdecit?*"),
              (68.97, "Pedal rasa dalam? Pad dah nipis tu."), (73.05, "Check *pad* dan *minyak brek* sekali.")],
    "item3": [(93.12, "Empat, *bateri.*"), (95.23, "Umur dah *2 ke 3 tahun?*"),
              (97.88, "Jangan tunggu mati tepi highway."), (100.55, "Bawa *kabel jumper* dalam boot.")],
    "item4": [(104.14, "Lima, *wiper* dan *lampu.*"), (107.66, "Sekarang musim *tengkujuh.*"),
              (109.56, "Pastikan semua lampu menyala."), (112.41, "Getah wiper dah keras? *Tukar.*")],
    "ready": [(119.65, "Semua dah check?"), (120.82, "Tayar, minyak, brek, bateri, *lampu.*"),
              (124.06, "Baru balik kampung dengan *tenang.*")],
    "cta": [(127.96, "Nak check kereta sebelum balik?"), (130.09, "Singgah *Bang Taf Motorsport.*"),
            (132.11, "*Like,* komen, *follow!*")],
}
SPEECH_END = 133.60


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def xfade_concat(parts, fade=0.012):
    """Concatenate (audio, timemap) parts with short crossfades."""
    n = int(fade * SR)
    out_a, out_m = parts[0]
    for a, m in parts[1:]:
        if len(out_a) > n and len(a) > n:
            r = np.linspace(0, 1, n)
            mixed = out_a[-n:] * (1 - r) + a[:n] * r
            out_a = np.concatenate([out_a[:-n], mixed, a[n:]])
            out_m = np.concatenate([out_m, m[n:]])
        else:
            out_a = np.concatenate([out_a, a])
            out_m = np.concatenate([out_m, m])
    return out_a, out_m


def main():
    main_path, fix_path, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    x = load(main_path)
    fx = load(fix_path)
    tx = np.arange(len(x)) / SR  # original-time map

    # --- 1+2: build pieces of the original, splice fix in, drop cut ranges
    def orig_piece(a, b):
        i, j = int(a * SR), int(b * SR)
        return x[i:j], tx[i:j]

    so, sf = SPLICE["orig"], SPLICE["fix"]
    fixa = fx[int(sf[0] * SR):int(sf[1] * SR)] * 10 ** (SPLICE["gain_db"] / 20)
    fixm = np.linspace(so[0], so[1], len(fixa), endpoint=False)

    keep = [(0.0, so[0]), "FIX", (so[1], len(x) / SR)]
    for ca, cb in CUTS:
        nk = []
        for k in keep:
            if k == "FIX":
                nk.append(k)
                continue
            a, b = k
            if cb <= a or ca >= b:
                nk.append(k)
            else:
                if ca > a:
                    nk.append((a, ca))
                if cb < b:
                    nk.append((cb, b))
        keep = nk
    parts = [(fixa, fixm) if k == "FIX" else orig_piece(*k) for k in keep]
    y, m = xfade_concat(parts)

    # --- 3: shorten long pauses
    hop = int(0.01 * SR)
    nf = len(y) // hop
    e = 10 * np.log10((y[:nf * hop].reshape(nf, hop) ** 2).mean(1) + 1e-12)
    silent = e < -40
    # short, quiet bursts (breaths, clicks) are treated as silence
    k = 0
    while k < nf:
        if silent[k]:
            k += 1
            continue
        k2 = k
        while k2 < nf and not silent[k2]:
            k2 += 1
        if k2 - k < 20 and e[k:k2].max() < -28:
            silent[k:k2] = True
        k = k2
    scene_starts = [v[0][0] for v in LINES.values()]
    segs_a, segs_m = [], []
    pos = 0
    i = 0
    while i < nf:
        if not silent[i]:
            i += 1
            continue
        j = i
        while j < nf and silent[j]:
            j += 1
        g = (j - i) / 100
        if i == 0:
            new_g = min(g, 0.05)
            head, tail = 0.0, new_g
        elif j >= nf:
            new_g = min(g, 0.4)
            head, tail = new_g, 0.0
        elif g >= 0.25:
            t_next = m[min(len(m) - 1, j * hop)]
            if any(-0.05 <= ss - t_next <= 0.6 for ss in scene_starts):
                new_g = min(g, 0.5)  # breath before a new scene
            else:
                new_g = min(g, 0.24 + 0.05 * min(g - 0.24, 2.0))  # 0.24-0.34s between phrases
            head = tail = new_g / 2
        else:
            i = j
            continue
        a0 = i * hop + int(head * SR)
        b0 = j * hop - int(tail * SR)
        if b0 > a0:
            segs_a.append(y[pos:a0])
            segs_m.append(m[pos:a0])
            pos = b0
        i = j
    segs_a.append(y[pos:])
    segs_m.append(m[pos:])
    y, m = xfade_concat(list(zip(segs_a, segs_m)), fade=0.02)

    # time map must be monotonic for lookup
    m = np.maximum.accumulate(m)

    def out_t(t_orig):
        return float(np.searchsorted(m, t_orig) / SR)

    # --- normalise peak, write
    y = y / max(1e-9, np.abs(y).max()) * 0.95
    os.makedirs(out_dir, exist_ok=True)
    wav = os.path.join(out_dir, "vo.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    wav], input=y.astype(np.float32).tobytes(), check=True)
    tl = {
        "vo_duration": len(y) / SR,
        "speech_end": out_t(SPEECH_END),
        "scenes": {k: [[round(out_t(t), 3), txt] for t, txt in v] for k, v in LINES.items()},
    }
    with open(os.path.join(out_dir, "timeline.json"), "w") as f:
        json.dump(tl, f, indent=1, ensure_ascii=False)
    print(f"VO {len(x) / SR:.1f}s -> {len(y) / SR:.1f}s")
    for k, v in tl["scenes"].items():
        print(k, [t for t, _ in v])


if __name__ == "__main__":
    main()
