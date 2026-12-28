#!/usr/bin/env python3
"""Edit S70 RS gaya CapCut: edit.py semak OUT.jpg | edit.py render OUT.mp4
Folder kerja (BASE): s70src/v.mp4, vo/a.wav, work/music.wav, ref/logo.png, fonts/"""
import sys, subprocess, math, multiprocessing as mp, functools
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
BASE = Path(__file__).resolve().parent.parent
W, H, FPS, END = 1080, 1920, 30, 43.4
N = round(END*FPS)
WHITE, YEL, RED, INK = (255,255,255), (255,214,30), (255,38,58), (10,12,18)
VY, VH = 240, 1440                       # jalur video
SX = 720*W/VH                            # lebar sumber pada zoom 1

# ---------- syot: mula, sumber a-b, zoom mula-akhir, fokus x,y, peralihan ----------
SH = [
 (0.00, 5.74, 6.60, 1.00,1.08,.50,.45,''),
 (1.36, 6.60, 7.45, 1.50,1.60,.50,1.0,'punch'),
 (2.66,12.00,12.74, 1.00,1.12,.50,.50,'flash'),
 (3.48, 8.00, 9.16, 1.00,1.12,.55,.50,'whip'),
 (4.62,12.82,13.50, 1.05,1.15,.50,.50,'whip'),
 (5.22, 6.00, 7.45, 1.50,1.68,.50,1.0,'flash'),
 (7.62,10.84,11.74, 1.02,1.12,.55,.45,'whip'),
 (8.80,10.02,10.76, 1.02,1.12,.50,.45,'punch'),
 (9.95, 1.45, 2.45, 1.00,1.08,.50,.45,'whip'),
 (11.40,2.45, 3.36, 1.35,1.50,.50,.48,'punch'),
 (12.72,3.46, 4.40, 1.00,1.10,.45,.40,'flash'),
 (14.40,4.40, 5.34, 1.25,1.35,.35,.45,'punch'),
 (15.93,14.80,15.90,1.00,1.12,.50,.60,'whip'),
 (17.28,15.98,16.98,1.05,1.20,.50,.45,'punch'),
 (18.48,17.20,18.60,1.00,1.08,.62,.45,'flash'),
 (20.20,19.24,20.66,1.00,1.15,.55,.50,'whip'),
 (22.42,22.28,23.00,1.25,1.36,.60,1.0,'flash'),
 (23.40,23.08,23.86,1.25,1.34,.50,1.0,'whip'),
 (24.28,23.86,24.66,1.36,1.25,.45,1.0,'punch'),
 (25.32,21.05,21.92,1.00,1.12,.50,.45,'whip'),
 (26.40,18.70,19.18,1.05,1.12,.50,.55,'whip'),
 (27.02,12.82,13.50,1.22,1.34,.45,.55,'whip'),
 (28.02,12.04,12.74,1.25,1.42,.50,.50,'flash'),
 (28.98,23.20,24.10,1.26,1.38,.50,1.0,'punch'),
 (29.95, 0.25, 1.16,1.00,1.08,.45,.55,'flash'),
 (31.18,19.36,20.70,1.00,1.12,.60,.50,'whip'),
 (33.25, 8.00, 9.16,1.00,1.12,.55,.50,'whip'),
 (35.18,22.28,23.00,1.25,1.36,.60,1.0,'flash'),
 (36.28,23.08,24.64,1.25,1.36,.50,1.0,'whip'),
 (38.60,13.62,14.66,1.00,1.10,.50,.45,'whip'),
]
CTA = 39.98
ST = [round(s[0]*FPS) for s in SH] + [round(CTA*FPS)]

