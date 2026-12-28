#!/usr/bin/env python3
"""Bina video TikTok 1080x1920. build.py ASSETS_DIR OUT.mp4 [VO_DIR]
ASSETS_DIR: src.mp4, stickers.png, logo.jpg, fonts/Poppins-*.ttf
VO_DIR (pilihan): 01.mp3 .. 10.mp3; panjang setiap babak ikut audio."""
import json, math, multiprocessing as mp, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
from scipy.signal import butter, sosfilt

A, OUT = Path(sys.argv[1]), sys.argv[2]
VO = Path(sys.argv[3]) if len(sys.argv) > 3 else None
W, H, FPS, SR = 1080, 1920, 30, 48000
NAVY, NAVY2, YEL, WHITE = (8, 26, 64), (13, 34, 80), (246, 201, 45), (255, 255, 255)
SC = json.load(open(Path(__file__).parent / "scenes.json"))["scenes"]
F = lambda w, s: ImageFont.truetype(str(A / f"fonts/Poppins-{w}.ttf"), s)
PX, PY, PW, PH = 40, 530, 1000, 720

# ---------- masa ----------
def dur(p):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(p)]))
def vofile(i):
    for e in ("mp3", "wav"):
        p = VO / f"{i+1:02d}.{e}"
        if p.exists(): return p
    sys.exit(f"VO tiada: {i+1:02d}")
t = 0.0
for i, s in enumerate(SC):
    s["vlen"] = dur(vofile(i)) if VO else max(1.7, len(" ".join(s["cap"])) / 14.5)
    s["t0"], s["len"] = t, round((s["vlen"] + (1.3 if "cta" in s else 0.3)) * FPS) / FPS
    t += s["len"]
TOTAL = t

# ---------- stiker: isi lubang + garis putih ----------
REG = dict(thumbs=(0,0,345,340), arms=(388,0,738,340), think=(714,0,1092,340), shock=(1098,0,1536,340),
           laugh=(0,340,345,664), point=(372,340,700,664), list=(1140,340,1536,664),
           facepalm=(0,670,384,1024), shrug=(370,670,752,1024), bulb=(730,670,1112,1024), fist=(1092,670,1536,1024))
sheet = np.array(Image.open(A / "stickers.png").convert("RGBA"))
lab, n = nd.label(sheet[..., 3] > 110)
boxes = nd.find_objects(lab); areas = np.bincount(lab.ravel())
def sticker(name, h):
    x0, y0, x1, y1 = REG[name]
    ids = [i+1 for i, b in enumerate(boxes) if areas[i+1] > 60 and b[1].start >= x0 and b[1].stop <= x1 and b[0].start >= y0 and b[0].stop <= y1]
    m = nd.binary_fill_holes(np.isin(lab, ids))
    ys, xs = np.where(m); pad = 14
    m = np.pad(m[ys.min():ys.max()+1, xs.min():xs.max()+1], pad)
    rgb = np.pad(sheet[ys.min():ys.max()+1, xs.min():xs.max()+1, :3], ((pad,)*2, (pad,)*2, (0,)*2))
    dist = nd.distance_transform_edt(~m)
    out = np.where(m[..., None], rgb, 255).astype(np.uint8)
    al = (np.clip(9 - dist, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(np.dstack([out, al]))
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)

# ---------- helper ----------
def rrect(size, r, fill, outline=None, w=0):
    S = 2; im = Image.new("RGBA", (size[0]*S, size[1]*S))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, size[0]*S-1, size[1]*S-1), r*S, fill=fill, outline=outline, width=w*S)
    return im.resize(size, Image.LANCZOS)
def fit(text, w, size, maxw):
    while F(w, size).getlength(text) > maxw: size -= 2
    return F(w, size)
