"""Edit decision list for the Proton Saga 'gaji RM2,000' reel (multi-clip).
Trims lead/tail silence and internal pauses using an RMS envelope; snaps cuts to the 30 fps grid."""
import json, sys, wave, numpy as np
SP = sys.argv[1]          # dir holding raw2_<clip>.wav (16 kHz mono)
FR = 0.01

def env(clip):
    wf = wave.open(f"{SP}/raw2_{clip}.wav")
    a = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    n = len(a) // 160
    r = np.sqrt((a[: n * 160].reshape(n, 160) ** 2).mean(1) + 1e-12)
    return np.convolve(20 * np.log10(r), np.ones(5) / 5, mode="same")
DB = {c: env(c) for c in ("1530", "1531", "1532", "1534")}

# (name, clip, start, end, trim_tail)
UNITS = [
    ("hook",     "1530", 0.00, 5.70, True),    # Untuk yang gaji RM2,000 ke bawah, mesti tonton video ni
    ("intro",    "1531", 0.00, 10.90, False),  # mana yang gaji RM2,000 tadi tu, inilah keretanya, perkenalkan Proton Saga (+ reveal shot)
    ("pitch",    "1532", 0.00, 37.95, True),   # ... 80,000 unit ... sesuai untuk ... RM435 sebulan ... cantik
    ("cta1",     "1534", 0.00, 14.62, True),   # berminat ... ready stock, pilihan banyak, rebate ... cari saya, Haji D
    ("cta2",     "1534", 22.30, 26.20, True),  # boleh dapatkan butiran saya di bawah  (flubbed retake 16.5-22.3 removed)
]
THR, MIN_GAP, KEEP_PAD, LEAD, TAIL = -34.0, 0.28, 0.08, 0.06, 0.14

segments = []
for name, clip, a, b, trim_tail in UNITS:
    db = DB[clip]; i0, i1 = int(a / FR), min(int(b / FR), len(db))
    thr = float(np.percentile(db, 15)) + 11.0      # adaptive: noise floor + 11 dB
    m = db[i0:i1] > thr
    m[:6] = False                                   # ignore the record-start click
    idx = np.nonzero(m)[0]
    s0 = max(a, a + idx[0] * FR - LEAD)
    s1 = min(b, a + (idx[-1] + 1) * FR + TAIL) if trim_tail else b
    cuts, i = [], 0
    while i < len(m):
        if not m[i]:
            j = i
            while j < len(m) and not m[j]: j += 1
            g0, g1 = a + i * FR, a + j * FR
            if (j - i) * FR > MIN_GAP and g0 > s0 + 0.05 and g1 < s1 - 0.05:
                cuts.append((g0 + KEEP_PAD, g1 - KEEP_PAD))
            i = j
        else: i += 1
    pieces, cur = [], s0
    for c0, c1 in cuts: pieces.append((cur, c0)); cur = c1
    pieces.append((cur, s1))
    changed = True
    while changed and len(pieces) > 1:   # merge micro-pieces to avoid stutter cuts
        changed = False
        for k in range(len(pieces)):
            x, y = pieces[k]
            if y - x >= 0.35: continue
            gaps = []
            if k + 1 < len(pieces): gaps.append((pieces[k + 1][0] - y, k, k + 1))
            if k > 0: gaps.append((x - pieces[k - 1][1], k - 1, k))
            g, p, q = min(gaps)
            if g < 0.6: pieces[p:q + 1] = [(pieces[p][0], pieces[q][1])]; changed = True; break
    for x, y in pieces:
        fx, fy = round(x * 30), round(y * 30)
        if fy - fx < 4: continue
        segments.append({"unit": name, "clip": clip, "src_in": round(fx / 30, 4), "src_out": round(fy / 30, 4),
                         "f_in": fx, "f_out": fy})
t = 0.0
for s in segments:
    s["out_in"] = round(t, 4); t += s["src_out"] - s["src_in"]; s["out_out"] = round(t, 4)
json.dump({"segments": segments, "duration": round(t, 4)}, open("edl.json", "w"), indent=1)
print(f"{len(segments)} segments, {t:.2f}s")
for s in segments: print(s["unit"], s["clip"], s["src_in"], s["src_out"], "->", s["out_in"], s["out_out"])
