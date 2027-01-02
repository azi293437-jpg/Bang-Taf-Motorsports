#!/usr/bin/env python3
"""Bina video TikTok 1080x1920: build.py EP.json ASSETS_DIR VO.mp3 OUT.mp4
ASSETS_DIR: src.mp4, stickers.png, logo.png (dari logo.py), fonts/Poppins-*.ttf
Tambah --semak untuk helaian semakan sahaja (OUT.jpg). Masa babak dan sari kata dalam EP.json ialah saat dalam VO.mp3."""
import json, math, multiprocessing as mp, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
from scipy.signal import butter, sosfilt

SEMAK = "--semak" in sys.argv and (sys.argv.remove("--semak") or True)
EP, A, VO, OUT = json.load(open(sys.argv[1])), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
W, H, FPS, SR = 1080, 1920, 30, 48000
NAVY, NAVY2, YEL, WHITE, RED = (8, 26, 64), (13, 34, 80), (246, 201, 45), (255, 255, 255), (214, 40, 40)
CH, CY = 414, 72
SC = EP["scenes"]
F = lambda w, s: ImageFont.truetype(str(A / f"fonts/Poppins-{w}.ttf"), s)
PX, PY, PW, PH = 40, 530, 1000, 720

# ---------- masa ----------
TOTAL = round(EP["end"]*FPS)/FPS
ST = [round(s["start"]*FPS) for s in SC] + [round(TOTAL*FPS)]
for i, s in enumerate(SC): s["t0"], s["n"] = ST[i]/FPS, ST[i+1]-ST[i]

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
    im = Image.open(A / "logo.png"); return im.resize((w, round(w*im.height/im.width)), Image.LANCZOS)