def label(text, font, fg, bg=None, px=40, py=10, r=18):
    l, tp, rr, b = font.getbbox(text); asc, desc = font.getmetrics(); cap = font.getbbox("H")
    ch = cap[3] - cap[1]; w = round(font.getlength(text)) + 2*px; h = ch + 2*py + round(ch*.5)
    im = rrect((w, h), r, bg) if bg else Image.new("RGBA", (w, h))
    ImageDraw.Draw(im).text((px, (h-ch)//2 - cap[1]), text, font=font, fill=fg); return im
def caption(text):
    parts = text.split("*"); plain = "".join(parts); f = fit(plain, 700, 50, 900)
    cap = f.getbbox("H"); ch = cap[3]-cap[1]; w = round(f.getlength(plain))+64; h = 88
    im = rrect((w, h), 18, (6, 14, 34, 240)); d = ImageDraw.Draw(im); x = 32
    for k, p in enumerate(parts):
        d.text((x, (h-ch)//2-cap[1]), p, font=f, fill=YEL if k % 2 else WHITE); x += f.getlength(p)
    return im
def paste(fr, im, cx, cy, sc=1.0, rot=0):
    if sc <= 0.02: return
    if abs(sc-1) > .004: im = im.resize((max(1, round(im.width*sc)), max(1, round(im.height*sc))), Image.BILINEAR)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    fr.paste(im, (round(cx-im.width/2), round(cy-im.height/2)), im)
def pop(t, d=.32):
    if t <= 0: return 0
    if t >= d: return 1
    x = t/d - 1; c = 2.0
    return 1 + (c+1)*x**3 + c*x**2

# ---------- latar, logo ----------
def stripes(a, b):
    y, x = np.mgrid[0:H, 0:W]; m = ((x + y*.45) % 240 < 90)
    return Image.fromarray(np.where(m[..., None], b, a).astype(np.uint8))
def rays():
    y, x = np.mgrid[0:H, 0:W]; an = np.arctan2(y-900, x-540); m = (np.floor(an/(math.pi/12)) % 2 == 0)
    return Image.fromarray(np.where(m[..., None], (250, 212, 78), YEL).astype(np.uint8))
def logo(w):
    im = Image.open(A / "logo.jpg").convert("RGB").crop((34, 6, 354, 194)); h = round(w*im.height/im.width)
    im = im.resize((w, h), Image.LANCZOS); m = rrect((w, h), 16, (255,)*4).getchannel("A"); im = im.convert("RGBA"); im.putalpha(m)
    im.alpha_composite(rrect((w, h), 16, (0, 0, 0, 0), YEL, 4)); return im
BG, RAY, L1, L2 = stripes(NAVY, NAVY2), rays(), logo(200), logo(350)
PMASK = rrect((PW, PH), 34, (255,)*4).getchannel("A"); PEDGE = rrect((PW, PH), 34, (0, 0, 0, 0), YEL, 7)
CREDIT = label("Video: @protoncarsofficial", F(500, 28), (190, 202, 228), None, 10, 4)

# ---------- klip ----------
def clip(t0, cx, want, lab_w, n):
    """want = saat sumber ada; diperlahankan jika babak lebih panjang. lab_w = lebar label ujian yang ditutup."""
    dl = f"delogo=x=66:y=414:w={lab_w}:h=56," if lab_w else ""
    cw = round(430*PW/PH); x = round((1024-cw)*cx); k = max(1.0, n/FPS/want)
    raw = subprocess.check_output(["ffmpeg","-v","error","-ss",str(t0),"-t",str(want),"-i",str(A/"src.mp4"),"-vf",
        f"{dl}crop={cw}:430:{x}:72,setpts={k}*(PTS-STARTPTS),fps={FPS},scale={PW+40}:{PH+28}:flags=lanczos,unsharp=5:5:0.6,eq=contrast=1.06:saturation=1.15",
        "-f","rawvideo","-pix_fmt","rgb24","-"])
    a = np.frombuffer(raw, np.uint8).reshape(-1, PH+28, PW+40, 3)
    return [a[min(j, len(a)-1)] for j in range(n)]
CUTS = []
for s in SC:
    s["n"] = round(s["len"]*FPS); s["st"] = sticker(s["sticker"], 400 if "cta" in s else 350)
    s["caps"] = [caption(c) for c in s["cap"]]
    ln = [len(c) for c in s["cap"]]; s["sw"] = s.get("sw") or s["vlen"]*ln[0]/sum(ln)
    if "cta" in s: continue
    s["t1"] = label(s["title"][0], fit(s["title"][0], 700, 100, 960), WHITE)
    s["t2"] = label(s["title"][1], fit(s["title"][1], 700, 100, 880), NAVY, YEL, 44, 14)
    if "note" in s: s["nt"] = label(s["note"], F(600, 32), WHITE, (43, 74, 150), 28, 10, 30)
    tw = sum(c[2] for c in s["clips"]); left = s["n"]; s["fr"] = []
    for k, c in enumerate(s["clips"]):
        m = left if k == len(s["clips"])-1 else round(s["n"]*c[2]/tw); left -= m
        CUTS.append(s["t0"] + len(s["fr"])/FPS); s["fr"] += clip(*(c + [0])[:4], m)

# ---------- frame ----------
def frame(s, j):
    tt = j/FPS
    if "cta" in s:
        fr = RAY.copy(); paste(fr, label("KOMEN", F(800, 170), NAVY), 540, 350, pop(tt+.12))
        paste(fr, label(s["cta"], F(800, 210), YEL, NAVY, 110, 44, 46), 540, 610, pop(tt-.12)*(1+.025*math.sin(tt*7)), 2)
        bar = rrect((760, 128), 64, WHITE, NAVY, 8); d = ImageDraw.Draw(bar)
        d.ellipse((26, 26, 102, 102), fill=(43, 74, 150)); d.ellipse((52, 40, 76, 64), fill=WHITE); d.pieslice((40, 68, 88, 112), 180, 360, fill=WHITE)
        k = int(max(0, tt-.6)*6); d.text((128, 30), s["cta"][:k] + ("|" if int(tt*3) % 2 else ""), font=F(700, 50), fill=NAVY)
        d.ellipse((658, 22, 742, 106), fill=NAVY); d.line((700, 86, 700, 44), fill=WHITE, width=8); d.line((680, 62, 700, 42, 720, 62), fill=WHITE, width=8, joint="curve")
        paste(fr, bar, 540, 870, pop(tt-.3)); paste(fr, L2, 260, 1210, pop(tt-.35)); st = s["st"]
        q = pop(tt-.4); fr.paste(st, (round(715-st.width/2+600*(1-q)), 1424-st.height), st)
        cy = 1450
    else:
        fr = BG.copy(); fr.paste(L1, (60, 80), L1)
        z = min(1, j/max(1, s["n"])); a = s["fr"][j]; ox, oy = round(40*z), round(28*z)
        fr.paste(Image.fromarray(a[oy:oy+PH, ox:ox+PW]), (PX, PY), PMASK); fr.paste(PEDGE, (PX, PY), PEDGE)
        first = s is SC[0]; o = 1 if first else 0
        paste(fr, s["t1"], 540, 285, pop(tt+o)); paste(fr, s["t2"], 540, 425, pop(tt-.1+o))
        if "nt" in s: paste(fr, s["nt"], 540, PY+4, pop(tt-.35))
        st = s["st"]; q = pop(tt-.15+o); bob = 6*math.sin(tt*5)
        if q: fr.paste(st, (round(70 - 420*(1-q)), round(1412-st.height+bob+6)), st)
        cy = 1452; fr.paste(CREDIT, ((W-CREDIT.width)//2, 1512), CREDIT)
    c = 0 if tt < s["sw"] else 1; ct = tt - (s["sw"] if c else 0)
    paste(fr, s["caps"][c], 540, cy, .9+.1*min(1, ct/.1) if (ct < .1 and j) else 1)
    if j < 3 and s is not SC[0]: fr = Image.blend(fr, Image.new("RGB", (W, H), WHITE), (.45, .25, .1)[j])
    return fr

# ---------- audio ----------
def audio(path):
    N = int(TOTAL*SR)+SR//2; bed = np.zeros(N); fx = np.zeros(N); vo = np.zeros(N); r = np.random.default_rng(7)
    def add(b, t, x, g): i = int(t*SR); x = x[:max(0, N-i)]; b[i:i+len(x)] += g*x
    T = lambda d: np.arange(int(d*SR))/SR
    k = T(.35); kick = np.sin(2*np.pi*(48*k+30*(1-np.exp(-k*32))/7))*np.exp(-k*11)
    h = T(.06); hat = sosfilt(butter(4, 7000, "hp", fs=SR, output="sos"), r.normal(size=len(h)))*np.exp(-h*75)
    c = T(.18); clap = sosfilt(butter(2, [900, 4500], "bp", fs=SR, output="sos"), r.normal(size=len(c)))*np.exp(-c*26)
    beat = 60/112; roots = [41.2, 41.2, 49.0, 36.7]
    for b in range(int(TOTAL/beat)):
        tb = b*beat; add(bed, tb, kick, .8)
        if b % 2: add(bed, tb, clap, .28)
        for q in (0, .5): add(bed, tb+q*beat, hat, .10 if q else .05)
        f0 = roots[(b//4) % 4]
        for q in (0, .5, .75):
            d = T(beat*.24); add(bed, tb+q*beat, np.tanh(2.2*np.sin(2*np.pi*f0*2*d))*np.exp(-d*7)*np.minimum(1, d*300), .23)
    w = T(.45); wh = r.normal(size=len(w)); lo = sosfilt(butter(2, [500, 3500], "bp", fs=SR, output="sos"), wh)*np.sin(np.pi*w/.45)**3
    im = T(.7); imp = np.sin(2*np.pi*(38*im+4*(1-np.exp(-im*18))))*np.exp(-im*6)
    for s in SC:
        add(fx, max(0, s["t0"]-.25), lo, .30); add(fx, s["t0"], imp, .7)
    for x in CUTS: add(fx, max(0, x-.05), lo[::3], .10)
    if VO:
        for i, s in enumerate(SC):
            raw = subprocess.check_output(["ffmpeg","-v","error","-i",str(vofile(i)),"-ac","1","-ar",str(SR),"-f","f32le","-"])
            add(vo, s["t0"]+.05, np.frombuffer(raw, np.float32), 1)
        vo *= .85/max(1e-6, abs(vo).max())
        env = nd.uniform_filter1d(np.minimum(1, nd.maximum_filter1d(abs(vo), SR//8)*8), SR//8)
        mix = vo + (bed*.30 + fx*.35)*(1-.6*env)
    else: mix = bed*.55 + fx*.6
    fade = np.ones(N); e = int(TOTAL*SR); fade[e-SR//2:e] = np.linspace(1, 0, SR//2); fade[e:] = 0
    mix = np.tanh(mix*fade)[:e]; mix *= .89/abs(mix).max()
    with wave.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix*32767).astype("<i2").tobytes())

def render(a):
    i, td = a; s = SC[i]; f = f"{td}/{i:02d}.mp4"
    p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","medium","-crf","19","-threads","2","-pix_fmt","yuv420p","-video_track_timescale","15360",f], stdin=subprocess.PIPE)
    for j in range(s["n"]): p.stdin.write(frame(s, j).tobytes())
    p.stdin.close(); assert p.wait() == 0

with tempfile.TemporaryDirectory() as td:
    with mp.get_context("fork").Pool() as pool:
        r = pool.map_async(render, [(i, td) for i in range(len(SC))], 1); audio(td+"/a.wav"); r.get()
    Path(td+"/l.txt").write_text("".join(f"file '{td}/{i:02d}.mp4'\n" for i in range(len(SC))))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",td+"/l.txt","-i",td+"/a.wav","-map","0:v","-map","1:a","-c:v","copy",
        "-c:a","aac","-b:a","192k","-ac","2","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-movflags","+faststart","-shortest",OUT], check=True)
print(f"{OUT}: {TOTAL:.1f}s", "dengan VO" if VO else "tanpa VO")