# ---------- teks: (mula, tamat, y_tengah, [baris]); baris = [(perkataan, masa, warna, saiz, fon)] ----------
A_, M_ = 'A', 'M'
def L(sz, col, font, *ws): return [(w, t, col, sz, font) for w, t in ws]
TX = [
 (0.00, 2.62, 1310, [L(150,WHITE,M_,('WEH!',-1)), L(92,WHITE,M_,('KERETA',.64),('NI',1.04),('FAHAM',1.16)), L(205,YEL,A_,('BAHASA',1.40)), L(205,YEL,A_,('MELAYU!',1.64))]),
 (2.80, 5.16, 520, [L(84,WHITE,M_,('NI',2.98),('PROTON',3.12)), [('S70',3.50,WHITE,330,A_),('RS',3.84,RED,330,A_)], L(84,WHITE,M_,('BARU!',4.40))]),
 (5.20, 7.58, 1330, [L(90,WHITE,M_,('SKRIN',5.28),('DIA',5.64)), [('14.6',5.84,YEL,330,A_)], L(110,WHITE,M_,('INCI',6.60))]),
 (7.62, 8.42, 1360, [L(92,WHITE,M_,('KAU',7.66),('BOLEH',7.84)), L(170,WHITE,A_,('BAGI',8.02),('ARAHAN',8.16))]),
 (8.42, 9.90, 1360, [L(92,WHITE,M_,('CAKAP',8.44)), L(230,YEL,A_,('MELAYU',8.74)), L(110,WHITE,M_,('JE!',9.12))]),
 (10.00,10.92,1330, [L(120,WHITE,M_,('PHONE',10.12)), L(210,WHITE,A_,('PULAK?',10.28))]),
 (10.92,12.68,1330, [L(130,WHITE,M_,('LETAK',10.96),('JE,',11.56)), L(250,YEL,A_,('TERUS',11.84),('CAS',12.16))]),
 (12.74,14.40,1330, [L(200,WHITE,A_,('CARPLAY',12.80)), L(150,WHITE,A_,('ANDROID',13.60),('AUTO',13.96))]),
 (14.40,15.90,1330, [L(110,WHITE,M_,('SEMUA',14.44)), L(200,YEL,A_,('TANPA',14.80)), L(200,YEL,A_,('WAYAR',15.08))]),
 (15.95,17.28,560, [L(96,WHITE,M_,('NAK',15.99),('TUKAR',16.12)), L(210,WHITE,A_,('MOD',16.40),('PANDU?',16.60))]),
 (17.30,18.46,1370, [L(110,WHITE,M_,('PUSING',17.36)), L(250,YEL,A_,('DIAL',17.76),('NI',18.04))]),
 (18.50,20.16,540, [L(110,WHITE,M_,('MOD',18.56)), L(230,YEL,A_,('ADAPTIVE',18.80)), L(110,WHITE,M_,('PUN',19.28),('ADA',19.44))]),
 (20.20,22.40,560, [L(92,WHITE,M_,('TAPI',20.24),('YANG',20.68),('NI',20.88)), L(120,WHITE,M_,('AKU',21.24),('PALING',21.44)), L(250,RED,A_,('SUKA...',21.64))]),
 (22.42,24.26,430, [[('181',22.46,WHITE,400,A_),('PS',22.96,RED,230,A_)]]),
 (24.28,26.36,430, [[('290',24.30,WHITE,400,A_),('Nm',24.56,RED,230,A_)]]),
 (26.85,28.00,540, [L(120,WHITE,M_,('SEDAN',26.96)), L(150,WHITE,A_,('JE',27.44),('TAU,',27.68))]),
 (28.02,29.92,585, [L(92,WHITE,M_,('TAPI',28.04)), L(250,RED,A_,('GARANG',28.44)), L(250,RED,A_,('GILA!',28.94))]),
 (29.96,30.68,560, [L(300,WHITE,A_,('HARGA?',29.99))]),
 (30.70,35.12,560, [L(96,WHITE,M_,('BERMULA',30.72)), [('RM',31.18,YEL,150,A_),('75,800',31.30,YEL,330,A_)], L(84,WHITE,M_,('LEPAS',33.28),('REBAT',33.60),('RM5,000',34.08))]),
 (35.18,36.28,470, [L(110,WHITE,M_,('TAPI',35.22),('KENA',35.60)), L(270,YEL,A_,('BOOKING',35.84))]),
 (36.30,38.55,480, [L(92,WHITE,M_,('SEBELUM',36.32),('HABIS',36.64)), [('31',36.88,YEL,380,A_),('DIS',37.04,WHITE,380,A_)]]),
 (38.62,39.95,1330, [L(92,WHITE,M_,('NAK',38.63),('AKU',38.80),('KIRAKAN',38.96)), L(230,YEL,A_,('ANSURAN?',39.28))]),
]
BIG = [1.40,3.50,5.84,8.74,11.84,14.80,17.76,18.80,21.64,22.46,24.30,28.44,28.94,31.30,35.84,36.88,39.28]   # hentaman: gegar + bunyi

