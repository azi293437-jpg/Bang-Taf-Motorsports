"""Build the edit decision list: speech units -> tightened segments (pauses removed)."""
import json, numpy as np, sys
SP = sys.argv[1]  # scratchpad dir with rms_db.npy
db = np.load(f"{SP}/rms_db.npy")  # 10ms frames
FR = 0.01
words = [w for s in json.load(open("transcript_ms.json")) for w in s["words"]]

# Speech units kept (source seconds) -- order = story order
UNITS = [
  ("hook_q",    11.80, 14.36),   # Kereta Proton apa yang ready stock sekarang bang?
  ("dec",       15.90, 17.86),   # Kalau untuk bulan Disember ni
  ("saga",      18.95, 24.62),   # boleh pertimbangkan untuk ambil Saga, semua varian kecuali Saga Standard
  ("x50",       24.62, 30.48),   # dan juga X50 kecuali varian Sport Edition
  ("x70",       30.48, 34.40),   # dan juga X70 semua varian lah
  ("fastest",   34.40, 39.20),   # Jadi untuk 3 model ni saya rasa yang paling cepat adalah Saga
  ("s70",       39.20, 47.48),   # dan juga kalau nak yang terbaru mungkin S70 Lite, jangan ambil yang premium
  ("four",      49.50, 51.66),   # boleh pertimbangkan lah antara 4 model ni
  ("best",      51.66, 57.72),   # dan yang paling best selling untuk bulan-bulan sebelum ni Saga lah
  ("buy_q",     60.13, 61.86),   # macam mana bang, kalau saya nak beli dengan abang
  ("booking",   62.86, 75.08),   # booking percuma ... bulan yang sama boleh dapat kereta
  ("contact_q", 76.47, 77.78),   # macam mana nak contact abang bang
  ("contact",   78.25, 81.95),   # kalau nak contact saya boleh tengok detail saya di bawah
]
THR = -34.0      # dB: below = pause
MIN_GAP = 0.26   # pauses longer than this are cut
KEEP_PAD = 0.07  # keep this much silence each side of a cut

def speech_mask(a, b):
    i0, i1 = int(a/FR), int(b/FR)
    seg = db[i0:i1]
    # smooth 50ms
    k = np.ones(5)/5
    sm = np.convolve(seg, k, mode="same")
    return sm > THR, i0

segments = []
for name, a, b in UNITS:
    m, i0 = speech_mask(a, b)
    # find silent runs
    cuts = []
    i = 0
    while i < len(m):
        if not m[i]:
            j = i
            while j < len(m) and not m[j]: j += 1
            if (j - i) * FR > MIN_GAP and i > 0 and j < len(m):
                cuts.append(((i0+i)*FR + KEEP_PAD, (i0+j)*FR - KEEP_PAD))
            i = j
        else:
            i += 1
    pieces, cur = [], a
    for c0, c1 in cuts:
        pieces.append((cur, c0)); cur = c1
    pieces.append((cur, b))
    # merge tiny pieces (<0.35s) into a neighbour when the gap between them is modest,
    # to avoid stuttery micro jump-cuts
    changed = True
    while changed and len(pieces) > 1:
        changed = False
        for k in range(len(pieces)):
            x, y = pieces[k]
            if y - x >= 0.35: continue
            gaps = []
            if k + 1 < len(pieces): gaps.append((pieces[k+1][0] - y, k, k+1))
            if k > 0: gaps.append((x - pieces[k-1][1], k-1, k))
            g, p, q = min(gaps)
            if g < 0.6:
                pieces[p:q+1] = [(pieces[p][0], pieces[q][1])]; changed = True; break
    pieces = [(round(x,3), round(y,3)) for x, y in pieces if y - x > 0.12]
    for k, (x, y) in enumerate(pieces):
        # snap to the 30 fps frame grid so audio and video cuts stay sample/frame aligned
        fx, fy = round(x * 30), round(y * 30)
        segments.append({"unit": name, "src_in": round(fx / 30, 4), "src_out": round(fy / 30, 4),
                         "f_in": fx, "f_out": fy})

t = 0.0
for s in segments:
    s["out_in"] = round(t, 4); t += s["src_out"] - s["src_in"]; s["out_out"] = round(t, 4)

# map words to output time
def src_to_out(ts):
    for s in segments:
        if s["src_in"] - 0.05 <= ts <= s["src_out"] + 0.05:
            return round(s["out_in"] + min(max(ts, s["src_in"]), s["src_out"]) - s["src_in"], 3)
    return None
out_words = []
for w in words:
    a, b = src_to_out(w["s"]), src_to_out(min(w["e"], w["s"] + 1.2))
    if a is None: continue
    if b is None or b < a: b = a + 0.25
    out_words.append({"w": w["w"].strip(), "s": a, "e": b, "src": w["s"]})
json.dump({"segments": segments, "words": out_words, "duration": round(t, 4)},
          open("edl.json", "w"), indent=1, ensure_ascii=False)
print(f"{len(segments)} segments, speech duration {t:.2f}s (from {sum(b-a for _,a,b in UNITS):.2f}s units)")
for s in segments: print(s)
