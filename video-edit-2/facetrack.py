"""Face track per clip (10 fps Haar detection -> outlier rejection -> interpolation -> smoothing).
Used by compose.py to keep punch-in zooms framed on the speaker's face as he moves."""
import cv2, subprocess, numpy as np, os, json, sys
RAW = sys.argv[1]
casc = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml"))
VF = ("fps=10,scale=540:960,zscale=t=linear:npl=150,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=mobius:param=0.3:desat=1,zscale=t=bt709:m=bt709:r=tv,format=gray")
out = {}
for clip in ("1531", "1532", "1534"):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{RAW}/IMG_{clip}.MOV", "-vf", VF, "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE)
    T, X, Y, Wd = [], [], [], []
    prev = None; i = 0
    while True:
        b = p.stdout.read(540 * 960)
        if len(b) < 540 * 960: break
        g = np.frombuffer(b, np.uint8).reshape(960, 540)
        dets = casc.detectMultiScale(g, 1.08, 5, minSize=(40, 40))
        cand = [((x + w / 2) / 540, (y + h / 2) / 960, w / 540) for x, y, w, h in dets if 0.07 <= w / 540 <= 0.35]
        cand = [c for c in cand if 0.2 < c[1] < 0.6]
        if cand:
            c = min(cand, key=lambda c: (abs(c[0] - prev[0]) + abs(c[1] - prev[1])) if prev else -c[2])
            if prev is None or abs(c[0] - prev[0]) < 0.12 and abs(c[1] - prev[1]) < 0.08:
                T.append(i / 10); X.append(c[0]); Y.append(c[1]); Wd.append(c[2]); prev = c
        i += 1
    n = i; tt = np.arange(n) / 10
    def smooth(v):
        s = np.interp(tt, T, v)
        k = np.exp(-0.5 * (np.arange(-8, 9) / 4.0) ** 2); k /= k.sum()
        return np.convolve(np.pad(s, 8, mode="edge"), k, mode="valid")
    out[clip] = {"t": tt.round(2).tolist(), "x": smooth(X).round(4).tolist(), "y": smooth(Y).round(4).tolist(),
                 "w": smooth(Wd).round(4).tolist(), "hits": len(T), "frames": n}
    print(clip, f"{len(T)}/{n} frames with face", "x %.2f-%.2f y %.2f-%.2f" % (min(X), max(X), min(Y), max(Y)))
out["1530"] = {"t": [0, 10], "x": [0.60, 0.60], "y": [0.30, 0.30], "w": [0.30, 0.30], "fixed": True}
json.dump(out, open("faces.json", "w"))