# ---------- fon dan sprite ----------
@functools.lru_cache(None)
def font(k, s):
    if k == 'A': return ImageFont.truetype(str(BASE/'fonts/Anton-Regular.ttf'), s)
    f = ImageFont.truetype(str(BASE/('fonts/Montserrat-Italic_wght.ttf' if k == 'M' else 'fonts/Montserrat_wght.ttf')), s)
    f.set_variation_by_axes([900 if k == 'M' else 700]); return f
PAD = 46
@functools.lru_cache(None)
def word(t, col, s, k):
    f = font(k, s); w = math.ceil(f.getlength(t)); cap = f.getbbox('H'); ch = cap[3]-cap[1]
    sz = (w+2*PAD+(round(s*.12) if k == 'A' else 0), ch+2*PAD+2*round(s*.12))
    m = Image.new('L', sz); ImageDraw.Draw(m).text((PAD, PAD+round(s*.12)-cap[1]), t, font=f, fill=255)
    if k == 'A':                                     # condong sikit, rasa laju
        sh = .12; m = m.transform(sz, Image.AFFINE, (1, sh, -sh*(PAD+round(s*.12)+ch), 0, 1, 0), Image.BICUBIC)
    st = max(3, round(s*.022)); hard = m.filter(ImageFilter.MaxFilter(st*2+1)).filter(ImageFilter.GaussianBlur(1))
    out = Image.new('RGBA', sz)
    if col != WHITE:
        g = m.filter(ImageFilter.GaussianBlur(20)).point(lambda v: v*.75); out.paste(col, (0,0)+sz, g); out.putalpha(g)
    dr = Image.new('RGBA', sz); sm = Image.new('L', sz); sm.paste(hard, (round(s*.025), round(s*.04))); dr.paste(INK, (0,0)+sz, sm); dr.putalpha(sm.filter(ImageFilter.GaussianBlur(3)))
    out = Image.alpha_composite(out, dr)
    ol = Image.new('RGBA', sz, INK+(0,)); ol.putalpha(hard); out = Image.alpha_composite(out, ol)
    yy = np.linspace(0, 1, sz[1])[:, None, None]; c = np.array(col, float); bot = c*(.80 if col != WHITE else .86)
    bot = np.array((255,176,0),float) if col == YEL else np.array((205,10,40),float) if col == RED else bot; top = np.clip(c+(25 if col != WHITE else 0), 0, 255); face = np.broadcast_to(top*(1-yy)+bot*yy, (sz[1], sz[0], 3)).astype(np.uint8)
    fc = Image.fromarray(face).convert('RGBA'); fc.putalpha(m); out = Image.alpha_composite(out, fc)
    return out, w, ch
