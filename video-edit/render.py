import sys, os, json, math, subprocess, importlib.util
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

S = sys.argv[1]                       # scratch dir
OUT = sys.argv[2]                     # output mp4 (video only)
PREVIEW = len(sys.argv) > 3 and sys.argv[3] == "preview"
spec = importlib.util.spec_from_file_location("edl", os.path.join(S, "scripts/edl.py"))
edl = importlib.util.module_from_spec(spec); spec.loader.exec_module(edl)

W, H, FPS = 1080, 1920, 30
GOLD = (255, 200, 40); WHITE = (255, 255, 255); DARK = (14, 14, 16); RED = (214, 28, 52)
FD = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(FD + {"black": "InterDisplay-Black.otf", "xb": "InterDisplay-ExtraBold.otf",
    "b": "InterDisplay-Bold.otf", "sb": "Inter-SemiBold.otf", "m": "Inter-Medium.otf"}[w], s)

# ---------------------------------------------------------------- helpers
def ease(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def ease_back(x):
    x = min(max(x, 0.0), 1.0); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def blend(frame, layer, x, y, alpha=1.0, scale=1.0):
    """alpha-composite RGBA numpy/PIL layer onto RGB uint8 frame at top-left (x,y)."""
    if alpha <= 0.003: return
    if isinstance(layer, Image.Image): layer = np.asarray(layer)
    if abs(scale - 1) > 1e-3:
        h0, w0 = layer.shape[:2]
        nw, nh = max(1, int(w0 * scale)), max(1, int(h0 * scale))
        layer = cv2.resize(layer, (nw, nh), interpolation=cv2.INTER_LINEAR)
        x += (w0 - nw) // 2; y += (h0 - nh) // 2
    h, w = layer.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x0 >= x1 or y0 >= y1: return
    l = layer[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    a = l[..., 3:4] / 255.0 * alpha
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (roi * (1 - a) + l[..., :3] * a).astype(np.uint8)

def shadowed(img, radius=10, offset=(0, 6), opacity=110):
    pad = radius * 3
    base = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: v * opacity // 255)
    sh.paste((0, 0, 0, 255), (pad + offset[0], pad + offset[1]), a)
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    base = Image.alpha_composite(base, sh); base.alpha_composite(img, (pad, pad))
    return base, pad

def text_size(f, t):
    b = f.getbbox(t); return b[2] - b[0], b[3] - b[1], b

def icon(kind, size, color):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = size * 4
    c = color + (255,)
    if kind == "check":
        d.line([(s * .22, s * .52), (s * .42, s * .72), (s * .8, s * .3)], fill=c, width=int(s * .13), joint="curve")
    elif kind == "user":
        d.ellipse([s * .32, s * .1, s * .68, s * .46], fill=c); d.pieslice([s * .14, s * .52, s * .86, s * 1.24], 180, 360, fill=c)
    elif kind == "heart":
        d.ellipse([s * .1, s * .18, s * .52, s * .6], fill=c); d.ellipse([s * .48, s * .18, s * .9, s * .6], fill=c)
        d.polygon([(s * .13, s * .48), (s * .87, s * .48), (s * .5, s * .88)], fill=c)
    elif kind == "bolt":
        d.polygon([(s * .58, s * .06), (s * .2, s * .56), (s * .46, s * .56), (s * .38, s * .94), (s * .8, s * .4), (s * .53, s * .4)], fill=c)
    elif kind == "doc":
        d.rounded_rectangle([s * .2, s * .08, s * .8, s * .92], radius=s * .08, outline=c, width=int(s * .08))
        for k in range(3): d.line([(s * .32, s * (.34 + k * .17)), (s * .68, s * (.34 + k * .17))], fill=c, width=int(s * .07))
    elif kind == "car":
        d.rounded_rectangle([s * .06, s * .42, s * .94, s * .72], radius=s * .1, fill=c)
        d.polygon([(s * .22, s * .44), (s * .34, s * .2), (s * .68, s * .2), (s * .8, s * .44)], fill=c)
        d.polygon([(s * .3, s * .4), (s * .38, s * .25), (s * .49, s * .25), (s * .49, s * .4)], fill=(0, 0, 0, 0))
        d.polygon([(s * .53, s * .4), (s * .53, s * .25), (s * .64, s * .25), (s * .71, s * .4)], fill=(0, 0, 0, 0))
        for cx in (.27, .73): d.ellipse([s * (cx - .11), s * .6, s * (cx + .11), s * .82], fill=c)
    elif kind == "chat":
        d.rounded_rectangle([s * .08, s * .14, s * .92, s * .72], radius=s * .16, fill=c)
        d.polygon([(s * .26, s * .66), (s * .22, s * .9), (s * .46, s * .7)], fill=c)
    return im.resize((size, size), Image.LANCZOS)

def pill(text, f, fg, bg, padx=26, pady=14, ic=None, radius=None, outline=None):
    tw, th, b = text_size(f, text)
    isz = int(th * 1.35) if ic else 0
    w = tw + padx * 2 + (isz + 14 if ic else 0); h = th + pady * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius if radius is not None else h // 2, fill=bg, outline=outline, width=3 if outline else 0)
    x = padx
    if ic: im.alpha_composite(icon(ic, isz, fg[:3]), (x, (h - isz) // 2)); x += isz + 14
    d.text((x - b[0], pady - b[1]), text, font=f, fill=fg)
    return im

def wrap(text, f, maxw):
    words = text.split(); lines = []; cur = ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_size(f, t)[0] <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur)
    # balance two lines
    if len(lines) == 2:
        best = None
        for i in range(1, len(words)):
            a, b_ = " ".join(words[:i]), " ".join(words[i:])
            m = max(text_size(f, a)[0], text_size(f, b_)[0])
            if m <= maxw and (best is None or m < best[0]): best = (m, [a, b_])
        if best: lines = best[1]
    return lines

# ---------------------------------------------------------------- graphic builders
SUBF = font("xb", 54)
def make_sub(text, speaker):
    lines = wrap(text, SUBF, 900)
    lh = 70; pad = 26
    widths = [text_size(SUBF, l)[0] for l in lines]
    w = max(widths) + pad * 2 + 8; h = lh * len(lines) + pad * 2 - 6
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=(10, 10, 12, 165))
    col = WHITE if speaker == "C" else (255, 214, 92)
    for i, l in enumerate(lines):
        tw, th, b = text_size(SUBF, l)
        d.text(((w - tw) // 2 - b[0], pad + i * lh - b[1] + 2), l, font=SUBF, fill=col)
    if speaker == "C":   # small gold accent bar for customer's words
        d.rounded_rectangle([0, 14, 7, h - 14], radius=3, fill=GOLD + (255,))
    return im

def make_lower(kind):
    if kind == "B": name, role = "BANG TAF", "Bang Taf Motorsport"
    else: name, role = "USTAZAH FARIDAH", "Pelanggan dari Puchong"
    fn, fr = font("black", 50), font("sb", 32)
    nw, nh, nb = text_size(fn, name); rw, rh, rb = text_size(fr, role)
    w = max(nw, rw) + 70; h = 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 88], radius=16, fill=(12, 12, 14, 225))
    d.rectangle([0, 0, 10, 88], fill=GOLD + (255,)); d.rounded_rectangle([0, 0, 18, 88], radius=8, fill=GOLD + (255,))
    d.text((40 - nb[0], 44 - nh // 2 - nb[1]), name, font=fn, fill=WHITE)
    d.rounded_rectangle([14, 98, rw + 58, 98 + rh + 22], radius=12, fill=GOLD + (255,))
    d.text((36 - rb[0], 98 + 11 - rb[1]), role, font=fr, fill=DARK)
    return im

def make_chapter(ic, text):
    return pill(text, font("xb", 36), DARK + (255,), GOLD + (255,), padx=26, pady=16, ic=ic)

def make_highlight(text, ic):
    f = font("black", 64)
    lines = wrap(text, f, 860)
    lh = 80; pad = 34
    tw = max(text_size(f, l)[0] for l in lines)
    isz = 70
    w = tw + pad * 2; h = lh * len(lines) + pad * 2 + isz + 10
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, isz // 2, w - 1, h - 1], radius=30, fill=(255, 255, 255, 240))
    d.ellipse([w // 2 - isz // 2 - 8, 0, w // 2 + isz // 2 + 8, isz + 16], fill=GOLD + (255,))
    im.alpha_composite(icon(ic, isz - 20, DARK), (w // 2 - (isz - 20) // 2, 18))
    for i, l in enumerate(lines):
        lw, lh_, b = text_size(f, l)
        d.text(((w - lw) // 2 - b[0], isz + 14 + pad // 2 + i * lh - b[1]), l, font=f, fill=DARK)
    return shadowed(im, 14, (0, 8), 120)[0]

def make_stamp(text):
    f = font("black", 96 if len(text) < 10 else 84)
    tw, th, b = text_size(f, text)
    ic = 92
    w = tw + ic + 110; h = th + 70
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=GOLD + (255,))
    d.rounded_rectangle([8, 8, w - 9, h - 9], radius=20, outline=DARK + (255,), width=4)
    cs = ic
    d.ellipse([36, (h - cs) // 2, 36 + cs, (h + cs) // 2], fill=DARK + (255,))
    im.alpha_composite(icon("check", cs - 26, GOLD), (36 + 13, (h - cs) // 2 + 13))
    d.text((36 + cs + 28 - b[0], (h - th) // 2 - b[1]), text, font=f, fill=DARK)
    im = im.rotate(-4, resample=Image.BICUBIC, expand=True)
    return shadowed(im, 16, (0, 10), 140)[0]

def make_hook():
    """Hook: returns list of (layer, y, t_in) pieces that pop in one after another."""
    parts = []
    p = pill("KISAH BENAR PELANGGAN", font("xb", 36), DARK + (255,), GOLD + (255,), ic="chat")
    parts.append((shadowed(p, 10, (0, 5), 150)[0], 215, 0.0))
    for txt, size, col, y, t_in in [("RISAU TAK", 128, WHITE, 295, 0.08), ("LULUS LOAN", 128, WHITE, 430, 0.30),
                                    ("KERETA?", 150, GOLD, 570, 0.55)]:
        f = font("black", size); tw, th, b = text_size(f, txt)
        im = Image.new("RGBA", (tw + 40, th + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((20 - b[0], 20 - b[1]), txt, font=f, fill=col, stroke_width=4, stroke_fill=(10, 10, 12))
        parts.append((shadowed(im, 16, (0, 8), 200)[0], y, t_in))
    return parts

def make_vehicle_chip():
    f1, f2 = font("sb", 28), font("black", 46)
    cw = 124 + max(text_size(f1, "SERAHAN KERETA BAHARU")[0], text_size(f2, "PERODUA BEZZA")[0]) + 34
    im = Image.new("RGBA", (cw, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, cw - 1, 127], radius=24, fill=(12, 12, 14, 215), outline=GOLD + (255,), width=3)
    im.alpha_composite(icon("car", 84, GOLD), (22, 22))
    d.text((124, 22), "SERAHAN KERETA BAHARU", font=f1, fill=(220, 220, 220))
    d.text((124, 56), "PERODUA BEZZA", font=f2, fill=WHITE)
    return shadowed(im, 10, (0, 5), 120)[0]

def logo_badge(width):
    lg = Image.open(os.path.join(S, "dl_logo/logo.png")).convert("RGB")
    lg = lg.crop((18, 0, lg.width, lg.height))          # trim the clipped left edge
    h = int(width * lg.height / lg.width); lg = lg.resize((width, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (width, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, width - 1, h - 1], radius=width // 12, fill=255)
    lg.putalpha(m)
    bd = Image.new("RGBA", (width + 6, h + 6), (0, 0, 0, 0))
    ImageDraw.Draw(bd).rounded_rectangle([0, 0, width + 5, h + 5], radius=width // 12 + 3, fill=GOLD + (255,))
    bd.alpha_composite(lg, (3, 3))
    return shadowed(bd, 10, (0, 5), 130)[0]

# ---------------------------------------------------------------- source frames
track = json.load(open(os.path.join(S, "track2.json")))
tr = np.array([t[1:5] for t in track], dtype=np.float32)
# smooth the tracked box over time (gaussian, sigma ~2 frames) to remove jitter
k = np.exp(-0.5 * (np.arange(-6, 7) / 2.0) ** 2); k /= k.sum()
trs = np.stack([np.convolve(np.pad(tr[:, j], 6, mode="edge"), k, mode="valid") for j in range(4)], 1)

def blur_box(img, box, padx=30, pady=24):
    x0, y0, x1, y1 = box
    x0, y0, x1, y1 = int(x0 - padx), int(y0 - pady), int(x1 + padx), int(y1 + pady)
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(img.shape[1], x1), min(img.shape[0], y1)
    if x1 <= x0 or y1 <= y0: return
    roi = img[y0:y1, x0:x1]
    bw, bh = x1 - x0, y1 - y0
    small = cv2.resize(roi, (6, 2), interpolation=cv2.INTER_AREA)
    pix = cv2.resize(small, (bw, bh), interpolation=cv2.INTER_LINEAR)
    pix = cv2.GaussianBlur(pix, (0, 0), max(4, bh / 5))
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    e_ = max(6, bh // 10)
    cv2.rectangle(m, (e_, e_), (bw - e_ - 1, bh - e_ - 1), 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), e_ / 2)[..., None]
    img[y0:y1, x0:x1] = (roi * (1 - m) + pix * m).astype(np.uint8)

GRADE = ("eq=contrast=1.07:saturation=1.14:gamma=0.97:brightness=-0.01,"
         "colorbalance=rs=0.015:gs=0.0:bs=-0.02:rm=0.02:bm=-0.015:rh=0.01:bh=-0.01")

def read_segment(t0, nframes):
    f0 = int(round(t0 * FPS))
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{f0 / FPS:.4f}", "-i", os.path.join(S, "sdr30.mp4"),
           "-frames:v", str(nframes), "-vf", GRADE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).copy()
    out = []
    for i in range(arr.shape[0]):
        fi = min(f0 + i, len(trs) - 1)
        blur_box(arr[i], trs[fi]); out.append(arr[i])
    while len(out) < nframes: out.append(out[-1].copy())
    return out

# framing -> (zoom, center x, center y) start & end (slow push)
FR = {"wide": ((1.0, 540, 960), (1.05, 540, 960)),
      "L": ((1.28, 400, 1000), (1.33, 400, 990)),
      "R": ((1.28, 700, 1000), (1.33, 700, 990)),
      "C": ((1.16, 540, 1000), (1.21, 540, 990))}
VIGN = None
def frame_xform(img, z, cx, cy):
    hw, hh = W / (2 * z), H / (2 * z)
    cx = min(max(cx, hw), W - hw); cy = min(max(cy, hh), H - hh)
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
    if abs(z - 1) < 1e-4 and abs(cx - 540) < 1e-3 and abs(cy - 960) < 1e-3: return img
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIGN = (1 - 0.22 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2)).clip(0.7, 1)[..., None]
TOPGRAD = np.ones((H, 1, 1), np.float32)
g = np.linspace(0, 1, 620)[:, None, None]; TOPGRAD[:620] = 0.62 + 0.38 * g ** 0.8   # darken ceiling for graphics

# ---------------------------------------------------------------- photo + CTA backgrounds
def load_photo():
    import pillow_heif; pillow_heif.register_heif_opener()
    ph = ImageOps.exif_transpose(Image.open(os.path.join(S, "dl_footage/IMG_0987.HEIC"))).convert("RGB")
    a = np.asarray(ph).copy()
    # blur plate on photo (located manually on the 3213x5712 still)
    blur_box(a, (1205, 4050, 1866, 4224), padx=40, pady=34)
    a = cv2.resize(a, (W * 2, int(W * 2 * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)
    return a
PHOTO = load_photo()   # 2160 x 3840

def photo_frame(t, dur, darken=0.0, blur=0.0, z0=1.0, z1=1.06, cy=0.55):
    p = t / dur; z = z0 + (z1 - z0) * p
    ph, pw = PHOTO.shape[:2]
    s = (W / pw) * z
    cx, cyy = pw / 2, ph * cy
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cyy]])
    fr = cv2.warpAffine(PHOTO, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    if blur > 0: fr = cv2.GaussianBlur(fr, (0, 0), blur)
    if darken > 0: fr = (fr.astype(np.float32) * (1 - darken)).astype(np.uint8)
    return fr

# ---------------------------------------------------------------- build timeline
segs = edl.SEGMENTS
timeline = []; t = 0.0
for sg in segs:
    d = sg["src"][1] - sg["src"][0]; n = int(round(d * FPS))
    timeline.append((t, n, sg)); t += n / FPS
T_PHOTO = t; NPH = int(edl.PHOTO_DUR * FPS); t += NPH / FPS
T_CTA = t; NCTA = int(edl.CTA_DUR * FPS); t += NCTA / FPS
TOTAL = int(round(t * FPS))
print("timeline total", round(t, 2), "s", TOTAL, "frames", flush=True)
json.dump({"segments": [[a, n / FPS, sg["src"][0], sg["src"][1]] for a, n, sg in timeline],
           "photo": [T_PHOTO, NPH / FPS], "cta": [T_CTA, NCTA / FPS], "total": TOTAL / FPS},
          open(os.path.join(S, "timeline.json"), "w"), indent=1)

# static graphics
LOGO_S = logo_badge(170)
LOWER = {"B": make_lower("B"), "C": make_lower("C")}
HOOK = make_hook(); VCHIP = make_vehicle_chip()
sub_cache = {}

# chapter persistence: a chapter tag stays until the next one
cur_ch = None; chapters = []
for a, n, sg in timeline:
    if sg.get("chapter"): cur_ch = (make_chapter(*sg["chapter"]), a)
    chapters.append(cur_ch)

enc = None
if not PREVIEW:
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", OUT], stdin=subprocess.PIPE)
previews = [float(x) for x in os.environ.get("PREVIEW_T", "").split(",") if x]

def emit(fr, t_out):
    if enc: enc.stdin.write(fr.tobytes())
    if previews:
        for pt in previews:
            if abs(pt - t_out) < 0.5 / FPS:
                Image.fromarray(fr).save(os.path.join(S, os.environ.get("PREVDIR","prev"), f"p_{pt:06.2f}.jpg"), quality=88)

def overlay_common(fr, tl):
    blend(fr, LOGO_S, 26, 150, alpha=ease(tl / 0.4) if tl < 1 else 1)

last_frame = None
for si, (a, n, sg) in enumerate(timeline):
    if PREVIEW and not any(a - 0.01 <= p < a + n / FPS for p in previews): continue
    frames = read_segment(sg["src"][0], n)
    (z0, x0, y0), (z1, x1, y1) = FR[sg["frame"]]
    for i in range(n):
        tl = a + i / FPS                      # output time
        ts = sg["src"][0] + i / FPS           # source time
        p = i / max(1, n - 1)
        zz = z0 + (z1 - z0) * p
        if sg.get("hook"): zz += 0.35 * (1 - ease(i / FPS / 0.4))
        fr = frame_xform(frames[i], zz, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p)
        fr = (fr.astype(np.float32) * VIGN * TOPGRAD).astype(np.uint8)
        overlay_common(fr, tl)
        # chapter tag (top-left under logo); animates in when it starts
        ch = chapters[si]
        if ch:
            dt = tl - ch[1]; e = ease(dt / 0.35)
            blend(fr, ch[0], 40 - (1 - e) * 60, 330, alpha=e)
        # hook title
        if sg.get("hook"):
            dt = tl - a
            for lay, y, t_in in HOOK:
                d_ = dt - t_in
                if d_ < 0: continue
                blend(fr, lay, (W - lay.width) // 2, y - lay.height // 2 + 60, alpha=ease(d_ / 0.12),
                      scale=1.35 - 0.35 * ease_back(d_ / 0.3))
            if i < 4:   # flash on the very first frames
                fr[:] = (fr.astype(np.float32) * (i / 4) + 255 * (1 - i / 4)).astype(np.uint8)
        # vehicle chip + lower thirds
        if sg.get("vehicle_chip"):
            dt = tl - a
            blend(fr, VCHIP, (W - VCHIP.width) // 2, 300 + (1 - ease(dt / 0.4)) * -40, alpha=ease(dt / 0.4) * (1 - ease((tl - (a + n / FPS - 0.3)) / 0.3)))
        for who, s0, s1 in sg.get("lower", []):
            o0 = a + (s0 - sg["src"][0]); o1 = a + n / FPS + 1.6 if s1 is None else a + (s1 - sg["src"][0])
            if o0 <= tl < o1:
                e = ease((tl - o0) / 0.35) * (1 - ease((tl - (o1 - 0.3)) / 0.3))
                L = LOWER[who]; blend(fr, L, 40 - (1 - e) * 80, 985, alpha=e)
        # highlight quote card (upper area)
        if sg.get("highlight"):
            h0, h1, txt, ic = sg["highlight"]
            o0 = a + h0 - sg["src"][0]; o1 = a + h1 - sg["src"][0] + 0.25
            if o0 <= tl:
                key = ("hl", txt)
                if key not in sub_cache: sub_cache[key] = make_highlight(txt, ic)
                Hm = sub_cache[key]; dt = tl - o0
                al = ease(dt / 0.25) * (1 - ease((tl - (a + n / FPS - 0.22)) / 0.22))
                blend(fr, Hm, (W - Hm.width) // 2, 440, alpha=al, scale=0.8 + 0.2 * ease_back(dt / 0.4))
        if sg.get("stamp"):
            s0, txt = sg["stamp"]; o0 = a + s0 - sg["src"][0]
            if tl >= o0:
                key = ("st", txt)
                if key not in sub_cache: sub_cache[key] = make_stamp(txt)
                St = sub_cache[key]; dt = tl - o0
                sc = 1.6 - 0.6 * ease_back(dt / 0.35)
                blend(fr, St, (W - St.width) // 2, 470, alpha=ease(dt / 0.15), scale=sc)
        # subtitles
        for who, s0, s1, txt in sg["subs"]:
            if s0 <= ts < s1:
                key = (who, txt)
                if key not in sub_cache: sub_cache[key] = make_sub(txt, who)
                sb = sub_cache[key]; dt = ts - s0
                e = ease(dt / 0.18)
                blend(fr, sb, (W - sb.width) // 2, 1290 - sb.height // 2 + (1 - e) * 18, alpha=e)
        last_frame = fr
        emit(fr, tl)
    print(f"seg {si} done ({a:.2f}s)", flush=True)

# ---------------------------------------------------------------- photo beat
TAH = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(TAH)
f1, f2 = font("black", 100), font("b", 44)
for txt, f_, y, col in [("TAHNIAH!", f1, 20, GOLD), ("Ustazah Faridah", font("black", 62), 150, WHITE),
                        ("Selamat memandu Perodua Bezza baharu", f2, 240, WHITE)]:
    tw, th, b = text_size(f_, txt); d.text(((W - tw) // 2 - b[0], y - b[1]), txt, font=f_, fill=col)
TAH = shadowed(TAH, 14, (0, 6), 200)[0]
TOPD = np.ones((H, 1, 1), np.float32); gg = np.linspace(0, 1, 900)[:, None, None]; TOPD[:900] = 0.45 + 0.55 * gg ** 1.2
for i in range(NPH):
    tl = T_PHOTO + i / FPS
    if PREVIEW and not any(abs(p - tl) < 0.5 / FPS for p in previews): continue
    fr = photo_frame(i / FPS, edl.PHOTO_DUR + edl.CTA_DUR, z0=1.0, z1=1.12, cy=0.56)
    fr = (fr.astype(np.float32) * TOPD).astype(np.uint8)
    if i < 7 and last_frame is not None:    # soft flash transition from interview to photo
        w_ = 1 - i / 7
        fr = (fr * (1 - w_ * 0.6) + 255 * w_ * 0.6).astype(np.uint8)
    overlay_common(fr, tl)
    dt = i / FPS
    blend(fr, TAH, (W - TAH.width) // 2, 330 - 40, alpha=ease((dt - 0.2) / 0.4), scale=0.9 + 0.1 * ease_back((dt - 0.2) / 0.5))
    emit(fr, tl)

# ---------------------------------------------------------------- CTA end card
LOGO_B = logo_badge(360)
def ctext(txt, f_, col, maxw=960, lh=None):
    lines = wrap(txt, f_, maxw); lh = lh or int(f_.size * 1.12)
    im = Image.new("RGBA", (W, lh * len(lines) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        tw, th, b = text_size(f_, l); d.text(((W - tw) // 2 - b[0], i * lh - b[1] + 6), l, font=f_, fill=col)
    return shadowed(im, 10, (0, 5), 200)[0]
C_H1 = ctext("IMPIAN NAK MILIKI KERETA PERODUA?", font("black", 84), WHITE, 940, 94)
C_H2 = ctext("Tak tahu nak mula dari mana?", font("b", 50), (235, 235, 235))
C_H3 = ctext("Biar Bang Taf bantu:", font("xb", 52), GOLD)
def bullet(txt):
    f_ = font("b", 42); tw, th, b = text_size(f_, txt)
    w = min(1020, text_size(f_, "Bimbing sehingga kereta selamat diserahkan")[0] + 150); h = 96
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=(14, 14, 16, 205), outline=(255, 255, 255, 50), width=2)
    d.ellipse([22, 18, 82, 78], fill=GOLD + (255,)); im.alpha_composite(icon("check", 44, DARK), (30, 26))
    d.text((106 - b[0], (h - th) // 2 - b[1]), txt, font=f_, fill=WHITE)
    return shadowed(im, 10, (0, 5), 150)[0]
BUL = [bullet("Semak kelayakan pinjaman"), bullet("Uruskan permohonan"),
       bullet("Bimbing sehingga kereta selamat diserahkan")]
# headline banner
fb = font("black", 62); txt = "BANG TAF – CONFIRM LULUS!"; tw, th, b = text_size(fb, txt)
BAN = Image.new("RGBA", (tw + 90, th + 56), (0, 0, 0, 0)); d = ImageDraw.Draw(BAN)
d.rounded_rectangle([0, 0, BAN.width - 1, BAN.height - 1], radius=20, fill=GOLD + (255,))
d.text((45 - b[0], 28 - b[1]), txt, font=fb, fill=DARK); BAN = shadowed(BAN, 14, (0, 8), 160)[0]
fp = font("black", 56); txt = "PM BANG TAF SEKARANG!"; tw, th, b = text_size(fp, txt); ic = 62
BTN = Image.new("RGBA", (tw + ic + 120, th + 64), (0, 0, 0, 0)); d = ImageDraw.Draw(BTN)
d.rounded_rectangle([0, 0, BTN.width - 1, BTN.height - 1], radius=BTN.height // 2, fill=RED + (255,), outline=WHITE + (255,), width=4)
BTN.alpha_composite(icon("chat", ic, WHITE), (44, (BTN.height - ic) // 2))
d.text((44 + ic + 20 - b[0], 32 - b[1]), txt, font=fp, fill=WHITE); BTN = shadowed(BTN, 16, (0, 8), 170)[0]

CTA_GRAD = np.ones((H, 1, 1), np.float32)
yv = np.linspace(0, 1, H)
CTA_GRAD[:, 0, 0] = np.interp(yv, [0, 0.55, 0.64, 0.74, 0.8, 0.9, 1], [0.3, 0.32, 0.85, 0.9, 0.55, 0.35, 0.3])
els = [  # (layer, y, t_in)
    (LOGO_B, 105, 0.15), (C_H1, 440, 0.5), (C_H2, 650, 0.85), (C_H3, 745, 1.1),
    (BUL[0], 835, 1.35), (BUL[1], 945, 1.55), (BUL[2], 1055, 1.75), (BAN, 1525, 2.3), (BTN, 1665, 3.2)]
for i in range(NCTA):
    tl = T_CTA + i / FPS
    if PREVIEW and not any(abs(p - tl) < 0.5 / FPS for p in previews): continue
    tt = edl.PHOTO_DUR + i / FPS
    fr = photo_frame(tt, edl.PHOTO_DUR + edl.CTA_DUR, z0=1.0, z1=1.12, cy=0.56)
    xf = ease(i / 15)
    bg = cv2.GaussianBlur(fr, (0, 0), 0.5 + 2.5 * xf).astype(np.float32)
    bg = bg * (1 - xf + xf * CTA_GRAD)
    fr = bg.astype(np.uint8)
    for k, (lay, y, t_in) in enumerate(els):
        dt = i / FPS - t_in
        if dt < 0: continue
        e = ease(dt / 0.4)
        if k >= 4 and k <= 6:
            blend(fr, lay, (W - lay.width) // 2 + (1 - e) * 120, y, alpha=e)
        elif lay is BTN:
            pulse = 1 + 0.035 * math.sin(max(0, dt - 0.5) * 2 * math.pi * 1.1) * (dt > 0.5)
            blend(fr, lay, (W - lay.width) // 2, y, alpha=e, scale=(0.7 + 0.3 * ease_back(dt / 0.45)) * pulse)
        else:
            blend(fr, lay, (W - lay.width) // 2, y + (1 - e) * 40, alpha=e, scale=0.92 + 0.08 * ease_back(dt / 0.45))
    if i > NCTA - 10:  # gentle fade to black
        fr = (fr.astype(np.float32) * ((NCTA - i) / 10) ** 0.7).astype(np.uint8)
    emit(fr, tl)

if enc:
    enc.stdin.close(); enc.wait()
print("done")
