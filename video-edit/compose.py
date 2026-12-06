"""Compose the final 1080x1920 picture track.

main talking-head (graded, jump-cut zooms + emphasis punch-ins)
  + B-roll cutaways (Ken Burns)  + end-card background (blurred B-roll)
  + transparent motion-graphics/subtitle layer rendered by render_overlay.js
-> video-only H.264 file.  Audio is built separately (build_audio.sh) and muxed after.

usage: python3 compose.py <raw_dir> <overlay_dir> <out.mp4>
"""
import json, subprocess, sys, math
import numpy as np, cv2

RAW, OVL, OUT = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
END_DUR = 3.0
edl = json.load(open("edl.json"))
SEG = edl["segments"]
SPEECH = edl["duration"]
TOTAL_F = round((SPEECH + END_DUR) * FPS)

# HDR (HLG / BT.2020) -> SDR BT.709 tone-map, then a light grade
GRADE = ("zscale=t=linear:npl=150,format=gbrpf32le,zscale=p=bt709,"
         "tonemap=mobius:param=0.3:desat=1,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
         "eq=contrast=1.06:saturation=1.12:gamma=0.99,unsharp=5:5:0.35,vignette=a=0.35")

def reader(path, ss=None, dur=None):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None: cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", path]
    if dur is not None: cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vf", GRADE + ",format=bgr24", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)

def read_frame(p):
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: return None
    return np.frombuffer(b, np.uint8).reshape(H, W, 3)

def load_clip(name, ss, dur):
    p = reader(f"{RAW}/{name}", ss, dur + 0.2); fr = []
    while len(fr) < round(dur * FPS) + 2:
        f = read_frame(p)
        if f is None: break
        fr.append(f)
    p.stdout.close(); p.wait()
    return fr

# ---------------- B-roll plan (output seconds) ----------------
BROLL = [  # (t_in, t_out, file, src_start, zoom_from, zoom_to, drift_x)
    (0.00, 1.30, "IMG_1438.MOV", 3.0, 1.12, 1.04, -10),   # X70 grille + plate (hook)
    (1.30, 2.56, "IMG_1439.MOV", 2.0, 1.04, 1.12, 10),    # Saga grille + plate (hook)
    (6.45, 10.02, "IMG_1439.MOV", 4.2, 1.04, 1.12, -10),  # Saga 3/4 -> side ("ambil Saga")
    (15.62, 18.70, "IMG_1438.MOV", 6.0, 1.12, 1.04, 10),  # X70 lights/grille ("X70 semua varian")
    (34.50, 37.85, "IMG_1439.MOV", 8.1, 1.04, 1.12, 0),   # Saga front ("best selling ... Saga")
]
END_BG = ("IMG_1438.MOV", 10.3)
clips = [load_clip(f, s, b - a) for a, b, f, s, *_ in BROLL]
end_clip = load_clip(END_BG[0], END_BG[1], END_DUR)
print("b-roll loaded", [len(c) for c in clips], len(end_clip), flush=True)

# ---------------- zoom design for the talking head ----------------
AX, AY = 0.47 * W, 0.40 * H          # anchor = speaker's face
BASE = [1.00, 1.13, 1.05, 1.17]       # alternating framing per cut (masks jump cuts)
PUNCH = [(22.20, 1.0), (41.04, 1.0), (48.14, 1.0), (37.16, 0.7)]  # emphasis punch-ins

def ease(p): p = min(max(p, 0), 1); return p * p * (3 - 2 * p)

def punch(t):
    z = 0
    for tp, amt in PUNCH:
        if tp - 0.05 <= t <= tp + 1.6:
            up = ease((t - tp + 0.05) / 0.22); down = 1 - ease((t - tp - 1.0) / 0.6)
            z = max(z, 0.07 * amt * up * down)
    return z

def warp(img, z, ax=AX, ay=AY, dx=0.0):
    if abs(z - 1) < 1e-4 and dx == 0: return img
    M = np.float32([[z, 0, ax * (1 - z) + dx], [0, z, ay * (1 - z)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# frame-index -> (segment k, src frame)
plan = []
for k, s in enumerate(SEG):
    for f in range(s["f_in"], s["f_out"]):
        plan.append((k, f))
assert len(plan) == round(SPEECH * FPS), (len(plan), SPEECH * FPS)

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high",
                        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                        "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", OUT],
                       stdin=subprocess.PIPE)

main = reader(f"{RAW}/IMG_1436.MOV")
cur_idx, cur = -1, None
def main_frame(idx):
    global cur_idx, cur
    while cur_idx < idx:
        f = read_frame(main)
        if f is None: break
        cur, cur_idx = f, cur_idx + 1
    return cur

def overlay(img, n):
    o = cv2.imread(f"{OVL}/{n:05d}.png", cv2.IMREAD_UNCHANGED)
    if o is None: return img
    a = o[:, :, 3:4].astype(np.uint16)
    if not a.any(): return img
    return ((o[:, :, :3].astype(np.uint16) * a + img.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)

last_speaker = None
for n in range(TOTAL_F):
    t = n / FPS
    if n < len(plan):
        k, sf = plan[n]
        s = SEG[k]
        p = (sf - s["f_in"]) / max(1, s["f_out"] - s["f_in"])
        z = BASE[k % 4] + (0.025 if k % 2 == 0 else -0.02) * p   # slow push-in / pull-out
        z = max(z, 1.0) + punch(t)
        frame = warp(main_frame(sf), z)
        last_speaker = frame
        for ci, (a, b, f, ss, z0, z1, dx) in enumerate(BROLL):
            if a <= t < b:
                fi = min(round((t - a) * FPS), len(clips[ci]) - 1)
                q = (t - a) / (b - a)
                frame = warp(clips[ci][fi], z0 + (z1 - z0) * q, W / 2, H / 2, dx * q)
                break
    else:
        # end card: blurred, slowly zooming B-roll; 0.3s cross-dissolve from the speaker
        e = n - len(plan)
        q = e / (END_DUR * FPS)
        bg = warp(end_clip[min(e, len(end_clip) - 1)], 1.08 + 0.06 * q, W / 2, H / 2)
        bg = cv2.GaussianBlur(bg, (0, 0), 14)
        sp = main_frame(SEG[-1]["f_out"] + e)
        sp = warp(sp, BASE[(len(SEG) - 1) % 4]) if sp is not None else last_speaker
        mix = ease(e / 9)
        frame = cv2.addWeighted(sp, 1 - mix, bg, mix, 0)
    frame = overlay(frame, n)
    enc.stdin.write(np.ascontiguousarray(frame).tobytes())
    if n % 150 == 0: print(f"frame {n}/{TOTAL_F}", flush=True)

enc.stdin.close(); enc.wait()
main.kill()
print("done", OUT)