def layout():
    res = []
    for a, b, cy, lines in TX:
        rows = []
        for ln in lines:
            gap = lambda s: round(s*(.16 if s > 140 else .26)); scale = 1.0
            wd = lambda q: sum(word(t,c,round(s*q),k)[1]+(gap(s*q) if i else 0) for i,(t,_,c,s,k) in enumerate(ln))
            while wd(scale) > 930: scale -= .02
            it = [(word(t,c,round(s*scale),k), tm) for t,tm,c,s,k in ln]; rows.append((it, wd(scale), max(x[0][2] for x in it), gap(ln[0][3]*scale)))
        g = 34; tot = sum(r[2] for r in rows)+g*(len(rows)-1); y = cy-tot/2; out = []
        for it, w, h, gp in rows:
            x = 530-w/2
            for (im, ww, ch), tm in it:
                out.append((im, x+ww/2, y+h-ch/2, tm)); x += ww+gp
            y += h+g
        res.append((a, b, out))
    return res
LAY = layout()
def spr(fr, im, cx, cy, sc=1.0, al=1.0, rot=0):
    if sc < .03 or al < .02: return
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if abs(sc-1) > .004: im = im.resize((max(1,round(im.width*sc)), max(1,round(im.height*sc))), Image.BILINEAR)
    if al < .99: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v*al)))
    fr.paste(im, (round(cx-im.width/2), round(cy-im.height/2)), im)
def pop(t, d=.22):
    if t >= d: return 1.0
    x = max(0, t/d)-1; c = 1.9; return .55+.45*(1+(c+1)*x**3+c*x*x)

# ---------- elemen tetap ----------
def rr(sz, r, fill, ol=None, w=0):
    im = Image.new('RGBA', (sz[0]*2, sz[1]*2)); ImageDraw.Draw(im).rounded_rectangle((0,0,sz[0]*2-1,sz[1]*2-1), r*2, fill=fill, outline=ol, width=w*2); return im.resize(sz, Image.LANCZOS)
def pill(lines, s=31, bg=(8,10,16,205), fg=WHITE):
    f = font('S', s); w = round(max(f.getlength(t) for t in lines))+52; h = len(lines)*round(s*1.42)+26
    im = rr((w,h), 22, bg); d = ImageDraw.Draw(im)
    for i, t in enumerate(lines): d.text((w/2, 13+round(s*1.42)*(i+.5)), t, font=f, fill=fg, anchor='mm')
    return im
_lg = Image.open(BASE/'ref/logo.png').convert('RGBA'); lg = lambda w: _lg.resize((w, round(w*_lg.height/_lg.width)), Image.LANCZOS)
L1, L2 = lg(250), lg(760)
CRED = pill(['Video: @protoncarsofficial'], 25, (0,0,0,0), (205,210,220))
NOTE = pill(['Premium RM75,800  |  Sportline RM79,800','Lepas rebat RM5,000, tanpa insurans, Semenanjung','Booking hingga 31 Dis 2026, daftar hingga 31 Mac 2027'], 31)
_y = np.linspace(0,1,H)
FE = np.zeros(H, np.float32); FE[VY:VY+VH] = 1; f_ = 150
FE[VY:VY+f_] = np.sin(np.linspace(0,math.pi/2,f_))**2; FE[VY+VH-f_:VY+VH] = FE[VY:VY+f_][::-1]
FE_IM = Image.fromarray((np.repeat(FE[VY:VY+VH,None],W,1)*255).astype(np.uint8))
SHADE = {}
for nm, c, s in (('t',560,330),('b',1340,330)):       # gelapkan belakang teks
    SHADE[nm] = Image.fromarray((np.repeat((np.exp(-((np.arange(H)-c)/s)**4)*120)[:,None],W,1)).astype(np.uint8))
BLK = Image.new('RGB', (W,H), (4,6,12))

# ---------- video ----------
def grab(a, b):
    raw = subprocess.check_output(['ffmpeg','-v','error','-threads','1','-ss',f'{a:.3f}','-t',f'{b-a:.3f}','-i',str(BASE/'s70src/v.mp4'),'-vf','hqdn3d=1.5:1.5:3:3,eq=contrast=1.10:saturation=1.18:brightness=0.02:gamma=1.10,unsharp=5:5:0.9:3:3:0','-an','-f','rawvideo','-pix_fmt','rgb24','-'])
    return np.frombuffer(raw, np.uint8).reshape(-1,720,576,3)
