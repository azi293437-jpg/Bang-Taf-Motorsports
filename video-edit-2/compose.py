"""Compose the 1080x1920 picture for the 'gaji RM2,000 -> Proton Saga' reel.

4 talking clips (60 fps HLG) -> graded SDR at 30 fps, face-tracked jump-cut framing + emphasis punch-ins,
Saga B-roll cutaways (IMG_1439 from the first marketing folder), blurred end-card background,
then the transparent motion-graphics/subtitle layer.

usage: python3 compose.py <raw2_dir> <broll_file> <overlay_dir> <out.mp4>
"""
import json, subprocess, sys
import numpy as np, cv2

RAW, BROLL_FILE, OVL, OUT = sys.argv[1:5]
W, H, FPS = 1080, 1920, 30
END_DUR = 3.0
edl = json.load(open("edl.json")); SEG = edl["segments"]; SPEECH = edl["duration"]
FACES = json.load(open("faces.json"))
TOTAL_F = round((SPEECH + END_DUR) * FPS)

GRADE = ("zscale=t=linear:npl=150,format=gbrpf32le,zscale=p=bt709,"
         "tonemap=mobius:param=0.3:desat=1,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
         "eq=contrast=1.06:saturation=1.12:gamma=0.98,unsharp=5:5:0.35,vignette=a=0.3")

def reader(path, ss=None, dur=None):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None: cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", path]
    if dur is not None: cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vf", "fps=30," + GRADE + ",format=bgr24", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 3 * 4)

def read_frame(p):
    b = p.stdout.read(W * H * 3)
    return None if len(b) < W * H * 3 else np.frombuffer(b, np.uint8).reshape(H, W, 3)

def load_clip(path, ss, dur):
    p = reader(path, ss, dur + 0.2); fr = []
    while len(fr) < round(dur * FPS) + 2:
        f = read_frame(p)
        if f is None: break
        fr.append(f)
    p.kill(); return fr

BROLL = [  # (t_in, t_out, src_start, zoom_from, zoom_to)
    (12.40, 14.42, 2.0, 1.04, 1.12),   # Saga grille + SAGA plate  ("tak perlu saya nak ulas panjang")
    (33.10, 34.56, 6.0, 1.12, 1.04),   # Saga side / wheel        ("sebab dia cukup murah")
    (47.50, 50.20, 8.6, 1.04, 1.12),   # Saga front 3/4           ("ready stock, pilihan banyak")
]
clips = [load_clip(BROLL_FILE, s, b - a) for a, b, s, *_ in BROLL]
end_clip = load_clip(BROLL_FILE, 0.3, END_DUR)
print("b-roll", [len(c) for c in clips], len(end_clip), flush=True)

# framing ladders: close-up clip vs full-body clips
LADDER = {"1530": [1.00, 1.12], "1531": [1.00, 1.16], "1532": [1.00, 1.40, 1.18, 1.50], "1534": [1.00, 1.40, 1.18, 1.50]}
PUNCH = [(1.10, .08), (15.40, .12), (36.40, .14), (41.84, .10), (55.50, .08)]
FACE_TARGET = (0.50, 0.40)

def ease(p): p = min(max(p, 0), 1); return p * p * (3 - 2 * p)
def punch(t):
    z = 0
    for tp, amt in PUNCH:
        if tp - 0.05 <= t <= tp + 1.6:
            z = max(z, amt * ease((t - tp + 0.05) / 0.22) * (1 - ease((t - tp - 1.0) / 0.6)))
    return z

def face_at(clip, ts):
    f = FACES[clip]
    return np.interp(ts, f["t"], f["x"]) * W, np.interp(ts, f["t"], f["y"]) * H

def frame_on_face(img, z, fx, fy):
    if z <= 1.0001: return img
    tx, ty = FACE_TARGET[0] * W - z * fx, FACE_TARGET[1] * H - z * fy
    tx = min(0, max(W - z * W, tx)); ty = min(0, max(H - z * H, ty))
    M = np.float32([[z, 0, tx], [0, z, ty]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def kenburns(img, z):
    M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

plan = []
seg_idx_in_clip = {}
for k, s in enumerate(SEG):
    j = seg_idx_in_clip.get(s["clip"], 0); seg_idx_in_clip[s["clip"]] = j + 1
    s["ladder_i"] = j
    for f in range(s["f_in"], s["f_out"]): plan.append((k, f))
assert len(plan) == round(SPEECH * FPS), (len(plan), SPEECH * FPS)

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                        "-profile:v", "high", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                        "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)

class Src:
    def __init__(self): self.clip = None; self.p = None; self.idx = -1; self.cur = None
    def get(self, clip, idx):
        if clip != self.clip:
            if self.p: self.p.kill()
            self.clip, self.p, self.idx, self.cur = clip, reader(f"{RAW}/IMG_{clip}.MOV"), -1, None
        while self.idx < idx:
            f = read_frame(self.p)
            if f is None: break
            self.cur, self.idx = f, self.idx + 1
        return self.cur
src = Src()

def overlay(img, n):
    o = cv2.imread(f"{OVL}/{n:05d}.png", cv2.IMREAD_UNCHANGED)
    if o is None: return img
    a = o[:, :, 3:4].astype(np.uint16)
    if not a.any(): return img
    return ((o[:, :, :3].astype(np.uint16) * a + img.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)

last = None
for n in range(TOTAL_F):
    t = n / FPS
    if n < len(plan):
        k, sf = plan[n]; s = SEG[k]
        lad = LADDER[s["clip"]]
        p = (sf - s["f_in"]) / max(1, s["f_out"] - s["f_in"])
        z = lad[s["ladder_i"] % len(lad)]
        if s["unit"] == "intro" and s is SEG[[i for i, x in enumerate(SEG) if x["unit"] == "intro"][-1]]:
            z = 1.0  # keep the wide 'perkenalkan Proton Saga' reveal shot wide
        z = z + (0.03 if s["ladder_i"] % 2 == 0 else -0.02) * p
        z = max(z, 1.0) + punch(t)
        fx, fy = face_at(s["clip"], sf / FPS)
        frame = frame_on_face(src.get(s["clip"], sf), z, fx, fy)
        last = frame
        for ci, (a, b, ss, z0, z1) in enumerate(BROLL):
            if a <= t < b:
                fi = min(round((t - a) * FPS), len(clips[ci]) - 1)
                frame = kenburns(clips[ci][fi], z0 + (z1 - z0) * (t - a) / (b - a)); break
    else:
        e = n - len(plan)
        bg = cv2.GaussianBlur(kenburns(end_clip[min(e, len(end_clip) - 1)], 1.08 + 0.06 * e / (END_DUR * FPS)), (0, 0), 14)
        sp = src.get(SEG[-1]["clip"], SEG[-1]["f_out"] + e)
        sp = last if sp is None else frame_on_face(sp, 1.0, 0, 0)
        frame = cv2.addWeighted(sp, 1 - ease(e / 9), bg, ease(e / 9), 0)
    enc.stdin.write(np.ascontiguousarray(overlay(frame, n)).tobytes())
    if n % 150 == 0: print(f"frame {n}/{TOTAL_F}", flush=True)
enc.stdin.close(); enc.wait()
if src.p: src.p.kill()
print("done", OUT)
