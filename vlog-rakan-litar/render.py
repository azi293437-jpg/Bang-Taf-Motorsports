import cv2, numpy as np, sys, subprocess, math, os, functools
from PIL import Image, ImageDraw, ImageFont
from edl import *
from extract import path
cv2.setNumThreads(1)
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
FN = dict(anton='anton-latin-400-normal', mb='montserrat-latin-900-italic', mark='permanent-marker-latin-400-normal', bebas='bebas-neue-latin-400-normal', m8='montserrat-latin-800-normal')
Y, R, WH, BK, PU = (255, 230, 0), (255, 40, 48), (255, 255, 255), (10, 10, 14), (92, 40, 190)
@functools.lru_cache(None)
def font(n, s): return ImageFont.truetype(f'{FD}/{FN[n]}.ttf', s)

# ---------- sprite ----------
def fin(im):
    a = np.asarray(im).astype(np.float32); al = a[:, :, 3:]/255
    return np.dstack([a[:, :, 2::-1]*al, al*255]).astype(np.float32)   # BGR premultiplied + A
@functools.lru_cache(4096)
def txt(t, f, size, fill=WH, stroke=0, sc=BK, box=None, pad=(26, 12), skew=0., shadow=True, outline=False, tr=0):
    F = font(f, size); l, tp, r, b = F.getbbox(t, stroke_width=stroke)
    asc, desc = F.getmetrics(); h = asc+desc if box is None else int(size*.98)
    w = r-l; m = 24
    iw, ih = w+2*pad[0]+2*m, h+2*pad[1]+2*m
    im = Image.new('RGBA', (iw, ih), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ty = m+pad[1] if box is None else (ih-(b-tp))//2-tp
    if shadow and box is None:
        d.text((m+pad[0]-l+5, ty+8), t, font=F, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
    if box is not None:
        d.rectangle((m+7, m+9, iw-m+7, ih-m+9), fill=(0, 0, 0, 120)); d.rectangle((m, m, iw-m, ih-m), fill=box+(255,))
    if outline: d.text((m+pad[0]-l, ty), t, font=F, fill=(0, 0, 0, 0), stroke_width=4, stroke_fill=fill+(255,)); d.text((m+pad[0]-l, ty), t, font=F, fill=(0, 0, 0, 0))
    else: d.text((m+pad[0]-l, ty), t, font=F, fill=fill+(255,), stroke_width=stroke, stroke_fill=sc+(255,))
    if skew: 
        e = int(abs(skew)*ih); im = im.transform((iw+e, ih), Image.AFFINE, (1, skew, -e if skew > 0 else 0, 0, 1, 0), Image.BICUBIC)
    return fin(im)
def put(fr, sp, cx, cy, s=1., rot=0., op=1., sx=1.):
    if s <= .01 or op <= .01: return
    h, w = sp.shape[:2]
    c, n = math.cos(math.radians(rot))*s, math.sin(math.radians(rot))*s
    bw, bh = int(abs(w*c*sx)+abs(h*n))+4, int(abs(w*n*sx)+abs(h*c))+4
    if s == 1 and rot == 0 and sx == 1: q = sp; bw, bh = w, h
    else:
        M = np.float32([[c*sx, -n, bw/2-(c*sx*w/2-n*h/2)], [n*sx, c, bh/2-(n*sx*w/2+c*h/2)]])
        q = cv2.warpAffine(sp, M, (bw, bh), flags=cv2.INTER_LINEAR if s > .6 else cv2.INTER_AREA)
    x0, y0 = int(round(cx-bw/2)), int(round(cy-bh/2)); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0+bw), min(H, y0+bh)
    if X1 <= X0 or Y1 <= Y0: return
    q = q[Y0-y0:Y1-y0, X0-x0:X1-x0]; roi = fr[Y0:Y1, X0:X1]
    roi[:] = np.clip(roi*(1-q[:, :, 3:]*(op/255))+q[:, :, :3]*op, 0, 255)
eo = lambda x: 1-(1-min(max(x, 0), 1))**3
def pop(x, d=7):       # overshoot
    x = min(max(x/d, 0), 1); return 1+2.2*(x-1)**3+1.2*(x-1)**2 if x < 1 else 1.
def life(f, a, b, i=6, o=5):
    """(skala masuk, opacity) untuk elemen hidup antara a..b"""
    if f < a or f >= b: return None
    return pop(f-a+1, i), min(1, (b-f)/o)

# ---------- trek visual rata ----------
SEG = []
for i, p in enumerate(V): SEG.append(dict(f0=p['t'], f1=p['t']+p['n'], c=p, off=0, tr=p['tr']))
for c in COV:
    a, b = c['t'], c['t']+c['n']; new = []
    for s in SEG:
        if s['f1'] <= a or s['f0'] >= b: new.append(s); continue
        if s['f0'] < a: new.append({**s, 'f1': a})
        if s['f1'] > b: new.append({**s, 'f0': b, 'off': s['off']+b-s['f0'], 'tr': 'flash' if s['f0'] < a and c['n'] > 50 else None})
    new.append(dict(f0=a, f1=b, c=c, off=0, tr=c['tr'])); SEG = sorted(new, key=lambda s: s['f0'])
for x, y in zip(SEG, SEG[1:]): assert x['f1'] == y['f0'], (x, y)
OUTL = dict(whipL=5, whipR=5, zoom=5, spin=5, glitch=3); INL = dict(whipL=8, whipR=8, zoom=8, spin=8, glitch=7, flash=8, shutter=8)

CAR = {1872, 1874, 1877, 1889, 1891, 1893, 1894, 1900, 1901, 1902, 1903, 1904, 1905}
class Reader:
    def __init__(s): s.p = None
    def get(s, p, i):
        if p != s.p: s.cap = cv2.VideoCapture(p); s.p = p; s.i = -1; s.fr = None
        if i < s.i: s.cap.set(cv2.CAP_PROP_POS_FRAMES, i); s.i = i-1
        while s.i < i:
            ok, f = s.cap.read(); s.i += 1
            if ok: s.fr = f
        return s.fr
RD = Reader()
def warp(im, s=1., dx=0., dy=0., rot=0., cy=.5, flag=cv2.INTER_LINEAR, cx=.5):
    if abs(s-1) < 1e-4 and dx == 0 and dy == 0 and rot == 0: return im
    M = cv2.getRotationMatrix2D((W*cx, H*cy), rot, s); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(im, M, (W, H), flags=flag, borderMode=cv2.BORDER_REFLECT_101)
def move(im, tr, e, sign):
    """e: 0 tenang .. 1 paling laju; sign -1 keluar, +1 masuk"""
    if tr in ('whipL', 'whipR'):
        d = (1 if tr == 'whipL' else -1)*sign
        im = warp(im, 1+.12*e, dx=d*W*.95*e); k = int(20+260*e)
        return cv2.blur(im, (k, 1)) if e > .03 else im
    sm = cv2.resize(im, (W//2, H//2), interpolation=cv2.INTER_AREA)
    acc = np.zeros(sm.shape, np.float32); n = 6
    for j in range(n):
        q = e*(1+.22*(j/(n-1)-.5))
        if tr == 'zoom': s, r = (1+1.6*q, 0) if sign < 0 else (1+.9*q, 0)
        else: s, r = 1+.7*q, -sign*100*q
        M = cv2.getRotationMatrix2D((W/4, H/4), r, s); acc += cv2.warpAffine(sm, M, (W//2, H//2), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    b = cv2.resize((acc/n).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    return b if e > .12 else cv2.addWeighted(b, e/.12, im, 1-e/.12, 0)
def glitch(im, e, seed):
    g = np.random.default_rng(seed); k = int(10+46*e); o = im.copy()
    o[:, :, 2] = np.roll(im[:, :, 2], k, 1); o[:, :, 0] = np.roll(im[:, :, 0], -k, 1)
    for _ in range(int(4+12*e)):
        y = g.integers(0, H-60); h = g.integers(14, 150); o[y:y+h] = np.roll(o[y:y+h], int(g.integers(-220, 220)*e), 1)
    if g.random() < .5: y = g.integers(0, H-200); o[y:y+g.integers(20, 90)] = (48, 40, 255) if g.random() < .5 else (0, 230, 255)
    return o
def checker(fr, x):
    """x: -1..1, penuh pada 0. Sapuan bendera petak pepenjuru."""
    n, c = 8, W//8
    for r in range(-1, H//c+2):
        for q in range(n):
            d = (q+r*.55)/(n+8); s = np.clip((1-abs(x))*2.6-(d if x < 0 else 1-d)*1.3, 0, 1)
            if x > 0: s = np.clip((1-x)*2.6-d*1.3 if False else (1-x)*2.6-(1-d)*1.3, 0, 1)
            if s <= 0: continue
            h = c*s/2+1; X, Yy = (q+.5)*c, (r+.5)*c
            col = (14, 10, 10) if (q+r) % 2 else (245, 245, 245)
            if (q+r) % 9 == 0: col = (48, 40, 255)
            cv2.rectangle(fr, (int(X-h), int(Yy-h)), (int(X+h), int(Yy+h)), col, -1)

MT = {}
def matte(j, i):
    if j not in MT: MT[j] = np.load(f'{WORK}/work/matte/{j}.npy')
    m = MT[j][min(i, len(MT[j])-1)]
    return cv2.GaussianBlur(cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 3)

# ---------- grafik ----------
def tape(fr, f, a, b, t, x=None, y=250, rot=-3, box=Y, fill=BK, size=50, f_='mb'):
    l = life(f, a, b)
    if l: sp = txt(t, f_, size, fill, box=box); put(fr, sp, W/2 if x is None else x, y, l[0], rot, l[1])
def big(fr, f, a, b, t, y, size, fill=WH, rot=0, fnt='anton', stroke=0, outline=False, x=None, i=6, o=5):
    l = life(f, a, b, i, o)
    if l: put(fr, txt(t, fnt, size, fill, stroke, outline=outline), W/2 if x is None else x, y, l[0], rot, l[1])
def fit(t, fnt, w):
    s = 100; b = font(fnt, s).getbbox(t); return int(s*w/(b[2]-b[0]))
CARD = {'otw': ('5:06 PM', 'OTW SEPANG'), 'pit': ('5:23 PM', 'PIT LANE'), 'masuk': ('5:47 PM', 'MASUK TRACK'), 'tut': ('6:32 PM', 'LAUNCH MODE'), 'f1': ('6:53 PM', 'PIT BUILDING'), 'malam': ('7:27 PM', 'SESI MALAM')}
BEH = {'show': ('4:22 PM', 'MISI', 330), 'rev': ('6:39 PM', 'REVIEW', 330), 'cta': (None, 'NAK S70?', 290)}
def behind(fr, f):
    """Tajuk gergasi di belakang kepala"""
    for j, (tm, a, b) in BEH.items():
        t = f-T(j)
        if 0 <= t < 58:
            bg = fr.copy(); o = min(1, (58-t)/6)
            put(bg, txt(a, 'anton', fit(a, 'anton', 1000 if j != 'show' else 640), WH if j == 'rev' else Y, shadow=False), W/2 if j != 'show' else 360, b+(1-eo((t-4)/10))*420, 1, 0, o if t > 4 else 0)
            p = V[NAME[j]]
            if t < p['n']:
                m = warp(matte(j, t), zval(p, t), flag=cv2.INTER_LINEAR)[:, :, None].astype(np.float32)/255
                fr[:] = (fr*m+bg*(1-m)).astype(np.uint8)
            else: fr[:] = bg
            if tm: tape(fr, f, T(j)+12, T(j)+58, tm+('  ·  SHOWROOM' if j == 'show' else '  ·  S70 RS'), x=330, y=1150, rot=-4, size=48)
def zval(p, i):
    a, b = p['z']; return a+(b-a)*i/max(1, p['n'])
SPD = [(0, 0), (16.5, 2), (46.5, 16), (76.5, 35), (106.5, 48), (137, 63), (167, 73), (197, 82), (227, 92), (257, 100), (285, 100)]
CAP = captions()
MUTE = [(T('st2'), T('ready')+42)]
KEY = {'KSS', 'SEPANG', 'S70', 'RS', 'FL5', 'F1', 'LAUNCH', 'MODE', 'SUPERB', 'DREAMS', 'TERCAPAI', 'LAJU', 'BRAKE', 'MENCENGKAM', 'CORNERING', 'SMOOTH', 'BEST', 'DEAL', 'LULUS', '190', 'GILA', 'TAF', 'BANG', 'RIBU', 'MALAM', 'FOLLOW', 'LAST', 'LAP'}
def caption(fr, f):
    if any(a <= f < b for a, b in MUTE): return
    for a, b, g in CAP:
        if not a <= f < b: continue
        S = 76; lines = [[]]; wd = 0
        for w in g:
            s = txt(w[2].upper(), 'mb', S, WH, 9); ww = s.shape[1]-100+20
            if wd+ww > 900 and lines[-1]: lines.append([]); wd = 0
            lines[-1].append((w, ww)); wd += ww
        act = max([w for w in g if w[0] <= f], key=lambda w: w[0], default=g[0])
        y = 1330-(len(lines)-1)*50; s0 = .82+.18*pop(f-a+1, 5)
        for ln in lines:
            x = W/2-sum(q for _, q in ln)/2; late = []
            for w, ww in ln:
                t = w[2].upper(); cx = x+ww/2; x += ww
                if w is act: late = (t, cx, 1+.10*(1-eo((f-w[0])/5)))
                else: put(fr, txt(t, 'mb', S, Y if set(t.replace('-', ' ').split()) & KEY else WH, 9), W/2+(cx-W/2)*s0, y, s0)
            if late:
                t, cx, k = late; put(fr, txt(t, 'mb', S, BK, box=Y, pad=(20, 8), skew=.0), W/2+(cx-W/2)*s0, y, s0*k, -1.5)
            y += 104
        return
def card(fr, f):
    for j, (tm, t) in CARD.items():
        a = T(j)+(5 if j != 'malam' else 2); b = a+(50 if j not in ('f1',) else 60)
        if j == 'otw': 
            tape(fr, f, a, b+20, f'{tm}  ·  {t}', y=300, rot=-3, size=54); continue
        if a <= f < b:
            s = min(330, fit(t, 'anton', 940)); e = eo((f-a)/8); o = min(1, (b-f)/6)
            for k in (2, 1): put(fr, txt(t, 'anton', s, R if k == 1 else PU, shadow=False, outline=True), W/2+(1-e)*W*(1 if k == 1 else -1)+k*7, 470+k*9, 1, -3, o*.9)
            put(fr, txt(t, 'anton', s), W/2-(1-e)*W, 470, 1, -3, o)
            tape(fr, f, a+5, b, tm, x=215, y=470-s*.78-24, rot=-6, size=50)
def lines(fr, f, k=1.):
    g = np.random.default_rng(f//2); ov = fr.copy()
    for _ in range(int(34*k)):
        a = g.random()*2*math.pi; r0 = 760+g.random()*260; w = .006+g.random()*.012; c = (W/2, H*.5)
        P_ = [(c[0]+math.cos(a+d)*r, c[1]+math.sin(a+d)*r*1.35) for d, r in ((0, r0), (w, 1700), (-w, 1700))]
        cv2.fillPoly(ov, [np.int32(P_)], (255, 255, 255), cv2.LINE_AA)
    cv2.addWeighted(ov, .45, fr, .55, 0, fr)
LOGO = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logo', 'bt.png'), cv2.IMREAD_UNCHANGED).astype(np.float32)
@functools.lru_cache(None)
def logo(w, shadow=True):
    """Logo BT premultiplied, lebar w px, dengan bayang lembut"""
    h = round(LOGO.shape[0]*w/LOGO.shape[1]); q = LOGO.copy(); q[:, :, :3] *= q[:, :, 3:]/255
    q = cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA if w < LOGO.shape[1] else cv2.INTER_CUBIC); m = max(8, w//22)
    q = cv2.copyMakeBorder(np.clip(q, 0, 255), m, m, m, m, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    if shadow: sh = cv2.GaussianBlur(q[:, :, 3], (0, 0), m/2.5)*.6; q[:, :, 3] = np.maximum(q[:, :, 3], sh)
    return q
def logos(fr, f):
    """Logo kecil di sudut sepanjang video; logo besar di kad tajuk (gfx) dan penutup"""
    a, b = T('show')+58, T('end')-4
    if a <= f < b and not any(T(n) <= f < T(n)+60 for n in ('rev', 'cta')):
        o = min(1, (f-a)/8, (b-f)/4); put(fr, logo(210), 925, 165, 1, 0, .92*o)
def ending(fr, f):
    t = f-T('end')
    if t < 0: return
    fr[:] = (cv2.GaussianBlur(fr, (0, 0), 9)*.38).astype(np.uint8)
    put(fr, txt('JUMPA LAGI!', 'anton', fit('JUMPA LAGI!', 'anton', 800), WH), W/2, 560, pop(t-2, 9), -3)
    L_ = logo(940); s = pop(t-10, 10)*(1+.0006*t)
    if t > 10:
        k = 26 <= t < 50
        if k:                                   # kilauan lalu atas logo
            x = (t-26)/24*1.5-.25; h, w = L_.shape[:2]; gx = np.linspace(0, 1, w)[None]+np.linspace(.12, -.12, h)[:, None]
            g = np.exp(-((gx-x)/.045)**2)[:, :, None]*.75; L_ = L_.copy(); L_[:, :, :3] += (L_[:, :, 3:]-L_[:, :, :3])*g*(L_[:, :, 3:] > 250)
        put(fr, L_, W/2, 960, s)
    tape(fr, f, T('end', 24), N+99, 'FOLLOW  ·  COMMENT  ·  SHARE', y=1340, rot=-3, size=50)
    if t > 108: fr[:] = (fr*(1-(t-108)/12)).astype(np.uint8)
def step(fr, f):
    st = [('1', 'TEKAN LAUNCH MODE', T('tut', 58)), ('2', 'TEKAN BRAKE', T('st2')+1), ('3', 'PASTIKAN GEAR D', T('st3', 28)), ('4', 'TEKAN MINYAK', T('st3', 52)), ('5', 'LEPAS BRAKE!', T('launch', 18))]
    end = T('launch', 48)
    if not st[0][2] <= f < end: return
    for k, (n, t, a) in enumerate(st):
        if f < a: continue
        e = eo((f-a)/7); o = min(1, (end-f)/6); now = k == 4 or f < st[k+1][2]; y = 330+k*112
        put(fr, txt(f'{n}  {t}', 'mb', 58, BK if now else WH, box=Y if now else (30, 30, 38), pad=(26, 14)), 90+txt(f'{n}  {t}', 'mb', 58, BK if now else WH, box=Y if now else (30, 30, 38), pad=(26, 14)).shape[1]/2-30-(1-e)*700, y, 1, 0, o)
def speed(fr, f):
    t = f-T('launch')
    if 30 <= t < 271:
        v = int(np.interp(t+2, *zip(*SPD))); y = 430
        if f < T('launch', 48): return
        put(fr, txt(str(v), 'anton', 380, WH if v < 100 else Y), W/2-70, y, pop(t-47, 6)*(1+.12*max(0, 1-abs(t-257)/6) if t > 250 else 1))
        put(fr, txt('KM/J', 'mb', 70, BK, box=Y), W/2+(270 if v > 99 else 215), y+110, 1, -4)
        x0, x1, yy = 120, 960, 740; cv2.rectangle(fr, (x0, yy), (x1, yy+26), (40, 34, 34), -1); cv2.rectangle(fr, (x0, yy), (int(x0+(x1-x0)*v/100), yy+26), (48, 40, 255) if v < 100 else (0, 230, 255), -1)
        for q in range(0, 11): cv2.line(fr, (x0+q*84, yy-12), (x0+q*84, yy), (255, 255, 255), 3)
def button(fr, f, a, b, t, x, col):
    l = life(f, a, b, 8)
    if l: put(fr, txt(t, 'mb', 54, WH, box=col, pad=(26, 20)), x, 330, l[0]*(1+.03*math.sin((f-a)/3)), -3, l[1])
def arrow(fr, f, a, b):
    if a <= f < b:
        y = 1560+18*math.sin((f-a)/2.4); p = np.int32([(480, y-90), (600, y-90), (600, y), (680, y), (540, y+130), (400, y), (480, y)])
        cv2.fillPoly(fr, [p+8], (0, 0, 0), cv2.LINE_AA); cv2.fillPoly(fr, [p], (0, 230, 255), cv2.LINE_AA)
def gfx(fr, f):
    h = lambda n, o=0: T(n, o)
    big(fr, f, h('hook', 2), h('h2'), 'KALI NI', 640, 190, WH, -5, 'mark', 8); big(fr, f, h('h2'), h('h3'), 'KITA BAWA', 640, 165, WH, 4, 'mark', 8)
    big(fr, f, h('h3'), h('h4'), 'S70 RS', 520, 400, Y, -3); big(fr, f, h('h4'), h('superb'), 'MASUK LITAR', 500, 205, WH, -3, i=5)
    big(fr, f, h('h4', 14), h('superb'), 'SEPANG', 760, 330, Y, -3)
    t = f-h('title')
    if 0 <= t < 90:
        o = min(1, (90-t)/6); s1, s2 = fit('RAKAN', 'anton', 960), fit('LITAR', 'anton', 960); k = 1+.0009*t
        for j in (3, 2, 1):
            put(fr, txt('LITAR', 'anton', s2, R, shadow=False, outline=True), W/2, 1010+j*34*eo((t-10)/14), k, -3, o*(.75-.18*j))
        put(fr, txt('RAKAN', 'anton', s1, WH), W/2, 560, k*pop(t+1, 8), -3, o); put(fr, txt('LITAR', 'anton', s2, R), W/2, 1010, k*pop(t-3, 8), -3, o if t > 3 else 0)
        tape(fr, f, h('title', 12), h('title', 90), 'VLOG TRACK DAY  ·  SEPANG', y=1330, rot=-3, size=56); 
        if t > 22: put(fr, logo(520), W/2, 1590, pop(t-22, 9), 0, o)
    big(fr, f, h('sampai', 48), h('sampai', 108), 'SAMPAI DAH!', 480, 200, Y, -4)
    tape(fr, f, h('pan1', 4), h('pan1', 48), 'KERETA PADU BERATUR', y=420, rot=-3, size=60)
    tape(fr, f, h('fl5', 4), h('fl5', 42), 'CIVIC TYPE R', y=420, rot=3, size=74, box=(20, 110, 255), fill=WH); tape(fr, f, h('fl5r', 4), h('fl5r', 42), 'SATU LAGI TYPE R!', y=420, rot=-3, size=66, box=R, fill=WH)
    tape(fr, f, h('mx5', 4), h('mx5', 42), 'MAZDA MX-5', y=420, rot=3, size=74)
    tape(fr, f, h('tips', 4), h('tips', 128), 'TIPS CORNER', y=420, rot=-3, size=78, box=R, fill=WH)
    step(fr, f); speed(fr, f)
    big(fr, f, h('v139', 3), h('v139', 51), '140', 470, 400, R, -3); tape(fr, f, h('v139', 8), h('v139', 51), 'KM/J ATAS TRACK', y=760, rot=-3, size=64)
    big(fr, f, h('wooo', 3), h('wooo', 50), 'WOOO!', 470, 210, Y, -6, 'mark', 9); big(fr, f, h('woohoo', 5), h('woohoo', 52), 'WOOHOO!', 470, 200, Y, 5, 'mark', 9)
    big(fr, f, h('react', 5), h('react', 66), 'lepas launch...', 430, 120, WH, -4, 'mark', 8)
    tape(fr, f, h('dream', 22), h('dream', 120), 'DREAM UNLOCKED', x=480, y=320, rot=-3, size=74)
    tape(fr, f, h('n1', 4), h('n1', 72), 'MALAM LAGI PADU', y=420, rot=-3, size=74, box=PU, fill=WH); tape(fr, f, h('sim', 4), h('sim', 46), 'SIM RACING PUN ADA', y=420, rot=3, size=64)
    arrow(fr, f, h('cta', 150), h('cta', 196))
    F0 = h('follow'); button(fr, f, F0+34, h('end')-18, 'FOLLOW', 200, R); button(fr, f, F0+74, h('end')-18, 'COMMENT', 535, (20, 110, 255)); button(fr, f, F0+90, h('end')-18, 'SHARE', 865, PU)
def neutral(fr, veg=False):
    """Tint hijau/ungu cermin: tarik warna yang hampir kelabu (langit, awan, jalan) ke neutral; rumput, kulit, merah kekal."""
    y = cv2.cvtColor(fr, cv2.COLOR_BGR2YCrCb).astype(np.float32); c = y[..., 1:]-128
    cr, cb = c[..., 0], c[..., 1]
    dk = np.clip((150-y[..., 0])/50, 0, 1) if veg else 0         # pokok gelap kekal hijau
    w = np.clip((cb+16-13*dk)/12, 0, 1); w = w*w*(3-2*w)              # 1 = cyan/mint, 0 = rumput
    c[..., 0] = np.where(cr < 0, cr*(1-.88*w), cr); c[..., 1] = np.where(cr < 0, cb*(1-.3*w), cb)
    p = np.clip((cb-1)/5, 0, 1)*np.clip((16-cr)/8, 0, 1); c[..., 0] = np.where(cr > 0, cr*(1-.85*p), cr)     # ungu -> biru
    lo = 3+13*np.clip((y[..., 0]-135)/35, 0, 1)*(cr < 0)        # awan terang: ambang neutral lebih tinggi
    m = np.sqrt((c**2).sum(2)); k = np.clip((m-lo)/15, 0, 1); k = .3+.7*k*k*(3-2*k)
    if veg: v = dk*np.clip((-cb-1)/5, 0, 1)*(cr < 0); k = k*(1-v)+1.5*v
    y[..., 1:] = 128+c*k[..., None]
    return cv2.cvtColor(np.clip(y+.5, 0, 255).astype(np.uint8), cv2.COLOR_YCrCb2BGR)
def frame(f):
    si = next(i for i, s in enumerate(SEG) if s['f0'] <= f < s['f1']); s = SEG[si]; c = s['c']; i = f-s['f0']+s['off']
    fr = RD.get(path(c), 0 if c.get('freeze') else i).copy()
    if c['src'] in CAR: fr = neutral(fr, c['src'] in (1872, 1874))    # buang tint cermin depan
    z = zval(c, i); L = T('launch')
    dx = dy = 0
    if L <= f < L+271 or T('v139') <= f < T('v139')+51:
        g = np.random.default_rng(f); am = 9 if f > L+30 else 4; dx, dy = g.normal(0, am, 2); z += .02
    fr = warp(fr, z, dx, dy, cy=c.get('cy', .5), cx=c.get('cx', .5))
    if L+30 <= f < L+261: lines(fr, f)
    behind(fr, f)
    # masuk/keluar
    k = f-s['f0']; tr = s['tr']
    if tr in ('whipL', 'whipR', 'zoom', 'spin') and k < INL[tr]: fr = move(fr, tr, (1-(k+.5)/INL[tr])**2.2, 1)
    elif tr == 'glitch' and k < 7: fr = glitch(fr, 1-k/7, f)
    nx = SEG[si+1] if si+1 < len(SEG) else None
    if nx and nx['tr'] in OUTL and s['f1']-f <= OUTL[nx['tr']] and s['f1']-s['f0'] > 14:
        q = 1-(s['f1']-f-.5)/OUTL[nx['tr']]
        fr = glitch(fr, q*.7, f) if nx['tr'] == 'glitch' else move(fr, nx['tr'], q**2, -1)
    gfx(fr, f); card(fr, f); logos(fr, f); ending(fr, f)
    if f < T('end'): caption(fr, f)
    if tr in ('flash', 'shutter') and k < 8: a = (1-k/8)**1.6; fr = cv2.addWeighted(fr, 1-a, np.full_like(fr, 255), a, 0)
    for p in V:
        if p['tr'] == 'checker' and -9 <= f-p['t'] <= 9: checker(fr, (f-p['t']+.01)/10)
    return fr
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for f in map(int, sys.argv[3:]): cv2.imwrite(f'{sys.argv[2]}/f{f:05d}.jpg', cv2.resize(frame(f), (540, 960), interpolation=cv2.INTER_AREA))
    else:
        a, b, o = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        ff = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
            '-c:v','libx264','-preset','fast','-crf','19','-maxrate','16M','-bufsize','24M','-g','30','-bf','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','2',o], stdin=subprocess.PIPE)
        for f in range(a, b): ff.stdin.write(frame(f).tobytes())
        ff.stdin.close(); ff.wait()