def base(cl, q, z, fx, fy, dx=0, dy=0):
    x = q*(len(cl)-1); i = int(x); f = x-i; a = cl[i]
    if f > .12 and i+1 < len(cl) and abs(a[::16,::16].astype(int)-cl[i+1][::16,::16]).mean() < 28:
        a = (a*(1-f)+cl[i+1]*f).astype(np.uint8) if f < .88 else cl[i+1]
    im = Image.fromarray(a); w, h = SX/z, 720/z; x0 = min(max(0, fx*576-w/2+dx), 576-w); y0 = min(max(0, fy*720-h/2+dy), 720-h)
    fg = im.resize((W,VH), Image.BICUBIC, box=(x0,y0,x0+w,y0+h))
    bg = im.resize((54,96), Image.BILINEAR, box=(85,0,490,720)).filter(ImageFilter.GaussianBlur(5)).resize((W,H), Image.BICUBIC).point(lambda v: v*.55)
    bg.paste(fg, (0,VY), FE_IM); return bg
def hblur(im, k):                                    # kabur mendatar untuk whip
    return im.resize((max(2, W//k), H), Image.BOX).resize((W,H), Image.BILINEAR)

def overlay(fr, t, shy):
    zone = next((('t' if c[2] < 900 else 'b') for c in TX if c[0] <= t < c[1]), None)
    if zone: fr.paste(BLK, (0,0), SHADE[zone])
    for a, b, items in LAY:
        if not a <= t < b: continue
        ex = max(0, (t-(b-.09))/.09)
        for im, cx, cy, tm in items:
            u = t-tm+1/FPS
            if u <= 0: continue
            spr(fr, im, cx, cy+shy, pop(u)*(1-.25*ex), 1-ex, 5*max(0,1-u/.18))
    if 31.6 <= t < 38.5:
        spr(fr, NOTE, 520, 1420, pop(t-31.6), min(1,(38.5-t)/.12))

def cta(t):
    u = t-CTA; g = GB.copy(); d = pop(u)
    spr(g, word('KOMEN',WHITE,190,'A')[0], 540, 345, d)
    im = word('RS',RED,470,'A')[0]; k = t-41.04+1/FPS
    if k > 0: spr(g, im, 540, 690, pop(k)*(1+.02*math.sin(max(0,k)*9)))
    bar = rr((800,124), 62, (255,255,255,255)); dr = ImageDraw.Draw(bar); dr.ellipse((24,24,100,100), fill=(34,38,48)); dr.ellipse((50,38,74,62), fill=WHITE); dr.pieslice((38,66,86,110),180,360,fill=WHITE)
    s = 'RS'[:int(max(0,k)*7)]; cur = '|' if int(t*3)%2 else ''
    dr.text((126,62), (s+cur) if k > 0 else 'Tulis komen...', font=font('S',46), fill=(20,22,30) if k > 0 else (150,154,164), anchor='lm')
    dr.ellipse((700,20,784,104), fill=RED); dr.line((742,84,742,42), fill=WHITE, width=8); dr.line((722,60,742,40,762,60), fill=WHITE, width=8, joint='curve')
    spr(g, bar, 540, 985, pop(u-.12) if u > .12 else 0)
    spr(g, L2, 540, 1330, pop(u-.25) if u > .25 else 0)
    if u < .13: g = Image.blend(g, Image.new('RGB',(W,H),WHITE), .7*(1-u/.13))
    return g
GB = None
def mkcta():
    global GB
    c = grab(24.30, 24.40); im = Image.fromarray(c[0]); g = im.resize((W,H), Image.BICUBIC, box=(85,0,490,720)).filter(ImageFilter.GaussianBlur(26))
    a = np.asarray(g).astype(float)*.55; y, x = np.mgrid[0:H,0:W]; v = np.clip(1.15-np.hypot((x-540)/900,(y-760)/1300),.25,1)[...,None]; GB = Image.fromarray((a*v).astype(np.uint8))

def frames(i0, i1):
    cur, cl = -1, None
    for n in range(i0, i1):
        t = n/FPS
        if n >= ST[-1]:
            if GB is None: mkcta()
            yield cta(t); continue
        k = max(j for j in range(len(SH)) if ST[j] <= n); s = SH[k]
        if k != cur: cl = grab(s[1], s[2]); cur = k
        m = n-ST[k]; ln = ST[k+1]-ST[k]; q = m/max(1,ln-1); z = s[3]+(s[4]-s[3])*q; dx = dy = shy = 0
        for b in BIG:
            e = t-b
            if 0 <= e < .3: am = (1-e/.3)**2; z *= 1+.05*am; dx += 7*am*math.sin(e*90); dy += 9*am*math.cos(e*75); shy = 10*am*math.sin(e*80)
        tr = s[7]
        if tr == 'punch' and m < 5: z *= 1+.10*(1-m/5)**2
        fr = base(cl, q, max(1,z), s[5], s[6], dx, dy)
        if tr == 'whip' and m < 4: fr = hblur(fr, (60,30,14,6)[m]); fr = ImageChops.offset(fr, (0,120,45,0)[m]*(1 if k%2 else -1), 0)
        nx = SH[k+1][7] if k+1 < len(SH) else 'flash'
        if nx == 'whip' and ln-m <= 2: fr = hblur(fr, 24 if ln-m == 1 else 10)
        if tr == 'flash' and m < 4: fr = Image.blend(fr, Image.new('RGB',(W,H),(255,240,235)), (.75,.45,.2,.07)[m])
        if any(0 <= t-b < .10 for b in (22.46,24.30,28.44,36.88)):   # glitch RGB
            r, g, b_ = fr.split(); o = 16; fr = Image.merge('RGB', (r.transform((W,H),Image.AFFINE,(1,0,o,0,1,0)), g, b_.transform((W,H),Image.AFFINE,(1,0,-o,0,1,0))))
        overlay(fr, t, shy)
        fr.paste(L1, (44,112), L1); fr.paste(CRED, ((W-CRED.width)//2, 1700), CRED)
        yield fr
def part(a):
    i0, i1, f = a
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-video_track_timescale','15360',f], stdin=subprocess.PIPE)
    for fr in frames(i0, i1): p.stdin.write(fr.tobytes())
    p.stdin.close(); assert p.wait() == 0
def still(t): n = round(t*FPS); return next(frames(n, n+1)).resize((270,480), Image.LANCZOS)

if __name__ == '__main__':
    mode, out = sys.argv[1:3]
    with mp.get_context('fork').Pool(4) as pool:
        if mode == 'semak':
            ts = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [0,1.2,2.4,3.3,4.5,5.5,7.0,8.35,9.5,10.8,12.4,14.2,15.6,17.1,18.3,19.8,22.1,23.2,25.0,27.9,29.5,30.4,32.5,34.8,36.1,38.0,39.8,40.6,42.5]
            ims = pool.map(still, ts, 1); o = Image.new('RGB', (270*8, 480*math.ceil(len(ims)/8)))
            for k, x in enumerate(ims): o.paste(x, (k%8*270, k//8*480))
            o.save(out)
        else:
            C = 24; e = [round(N*i/C) for i in range(C+1)]; fs = [str(BASE/f'work/p{i:02d}.mp4') for i in range(C)]
            pool.map(part, list(zip(e, e[1:], fs)), 1); (BASE/'work/l.txt').write_text(''.join(f"file '{f}'\n" for f in fs))
            subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(BASE/'work/l.txt'),'-c','copy',out], check=True)
