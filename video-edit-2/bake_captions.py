"""Attach per-word timings (from Whisper on the cut audio) to each caption chunk -> overlay_data.js"""
import json, re
caps = json.load(open("captions.json"))["chunks"]
W = json.load(open("words_cut.json"))
out = []
for c in caps:
    toks = c["txt"].split(" ")
    words, hl, open_ = [], [], False
    for tok in toks:
        starts = tok.startswith("*"); ends = tok.rstrip(",.!?").endswith("*")
        if starts: open_ = True
        words.append(tok.replace("*", "")); hl.append(open_)
        if ends: open_ = False
    inwin = [w for w in W if c["t"] - 0.08 <= w["s"] < c["e"] - 0.02]
    n = len(words)
    if len(inwin) == n:
        ts = [max(w["s"], c["t"]) for w in inwin]
    else:  # distribute evenly
        ts = [c["t"] + (c["e"] - c["t"]) * k / n for k in range(n)]
    out.append({"t": c["t"], "e": c["e"], "style": c.get("style", "n"),
                "words": [{"w": a, "hl": b, "t": round(t, 3)} for a, b, t in zip(words, hl, ts)]})
open("overlay_data.js", "w").write("window.CAPS = " + json.dumps(out, ensure_ascii=False) + ";\n")
print(len(out), "chunks")