def icon(name, s=150):
    k = 4; S_ = 100*k; im = Image.new("RGBA", (S_, S_)); d = ImageDraw.Draw(im); P = lambda *v: [(x*k, y*k) for x, y in zip(v[::2], v[1::2])]
    d.ellipse((0, 0, S_-1, S_-1), fill=NAVY); c = WHITE
    if name == "like":
        c = (255, 70, 90); d.ellipse(P(24, 28, 52, 56), fill=c); d.ellipse(P(48, 28, 76, 56), fill=c); d.polygon(P(26.5, 49, 73.5, 49, 50, 78), fill=c); d.rectangle(P(40, 42, 60, 50), fill=c)
    elif name == "follow":
        d.ellipse(P(30, 22, 56, 48), fill=c); d.pieslice(P(20, 52, 66, 102), 180, 360, fill=c); d.rectangle(P(66, 38, 84, 44), fill=YEL); d.rectangle(P(72, 32, 78, 50), fill=YEL)
    elif name == "share":
        d.polygon(P(54, 24, 82, 47, 54, 70), fill=c); d.arc(P(20, 38, 92, 110), 180, 272, fill=c, width=13*k)
    else:
        d.rounded_rectangle(P(22, 26, 78, 66), 14*k, fill=c); d.polygon(P(34, 62, 52, 62, 34, 80), fill=c)
        for x in (37, 50, 63): d.ellipse(P(x-4, 42, x+4, 50), fill=NAVY)
    im = im.resize((s, s), Image.LANCZOS); t = label(name.upper(), F(700, 34), NAVY, None, 6, 4)
    o = Image.new("RGBA", (max(s, t.width), s+t.height)); o.paste(im, ((o.width-s)//2, 0)); o.alpha_composite(t, ((o.width-t.width)//2, s)); return o
BG, RAY, L1, L2 = stripes(NAVY, NAVY2), rays(), logo(270), logo(430)
PMASK = rrect((PW, PH), 34, (255,)*4).getchannel("A"); PEDGE = rrect((PW, PH), 34, (0, 0, 0, 0), YEL, 7)
ICON = {k: icon(k) for k in ("like", "follow", "share", "komen")}
EPL = label(EP["label"], F(700, 44), NAVY, YEL, 26, 12, 30)
PAUSE = rrect((96, 96), 48, (0, 0, 0, 170)); [ImageDraw.Draw(PAUSE).rounded_rectangle(b, 5, fill=WHITE) for b in ((30, 26, 43, 70), (53, 26, 66, 70))]
CREDIT = label("Video: @protoncarsofficial", F(500, 28), (190, 202, 228), None, 10, 4)

# ---------- klip ----------
def clip(c, n):
    """[t, cx, saat, lebar_label]; diperlahankan jika babak lebih panjang. lab_w = lebar label ujian yang ditutup."""
    t0, cx, want, lab_w = (c + [0])[:4]; dl = f"delogo=x=66:y=414:w={lab_w}:h=56," if lab_w else ""
    bl = f"minterpolate=fps={FPS}:mi_mode=blend," if n/FPS/want > 1.15 else f"fps={FPS},"
    cw = round(CH*PW/PH); x = round((1024-cw)*cx); k = max(1.0, n/FPS/want)
    raw = subprocess.check_output(["ffmpeg","-v","error","-threads","2","-ss",str(t0),"-t",str(want),"-i",str(A/"src.mp4"),"-vf",
        f"{dl}crop={cw}:{CH}:{x}:{CY},setpts={k}*(PTS-STARTPTS),{bl}scale={PW+40}:{PH+28}:flags=lanczos,unsharp=5:5:0.6,eq=contrast=1.06:saturation=1.15",
        "-f","rawvideo","-pix_fmt","rgb24","-"])
    a = np.frombuffer(raw, np.uint8).reshape(-1, PH+28, PW+40, 3); out = []
    for j in range(n):
        z = j/max(1, n); ox, oy = round(40*z), round(28*z); out.append(Image.fromarray(a[min(j, len(a)-1)][oy:oy+PH, ox:ox+PW]))
    return out
def freeze(c, n):
    """Bekukan satu frame, zoom ke butiran dan bulatkan. a/b = [x, y, zoom] dalam piksel sumber."""
    raw = subprocess.check_output(["ffmpeg","-v","error","-ss",str(c["t"]),"-i",str(A/"src.mp4"),"-frames:v","1","-vf","eq=contrast=1.06:saturation=1.15","-f","rawvideo","-pix_fmt","rgb24","-"])
    im = Image.frombytes("RGB", (1024, 576), raw).crop((0, CY, 1024, CY+CH)).resize((3072, CH*3), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 80, 2)); out = []
    for j in range(n):
        q = min(1, max(0, (j/FPS-.35)/.7)); q = q*q*(3-2*q); x, y, z = [u+(v-u)*q for u, v in zip(c["a"], c["b"])]; z += .04*j/n
        h = CH/z; w = h*PW/PH; x0 = min(max(0, x-w/2), 1024-w); y0 = min(max(0, y-CY-h/2), CH-h); s = PW/w
        fr = im.resize((PW, PH), Image.BILINEAR, box=(x0*3, y0*3, (x0+w)*3, (y0+h)*3))
        if q > .6:
            rx, ry, rw, rh = c["ring"]; g = pop((j/FPS-.8), .3); X, Y, a, b = (rx-x0)*s, (ry-CY-y0)*s, rw*s*g, rh*s*g
            if a > 8:
                o = Image.new("RGBA", (PW*2, PH*2)); ImageDraw.Draw(o).ellipse(((X-a)*2, (Y-b)*2, (X+a)*2, (Y+b)*2), outline=YEL+(255,), width=16); o = o.resize((PW, PH), Image.LANCZOS); fr.paste(o, (0, 0), o)
        fr.paste(PAUSE, (PW-126, 28), PAUSE); out.append(fr)
    return out
CUTS = []
sys.path.insert(0, str(Path(__file__).parent)); import gfx; gfx.FD = A/'fonts'
for s in SC:
    s["st"] = sticker(s["sticker"], 330 if "cta" in s else 350)
    s["caps"] = [(t, caption(c)) for c, t in s["cap"]]
    if "cta" in s: continue
    s["t1"] = label(s["title"][0], fit(s["title"][0], 700, 100, 960), WHITE)
    s["t2"] = label(s["title"][1], fit(s["title"][1], 700, 100, 880), WHITE if s.get("warn") else NAVY, RED if s.get("warn") else YEL, 44, 14)
    if "note" in s: s["nt"] = label(s["note"], F(600, 32), WHITE, (43, 74, 150), 28, 10, 30)
    s["cr"] = label(s.get("src", ""), F(500, 28), (190, 202, 228), None, 10, 4) if "gfx" in s else CREDIT
    if "gfx" in s: continue
    d = [c["d"] if isinstance(c, dict) else c[2] for c in s["clips"]]; e = [round(s["n"]*sum(d[:k])/sum(d)) for k in range(len(d)+1)]
    s["cut"] = e; CUTS += [s["t0"]+x/FPS for x in e[:-1]]
def load(s):
    if "gfx" in s: s["fr"] = [gfx.panel(s["gfx"], s["t0"]+j/FPS, j/FPS) for j in range(s["n"])]; return
    s["fr"] = [f for c, a, b in zip(s.get("clips", []), s.get("cut", []), s.get("cut", [])[1:]) for f in (freeze(c, b-a) if isinstance(c, dict) else clip(c, b-a))]

# ---------- frame ----------
def frame(s, j):
    tt = j/FPS
    if "cta" in s:
        fr = RAY.copy(); paste(fr, label("KOMEN", F(800, 150), NAVY), 540, 300, pop(tt+.12))
        paste(fr, label(s["cta"], fit(s["cta"], 800, 180, 800), YEL, NAVY, 60, 36, 46), 540, 520, pop(tt-.12)*(1+.025*math.sin(tt*7)), 2)
        bar = rrect((760, 128), 64, WHITE, NAVY, 8); d = ImageDraw.Draw(bar)
        d.ellipse((26, 26, 102, 102), fill=(43, 74, 150)); d.ellipse((52, 40, 76, 64), fill=WHITE); d.pieslice((40, 68, 88, 112), 180, 360, fill=WHITE)
        k = int(max(0, tt-.6)*9); d.text((128, 30), s.get("type", s["cta"])[:k] + ("|" if int(tt*3) % 2 else ""), font=F(700, 50), fill=NAVY)
        d.ellipse((658, 22, 742, 106), fill=NAVY); d.line((700, 86, 700, 44), fill=WHITE, width=8); d.line((680, 62, 700, 42, 720, 62), fill=WHITE, width=8, joint="curve")
        paste(fr, bar, 540, 745, pop(tt-.3))
        for k, (nm, ti) in enumerate(sorted(s["icons"].items(), key=lambda v: v[1])):
            u = s["t0"]+tt-ti; paste(fr, ICON[nm], 192+232*k, 950, pop(u)*(1+(.12*math.exp(-u*3)*abs(math.sin(u*9)) if u > .3 else 0)))
        paste(fr, L2, 300, 1255, pop(tt-.35)); st = s["st"]
        q = pop(tt-.4); fr.paste(st, (round(785-st.width/2+600*(1-q)), 1424-st.height), st)
        cy = 1450
    else:
        fr = BG.copy(); fr.paste(L1, (48, 62), L1); fr.paste(EPL, (1032-EPL.width, 100), EPL)
        fr.paste(s["fr"][j], (PX, PY), PMASK); fr.paste(PEDGE, (PX, PY), PEDGE)
        first = s is SC[0]; o = 1 if first else 0
        paste(fr, s["t1"], 540, 285, pop(tt+o)); paste(fr, s["t2"], 540, 425, pop(tt-s.get("reveal", .1)+o))
        if "nt" in s: paste(fr, s["nt"], 540, PY+4, pop(tt-s.get("reveal", 0)-.35))
        st = s["st"]; q = pop(tt-.15+o); bob = 6*math.sin(tt*5)
        if q: fr.paste(st, (round(70 - 420*(1-q)), round(1412-st.height+bob+6)), st)
        cy = 1452; cr = s["cr"]; fr.paste(cr, ((W-cr.width)//2, 1512), cr)
    t, im = [c for c in s["caps"] if c[0] <= s["t0"]+tt+.02 or c is s["caps"][0]][-1]; ct = s["t0"]+tt-t
    paste(fr, im, 540, cy, .9+.1*max(0, ct)/.1 if (ct < .1 and j) else 1)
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
    raw = subprocess.check_output(["ffmpeg","-v","error","-i",VO,"-ac","1","-ar",str(SR),"-f","f32le","-"])
    add(vo, 0, np.frombuffer(raw, np.float32), 1); vo *= .85/abs(vo).max()
    env = nd.uniform_filter1d(np.minimum(1, nd.maximum_filter1d(abs(vo), SR//8)*8), SR//8)
    mix = vo + (bed*.30 + fx*.35)*(1-.6*env)
    fade = np.ones(N); e = int(TOTAL*SR); fade[e-SR//2:e] = np.linspace(1, 0, SR//2); fade[e:] = 0
    mix = np.tanh(mix*fade)[:e]; mix *= .89/abs(mix).max()
    with wave.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix*32767).astype("<i2").tobytes())

def render(a):
    i, td = a; s = SC[i]; load(s); f = f"{td}/{i:02d}.mp4"
    p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","fast","-crf","18","-threads","2","-pix_fmt","yuv420p","-video_track_timescale","15360",f], stdin=subprocess.PIPE)
    for j in range(s["n"]): p.stdin.write(frame(s, j).tobytes())
    p.stdin.close(); assert p.wait() == 0

def stills(i):
    s = SC[i]; load(s); m = [s["n"]//3, s["n"]*5//6]; return [frame(s, j).resize((270, 480), Image.LANCZOS) for j in (m if "gfx" not in s else m+[s["n"]-3])]
if SEMAK:
    with mp.get_context("fork").Pool() as pool: ims = sum(pool.map(stills, range(len(SC)), 1), [])
    o = Image.new("RGB", (270*10, 480*math.ceil(len(ims)/10))); [o.paste(x, (k % 10*270, k//10*480)) for k, x in enumerate(ims)]; o.save(OUT); sys.exit()

with tempfile.TemporaryDirectory() as td:
    with mp.get_context("fork").Pool() as pool:
        r = pool.map_async(render, [(i, td) for i in range(len(SC))], 1); audio(td+"/a.wav"); r.get()
    Path(td+"/l.txt").write_text("".join(f"file '{td}/{i:02d}.mp4'\n" for i in range(len(SC))))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",td+"/l.txt","-i",td+"/a.wav","-map","0:v","-map","1:a","-c:v","copy",
        "-c:a","aac","-b:a","192k","-ac","2","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-movflags","+faststart","-shortest",OUT], check=True)
print(f"{OUT}: {TOTAL:.1f}s")
