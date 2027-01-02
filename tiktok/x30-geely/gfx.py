"""Panel infografik 1000x720 (Proton = kuning, Geely = biru). panel(nama, t_mutlak, t_babak) -> RGB."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
K = 2; PW, PH = 1000, 720
BG, CARD, YEL, WHITE, CY, RED, MUT = (11, 30, 72), (22, 48, 104), (246, 201, 45), (255, 255, 255), (96, 204, 255), (235, 64, 64), (160, 178, 214)
NAVY = (8, 26, 64); FD = None
def font(w, s): return ImageFont.truetype(str(Path(FD) / f"Poppins-{w}.ttf"), round(s*K))
def ease(x): x = min(1, max(0, x)); return 1-(1-x)**3
def pop(t, d=.32):
    if t <= 0: return 0
    if t >= d: return 1
    x = t/d-1; return 1+3*x**3+2*x**2
def mix(a, b, q): return tuple(round(u+(v-u)*q) for u, v in zip(a, b))
class D:
    def __init__(s): s.im = Image.new("RGB", (PW*K, PH*K), BG); s.d = ImageDraw.Draw(s.im)
    def rr(s, x, y, w, h, r, fill=None, ol=None, lw=0, sc=1):
        if sc <= .03: return
        cx, cy = x+w/2, y+h/2; w, h = w*sc, h*sc
        s.d.rounded_rectangle([v*K for v in (cx-w/2, cy-h/2, cx+w/2, cy+h/2)], r*K*sc, fill=fill, outline=ol, width=round(lw*K))
    def t(s, x, y, txt, w, size, fill, a="mm", sc=1):
        if size*sc < 3: return
        s.d.text((x*K, y*K), txt, font=font(w, size*sc), fill=fill, anchor=a)
    def poly(s, pts, fill, ol=None, lw=0):
        p = [(x*K, y*K) for x, y in pts]; s.d.polygon(p, fill=fill)
        if ol: s.d.line(p+[p[0], p[1]], fill=ol, width=round(lw*K), joint="curve")
    def c(s, x, y, r, fill, ol=None, lw=0): s.d.ellipse([v*K for v in (x-r, y-r, x+r, y+r)], fill=fill, outline=ol, width=round(lw*K))
    def ln(s, pts, fill, lw): s.d.line([(x*K, y*K) for x, y in pts], fill=fill, width=round(lw*K), joint="curve")
def spline(p, n=10):
    o = []
    for i in range(len(p)-1):
        a, b, c, e = p[max(0, i-1)], p[i], p[i+1], p[min(len(p)-1, i+2)]
        for k in range(n):
            t = k/n; o.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-e[j])*t*t+(3*b[j]-a[j]-3*c[j]+e[j])*t**3) for j in (0, 1)))
    return o+[p[-1]]
# kereta menghadap kanan, tanah y=0, ke atas negatif, panjang ~700
SUV = [(4, -70), (0, -150), (14, -235), (48, -318), (90, -340), (230, -350), (372, -338), (452, -292), (520, -234), (630, -212), (684, -172), (698, -110), (692, -66)]
SWIN = [(74, -240), (104, -312), (230, -322), (362, -312), (432, -270), (482, -230)]
SED = [(4, -66), (0, -130), (14, -190), (80, -206), (150, -262), (230, -288), (330, -286), (410, -250), (486, -196), (620, -178), (684, -142), (698, -96), (692, -62)]
SEWIN = [(132, -200), (182, -250), (240, -268), (324, -266), (384, -240), (444, -196)]
def car(g, x, y, k, body, ol, sedan=False, plat=None, eng=None, glass=(44, 84, 150), pillar=None):
    T = lambda q: [(x+a*k, y+b*k) for a, b in q]
    g.poly(T(spline(SED if sedan else SUV)), body, ol, 5)
    g.poly(T(spline(SEWIN if sedan else SWIN)), glass, ol, 3)
    for px in ((250,) if sedan else (232,)): g.ln(T([(px, -268 if sedan else -322), (px, -198 if sedan else -236)]), ol, 4)
    if eng:
        ex, ey = x+590*k, y-176*k; s = eng.get("s", 1)*k*.78
        g.rr(ex-46*k, ey-33*k, 92*k, 66*k, 11*k, eng["c"], WHITE, 4, s/k/.78)
        if s/k > .3: g.poly([(ex+a*s, ey+b*s) for a, b in ((8, -34), (-22, 6), (-2, 6), (-8, 34), (22, -8), (2, -8))], NAVY)
    if plat: g.rr(x+20*k, y-74*k, 660*k*max(.03, plat[1]), 30*k, 10*k, plat[0], WHITE, 3)
    for wx in (146, 556):
        cx, cy = x+wx*k, y-58*k; g.c(cx, cy, 72*k, BG); g.c(cx, cy, 60*k, (20, 24, 36), ol, 4); g.c(cx, cy, 34*k, MUT)
        for a in range(5): g.ln([(cx, cy), (cx+30*k*math.cos(a*1.2566), cy+30*k*math.sin(a*1.2566))], (20, 24, 36), 5*k)
def tag(g, cx, cy, a, b, col, sc, w=420):
    if sc <= .05: return
    g.rr(cx-w/2, cy-56, w, 112, 22, NAVY, col, 5, sc); g.t(cx, cy-24, a, 600, 27, WHITE, sc=sc); g.t(cx, cy+18, b, 800, 40, col, sc=sc)

def panel(name, ta, tt):
    g = D(); B = 1+.05*math.sin(tt*7)
    if name == "komen":
        for i, (txt, t0) in enumerate((("mmg takde langsung dari geely ke?", -1), ("xde campir tangan luar ke contoh geely", .55))):
            q = ease((tt-t0)/.35); y = 80+i*205+60*(1-q)
            if q <= 0: continue
            g.rr(40, y, 920, 175, 28, WHITE); g.c(118, y+88, 46, (205, 212, 226)); g.c(118, y+74, 17, WHITE); g.d.pieslice([v*K for v in (86, y+94, 150, y+150)], 180, 360, fill=WHITE)
            g.t(190, y+50, "Komen follower", 600, 27, (130, 138, 155), "lm"); g.t(190, y+108, txt, 600, 37, (20, 24, 36), "lm")
        g.t(700, 590, "?", 800, 190*B, YEL)
    elif name == "model":
        for i, (m, t0) in enumerate((("X50", 10.3), ("X70", 11.3), ("X90", 12.35))):
            s = pop(ta-t0); x = 40+i*313; on = ease((ta-14.5)/.3)
            g.rr(x, 70, 294, 400, 30, CARD, mix(MUT, CY, on), 6, s)
            if s > .5: car(g, x+27, 275, .345*s, (34, 66, 128), mix(WHITE, CY, on))
            g.t(x+147, 340, m, 800, 76, WHITE, sc=s)
            q = pop(ta-14.5-i*.08)
            if q: g.rr(x+37, 395, 220, 56, 28, CY, sc=q); g.t(x+147, 423, "GEELY", 800, 32, NAVY, sc=q)
        q = pop(ta-14.6); g.t(715, 590, "Berasaskan", 600, 38, WHITE, sc=q); g.t(715, 640, "model Geely", 800, 48, CY, sc=q)
    elif name == "platform":
        q = ease((ta-19.1)/.6); car(g, 150, 505, 1, (24, 46, 92), MUT, plat=(YEL, q))
        g.t(500, 84, "AMA", 800, 88, YEL, sc=pop(ta-19.15)); tag(g, 720, 610, "Hak milik", "PROTON", YEL, pop(ta-20.4))
    elif name == "enjin":
        p = pop(ta-25.75); car(g, 60, 480, 1, (24, 46, 92), MUT, plat=(YEL, 1), eng=dict(c=CY, s=p*(B if p == 1 else 1)))
        a = pop(ta-26.55); b = pop(ta-29.2)
        tag(g, 710, 112, "Sistem hibrid", "TEKNOLOGI GEELY", CY, a, 480)
        if a == 1: g.ln([(710, 168), (650, 270)], CY, 6)
        tag(g, 715, 600, "Enjin petrol (dilaporkan)", "GEELY JUGAK", CY, b, 480)
        if b == 1: g.ln([(705, 544), (655, 342)], CY, 6)
    elif name == "milik":
        cx, cy, R = 300, 292, 215; a = ease((ta-33.6)/1.2); b = ease((ta-37.3)/1.0); box = [v*K for v in (cx-R, cy-R, cx+R, cy+R)]
        g.c(cx, cy, R, CARD); g.d.pieslice(box, -90, -90+360*.501*max(b, .001), fill=YEL); g.d.pieslice(box, 270-360*.499*max(a, .001), 270, fill=CY)
        g.c(cx, cy, 118, BG); g.t(cx, cy-4, "PROTON", 800, 42, WHITE)
        for y, n, v, c, s in ((70, "GEELY", "49.9%", CY, pop(ta-34.3)), (310, "DRB-HICOM", "50.1%", YEL, pop(ta-38.8))):
            if s: g.rr(560, y, 400, 200, 26, NAVY, c, 5, s); g.t(760, y+56, n, 700, 42, WHITE, sc=s); g.t(760, y+132, v, 800, 88, c, sc=s)
        q = pop(ta-39.95)
        if q: g.rr(560, 545, 400, 84, 42, YEL, sc=q); g.t(760, 587, "Majoriti Malaysia", 700, 36, NAVY, sc=q)
    elif name == "mexico":
        q = ease((ta-44.7)/.8); x = 40+520*q; flip = pop(ta-46.1)
        g.rr(30, 400, 940, 8, 4, MUT)
        g.t(200, 96, "MALAYSIA", 800, 46, YEL); g.t(790, 96, "MEXICO", 800, 46, WHITE, sc=pop(ta-45.2))
        for i in range(4):
            u = (tt*1.6+i/4) % 1; X = 365+u*230; g.ln([(X, 74), (X+20, 96), (X, 118)], mix(BG, YEL, math.sin(math.pi*u)), 9)
        car(g, x, 402, .56, (52, 92, 168), WHITE, True)
        if flip: g.rr(x+60, 172, 270, 60, 30, CY, WHITE, 3, flip); g.t(x+195, 202, "LOGO GEELY", 800, 32, NAVY, sc=flip)
        elif ta > 43.6: s = pop(ta-43.6); g.rr(x+60, 172, 270, 60, 30, YEL, WHITE, 3, s); g.t(x+195, 202, "PROTON SAGA", 800, 32, NAVY, sc=s)
        q = pop(ta-46.3); g.t(715, 500, "Proton yang buat,", 600, 40, WHITE, sc=q); g.t(715, 556, "Geely yang jual", 800, 50, CY, sc=q)
    elif name == "rumus":
        p = pop(ta-50.45); q = ease((ta-49.3)/.5); car(g, 150, 440, 1, (24, 46, 92), MUT, plat=(YEL, q), eng=dict(c=CY, s=p*(B if p == 1 else 1)))
        for X, n, v, c, s in ((530, "Tapak", "PROTON", YEL, pop(ta-49.35)), (800, "Jantung", "ADA GEELY", CY, pop(ta-50.45))): tag(g, X, 590, n, v, c, s, 254 if X < 600 else 268)
    return g.im.resize((PW, PH), Image.LANCZOS)
