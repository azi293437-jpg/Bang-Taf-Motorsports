import sys, os, json, math, re, subprocess, wave, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('spec', os.path.join(S, 'spec.py')); SP = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(SP)
P, O = SP.P, SP.O
OUTRO = getattr(SP, 'OUTRO', ('FOLLOW *Bang Taf*', 'Tips kereta & loan'))

FPS = 30; W, H = 1080, 1920; SPEED = 1.1
import glob as _g
CLIPS = {os.path.basename(f)[0].upper(): f for f in sorted(_g.glob(S + '/raw/*.mov'))}
ISL = {k: os.path.splitext(os.path.basename(f))[0] for k, f in CLIPS.items()}
def _aoff(f):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,start_time', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.split()
    st = {l.split(',')[0]: float(l.split(',')[1]) for l in o if ',' in l and l.split(',')[1] not in ('N/A', '')}
    return st.get('audio', 0.0) - st.get('video', 0.0)
AOFF = {k: _aoff(f) for k, f in CLIPS.items()}   # wav time T == container time T + AOFF
FD = '/usr/share/fonts/opentype/inter/'
GOLD = (255, 201, 40); RED = (255, 72, 72); GREEN = (80, 230, 120); NAVY = (12, 22, 52); WHITE = (255, 255, 255)
CMAP = {'*': GOLD, '{': RED, '[': GREEN}

_fc = {}
def font(name, size):
    k = (name, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + name, size)
    return _fc[k]
EMOJI_F = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
_ec = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _ec:
        im = Image.new('RGBA', (180, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=EMOJI_F, embedded_color=True)
        im = im.crop(im.getbbox())
        s = size / max(im.width, im.height)
        _ec[k] = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    return _ec[k]

# ------------------------------------------------------------------ timeline
# auto-tighten: collapse pauses inside/around each piece (silence -33dB, >=0.2s, after 100Hz highpass)
TIGHT = dict(head=0.08, tail=0.12, gap_keep_after=0.09, gap_keep_before=0.07, min_gap=0.25)
def _sil(c):
    f = f'{S}/work/silE_{ISL[c]}.txt'          # energy-based (10ms RMS after 100Hz highpass, < -31dB for >= 0.18s)
    if not os.path.exists(f): f = f'{S}/work/sil33_{ISL[c]}.txt'
    if not os.path.exists(f): return []
    return [tuple(map(float, l.split())) for l in open(f) if len(l.split()) == 2]
SIL = {c: _sil(c) for c in CLIPS}
def tighten(c, s, e, op):
    if op.get('notighten') or not SIL.get(c): return [(s, e)]
    sp = [[s, e]]
    for a, b in SIL[c]:
        if b - a < 0.18 or b <= s or a >= e: continue
        nsp = []
        for x, y in sp:
            if b <= x or a >= y: nsp.append([x, y]); continue
            if a > x: nsp.append([x, a])
            if b < y: nsp.append([b, y])
        sp = nsp
    sp = [x for x in sp if x[1] - x[0] > 0.04]
    if not sp: return [(s, e)]
    segs = [[max(s, sp[0][0] - TIGHT['head']), None]]
    for k in range(len(sp) - 1):
        g0, g1 = sp[k][1], sp[k + 1][0]
        if g1 - g0 > TIGHT['min_gap']:
            segs[-1][1] = g0 + TIGHT['gap_keep_after']; segs.append([g1 - TIGHT['gap_keep_before'], None])
    segs[-1][1] = min(e, sp[-1][1] + TIGHT['tail'])
    return [tuple(x) for x in segs]

pieces = []
cur = 0
for i, (c, s, e, txt, op) in enumerate(P):
    segs = []; n = 0
    for ss, ee in tighten(c, s, e, op):
        k = int(round((ee - ss) / SPEED * FPS))
        if k > 0: segs.append(dict(s=ss, e=ee, f0=n, n=k)); n += k
    pieces.append(dict(i=i, clip=c, s=s, e=e, n=n, f0=cur, txt=txt, op=op, segs=segs))
    cur += n

def loc(p, t):
    for g in p['segs']:
        if t < g['s']: return g['f0'] / FPS
        if t <= g['e']: return g['f0'] / FPS + (t - g['s']) / SPEED
    return p['n'] / FPS
TOTAL = cur

def anchor(a):
    c, t = a
    for p in pieces:
        if p['clip'] == c and p['s'] - 0.06 <= t <= p['e'] + 0.06:
            return p['f0'] / FPS + loc(p, t)
    raise ValueError('anchor not in any piece: %r' % (a,))

# ------------------------------------------------------------------ markup + captions
def parse_markup(txt):
    toks = []; col = None; buf = ''
    closing = {'*': '*', '{': '}', '[': ']'}
    opener = None
    for ch in txt:
        if opener is None and ch in '*{[':
            opener = ch; continue
        if opener is not None and ch == closing[opener]:
            opener = None; continue
        if ch == ' ':
            if buf: toks.append((buf, col_prev)); buf = ''
            continue
        col_prev = CMAP[opener] if opener else WHITE
        if buf and toks is not None:
            pass
        buf += ch
        # colour of a word = colour of its last char (fine for our markup)
    if buf: toks.append((buf, col_prev))
    return [(w.replace(' ', ' '), c) for w, c in toks]

isl = {c: json.load(open(f'{S}/work/isl_{ISL[c]}.json')) for c in ISL}
for c in isl:
    for I in isl[c]:
        for w in I['words']:
            for a, b in SIL.get(c, []):
                if a <= w['s'] < b - 0.02: w['s'] = b; w['e'] = max(w['e'], b + 0.05)
def piece_words(p):
    ws = []
    for I in isl[p['clip']]:
        for w in I['words']:
            if p['s'] - 0.25 <= w['s'] < p['e']:
                ws.append(dict(w=w['w'].strip(), s=w['s'], e=w['e']))
    m = []
    for w in ws:
        if m and w['w'] and not w['w'][0].isalnum():
            m[-1]['w'] += w['w']; m[-1]['e'] = w['e']
        else:
            m.append(dict(w))
    return m

captions = []  # (t0, t1, [(word,color)])
for p in pieces:
    if p['op'].get('nocap'): continue
    toks = parse_markup(p['txt'])
    ws = piece_words(p)
    T0 = p['f0'] / FPS; ps, pe = p['s'], p['e']
    def o(t): return T0 + loc(p, t)
    if len(ws) == len(toks) and ws:
        times = [o(w['s'] + 0.04) for w in ws]
    else:
        a = ws[0]['s'] if ws else ps + 0.1; b = ws[-1]['e'] if ws else pe - 0.1
        L = [len(t[0]) + 2 for t in toks]; tot = sum(L); acc = 0; times = []
        for l in L: times.append(o(a + (b - a) * acc / tot)); acc += l
    times[0] = min(times[0], T0 + 0.05) if times[0] - T0 < 0.25 else times[0]
    # chunking
    chunks = []; cw = []; ct = []
    for (w, c), t in zip(toks, times):
        cw.append((w, c)); ct.append(t)
        chars = sum(len(x[0]) + 1 for x in cw)
        if chars >= 17 or w[-1] in '.,?!' or len(cw) >= 4:
            chunks.append((ct[0], cw)); cw = []; ct = []
    if cw: chunks.append((ct[0], cw))
    pend = (p['f0'] + p['n']) / FPS
    for k, (t, cw) in enumerate(chunks):
        t1 = chunks[k + 1][0] if k + 1 < len(chunks) else pend
        captions.append([t, t1, cw])
# allow last caption of a piece to linger into a following short gap
captions.sort(key=lambda x: x[0])

# ------------------------------------------------------------------ drawing helpers
def fmt_count(val, v):
    s = val.strip(); pre = '+' if s.startswith('+') else ''; suf = '%' if s.endswith('%') else ''
    core = s.strip('+%'); dec = len(core.split('.')[1]) if '.' in core else 0
    num = float(core.replace(',', '')) * v
    out = f"{num:,.{dec}f}" if ',' in core else f"{num:.{dec}f}"
    return pre + out + suf

def ease_back(x):
    x = min(max(x, 0), 1); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease_out(x):
    x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_io(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def paste(canvas, im, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if scale <= 0.01 or alpha <= 0.01: return
    if abs(scale - 1) > 0.005:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rot: im = im.rotate(rot, Image.BILINEAR, expand=True)
    if alpha < 0.999:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    x = int(cx - im.width / 2); y = int(cy - im.height / 2)
    sx = max(0, -x); sy = max(0, -y)
    ex = min(im.width, W - x); ey = min(im.height, H - y)
    if ex <= sx or ey <= sy: return
    if sx or sy or ex < im.width or ey < im.height: im = im.crop((sx, sy, ex, ey))
    canvas.alpha_composite(im, (x + sx, y + sy))

def shadowed(im, r=14, off=8, op=150):
    pad = r * 2 + off
    out = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, op)); sh.putalpha(im.getchannel('A').point(lambda v: v * op // 255))
    out.alpha_composite(sh, (pad, pad + off)); out = out.filter(ImageFilter.GaussianBlur(r))
    out.alpha_composite(im, (pad, pad)); return out

def rich(tokens, f, maxw=900, stroke=0, sc=(0, 0, 0), lh=1.18, align='center'):
    """tokens [(word,color)] -> RGBA image, wrapped"""
    sp = f.getlength(' ')
    lines = []; line = []; lw = 0
    for w, c in tokens:
        wl = f.getlength(w)
        if line and lw + sp + wl > maxw:
            lines.append((line, lw)); line = []; lw = 0
        lw = lw + (sp if line else 0) + wl; line.append((w, c, wl))
    if line: lines.append((line, lw))
    asc, desc = f.getmetrics(); lhpx = int((asc + desc) * lh)
    wmax = int(max(l[1] for l in lines)) + stroke * 2 + 4
    im = Image.new('RGBA', (wmax, lhpx * len(lines) + stroke * 2 + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, (ln, lw) in enumerate(lines):
        x = stroke + 2 + ((wmax - stroke * 2 - 4 - lw) / 2 if align == 'center' else 0); y = stroke + 2 + li * lhpx
        for w, c, wl in ln:
            d.text((x, y), w, font=f, fill=c, stroke_width=stroke, stroke_fill=sc); x += wl + sp
    return im

def toks(txt, base=WHITE):
    return [(w, base if c == WHITE else c) for w, c in parse_markup(txt)]

def rbox(w, h, r, fill, outline=None, ow=0):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=fill, outline=outline, width=ow)
    return im

def pill(emo, txt, fsize=50, base=WHITE, fill=(14, 20, 44, 235), border=GOLD, maxw=860):
    t = rich(toks(txt, base), font('Inter-ExtraBold.otf', fsize), maxw=maxw - 140)
    e = emoji(emo, int(fsize * 1.3)) if emo else None
    ew = (e.width + 18) if e else 0
    w = t.width + ew + 56; h = max(t.height, e.height if e else 0) + 34
    b = rbox(w, h, min(h // 2, 40), fill, border, 4)
    if e: b.alpha_composite(e, (28, (h - e.height) // 2))
    b.alpha_composite(t, (28 + ew, (h - t.height) // 2))
    return shadowed(b, 10, 6, 120)

# ------------------------------------------------------------------ logo (original file, proportions kept, never redrawn)
_lc = {}
def logo_img(w):
    if w not in _lc:
        im = Image.open(S + '/logo/logo.png').convert('RGBA')
        _lc[w] = im.resize((w, int(round(im.height * w / im.width))), Image.LANCZOS)
    return _lc[w]
def logo_badge(w, border=0): return logo_img(w)
LOGO_W = 190; LOGO_X = W - 42 - LOGO_W; LOGO_Y = 205; LOGO_IN = 0.45
_wm = None
def watermark(cv, t):
    global _wm
    if _wm is None: _wm = shadowed(logo_img(LOGO_W), 8, 4, 110)
    u = t - LOGO_IN
    if u <= 0: return
    a = ease_out(u / 0.5); im = _wm
    if a < 0.999:
        im = _wm.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    cv.alpha_composite(im, (int(LOGO_X - 20 + (1 - a) * 70), LOGO_Y - 20))

# ------------------------------------------------------------------ backgrounds
BG = {}
def load_bg(name):
    if name not in BG:
        p = f'{S}/gfx/bg_{name}.png'
        if name == 'dream' and not os.path.exists(p):
            y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
            r = np.sqrt((x - 0.5) ** 2 + (y - 0.4) ** 2); t = np.clip(1 - r * 1.3, 0, 1)[..., None]
            img = (np.array([120, 40, 160]) * (1 - t) + np.array([255, 150, 210]) * t).astype(np.uint8)
            im = Image.fromarray(img).convert('RGBA'); rng = np.random.default_rng(3)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            for _ in range(40):
                cx, cy, rr = rng.integers(0, W), rng.integers(0, H), rng.integers(20, 90)
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 255, 255, int(rng.integers(25, 70))))
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8))); im.convert('RGB').save(p)
        im = Image.open(p).convert('RGBA')
        BG[name] = im.resize((int(W * 1.07), int(H * 1.07)), Image.LANCZOS)
    return BG[name]
def bg_frame(name, t):
    im = load_bg(name)
    mx = (im.width - W) / 2; my = (im.height - H) / 2
    x = mx + mx * 0.8 * math.sin(t / 4.0); y = my + my * 0.8 * math.cos(t / 5.3)
    return im.crop((int(x), int(y), int(x) + W, int(y) + H))

# ------------------------------------------------------------------ camera
GRADE = 'eq=contrast=1.05:saturation=1.08,unsharp=5:5:0.3:5:5:0'
FACE = (360, 555)
import cv2
_k = np.exp(-0.5 * (np.arange(-12, 13) / 6.0) ** 2); _k /= _k.sum()
FT = {}
for _c in CLIPS:
    _ft = json.load(open(f'{S}/work/face_{_c}.json'))
    _ft_v = np.array([r[1:] for r in _ft])
    FT[_c] = (np.array([r[0] for r in _ft]), np.stack([np.convolve(np.pad(_ft_v[:, i], 12, mode='edge'), _k, 'valid') for i in range(3)], 1))
def face_at(c, t):
    tt, vv = FT[c]
    return tuple(float(np.interp(t, tt, vv[:, i])) for i in range(3))
CF = [360.0, 500.0, 100.0]
def enhance(fr, face=None):
    out = fr.copy(); fx, fy, fw = CF
    x0 = int(max(0, fx - fw * 1.1)); x1 = int(min(720, fx + fw * 1.1)); y0 = int(max(0, fy - fw * 1.3)); y1 = int(min(1280, fy + fw * 1.4))
    roi = out[y0:y1, x0:x1]
    if roi.size == 0: return out
    sm = cv2.bilateralFilter(roi, 7, 26, 5)
    ycc = cv2.cvtColor(roi, cv2.COLOR_RGB2YCrCb)
    sk = ((ycc[..., 1] > 133) & (ycc[..., 1] < 175) & (ycc[..., 2] > 77) & (ycc[..., 2] < 130)).astype(np.float32)
    sk = cv2.GaussianBlur(sk, (0, 0), 3) * 0.5
    det = roi.astype(np.float32) - cv2.GaussianBlur(roi, (0, 0), 0.8).astype(np.float32)
    res = sm.astype(np.float32) * sk[..., None] + roi.astype(np.float32) * (1 - sk[..., None]) + det * 0.3 * sk[..., None]
    out[y0:y1, x0:x1] = np.clip(res, 0, 255).astype(np.uint8)
    return out
def cam_full(fr, z, dx=0, dy=0):
    im = Image.fromarray(fr)
    w, h = 720 / z, 1280 / z
    x0 = min(max(CF[0] - w / 2 - dx, 0), 720 - w)
    y0 = min(max(CF[1] - h * 0.40 - dy, 0), 1280 - h)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h)).convert('RGBA')
_tint = None
def cam_blur(fr):
    global _tint
    if _tint is None: _tint = Image.new('RGBA', (W, H), (8, 14, 36, 170))
    im = Image.fromarray(fr).resize((72, 128), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2.5)).resize((W, H), Image.BILINEAR).convert('RGBA')
    im.alpha_composite(_tint); return im

PIPR = 200; PIPC = (262, 1440)
_pipmask = Image.new('L', (PIPR * 2, PIPR * 2), 0); ImageDraw.Draw(_pipmask).ellipse([0, 0, PIPR * 2 - 1, PIPR * 2 - 1], fill=255)
def person_pip(canvas, fr, sc=1.0):
    r = CF[2] * 1.45
    crop = Image.fromarray(fr).crop((CF[0] - r, CF[1] - r + CF[2] * 0.5, CF[0] + r, CF[1] + r + CF[2] * 0.5)).resize((PIPR * 2, PIPR * 2), Image.BILINEAR).convert('RGBA')
    crop.putalpha(_pipmask)
    ring = Image.new('RGBA', (PIPR * 2 + 20, PIPR * 2 + 20), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse([0, 0, PIPR * 2 + 19, PIPR * 2 + 19], fill=GOLD)
    ring.alpha_composite(crop, (10, 10))
    paste(canvas, shadowed(ring, 12, 6, 140), PIPC[0], PIPC[1], sc)

# ------------------------------------------------------------------ b-roll readers (pre-rendered, plates already blurred)
class BRClip:
    def __init__(s, name):
        s.f = f'{S}/work/br/{name}.mp4'; s.n = len(json.load(open(f'{S}/work/br/{name}.json')))
        info = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', s.f], capture_output=True, text=True).stdout.strip().split(',')
        s.w, s.h = int(info[0]), int(info[1]); s.p = None; s.nx = None; s.last = None
    def get(s, j):
        j = max(0, min(s.n - 1, j))
        if s.p is None or s.nx is None or j < s.nx or j > s.nx + 30:
            if s.p: s.p.kill()
            s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{j / FPS:.4f}', '-i', s.f, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            s.nx = j; s.last = None
        while s.nx <= j:
            b = s.p.stdout.read(s.w * s.h * 3)
            if len(b) < s.w * s.h * 3: s.nx = j + 1; break
            s.last = np.frombuffer(b, np.uint8).reshape(s.h, s.w, 3); s.nx += 1
        if s.last is None: s.last = np.zeros((s.h, s.w, 3), np.uint8)
        return s.last
_brc = {}
def brclip(n):
    if n not in _brc: _brc[n] = BRClip(n)
    return _brc[n]
def br_frame(name, u, dur, off=0, kb=0.06, maxf=None):
    c = brclip(name); j = int(u * FPS) + off
    if maxf is not None: j = min(j, maxf)
    fr = Image.fromarray(c.get(j))
    f = 1 + kb * (1 - min(1, u / max(dur, 0.1)))
    if f > 1.001:
        w, h = c.w / f, c.h / f; x0 = (c.w - w) / 2; y0 = (c.h - h) / 2
        fr = fr.resize((c.w, c.h), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))
    return fr

# ------------------------------------------------------------------ overlays
class Ov:
    def __init__(s, kind, a, b, prm):
        s.kind = kind; s.t0 = anchor(a); s.t1 = anchor(b); s.p = prm; s.cache = {}
        if 'sfxs' in prm: prm['sfxs'] = [(anchor(a_), n_) for a_, n_ in prm['sfxs']]
        for k in ('t1', 't2', 't3', 'strike_at', 'more', 'hl', 'chip_at'):
            if k in prm: prm[k] = anchor(prm[k])
        if 'items' in prm:
            prm['items'] = [tuple(list(it[:-1]) + [anchor(it[-1])]) for it in prm['items']]
    def c(s, k, fn):
        if k not in s.cache: s.cache[k] = fn()
        return s.cache[k]
    def env(s, t, tin=0.22, tout=0.15):
        u = t - s.t0; v = s.t1 - t
        return ease_back(u / tin), min(1, max(0, v / tout)) if v < tout else 1.0

    def draw(s, cv, t):
        k = s.kind; p = s.p; u = t - s.t0
        sc, al = s.env(t)
        if k == 'title':
            def mk():
                f = font('Inter-Black.otf', 82)
                lines = [rich([(w, (220, 30, 40) if c == GOLD else c) for w, c in toks(l, (10, 10, 10))], f, maxw=900, align='left') for l in p['lines']]
                # recolour highlight gold -> red for white card
                hh = sum(l.height for l in lines) + 40 + 60
                b = rbox(960, hh, 10, (255, 255, 255, 250))
                y = 30
                for l in lines: b.alpha_composite(l, (34, y)); y += l.height - 6
                pass  # logo shown as watermark (top-right) instead
                ImageDraw.Draw(b).rectangle([34, hh - 44, 134, hh - 36], fill=(230, 30, 40))
                return shadowed(b)
            im = s.c('i', mk); yy = 1450 + (1 - ease_out(u / 0.3)) * 120
            paste(cv, im, 540, yy, 1.0, min(1, u / 0.15) * al)
        elif k == 'bignum':
            def mk():
                f = font('Inter-Black.otf', p['size'])
                t_ = rich([(p['text'], GOLD)], f, stroke=12, sc=(20, 10, 0))
                sub = pill(None, p['sub'], 40, WHITE, (220, 30, 40, 245), WHITE)
                o = Image.new('RGBA', (max(t_.width, sub.width), t_.height + sub.height - 20), (0, 0, 0, 0))
                o.alpha_composite(sub, ((o.width - sub.width) // 2, 0)); o.alpha_composite(t_, ((o.width - t_.width) // 2, sub.height - 30))
                return o
            if p.get('count') and u < 1.0:
                txt = fmt_count(p['text'], ease_out(u / 0.9))
                f = font('Inter-Black.otf', p['size']); t_ = rich([(txt, GOLD)], f, stroke=12, sc=(20, 10, 0))
                sub = s.c('sub', lambda: pill(None, p['sub'], 40, WHITE, (220, 30, 40, 245), WHITE))
                full = s.c('i', mk)
                im = Image.new('RGBA', full.size, (0, 0, 0, 0)); im.alpha_composite(sub, ((im.width - sub.width) // 2, 0))
                im.alpha_composite(t_, (max(0, (im.width - t_.width) // 2), sub.height - 30))
            else:
                im = s.c('i', mk)
            paste(cv, im, 540, p['y'], sc * (1 + 0.02 * math.sin(u * 6)), al)
        elif k == 'sticker':
            e = emoji(p['emoji'], p['size'])
            rot = 6 * math.sin(u * 5)
            paste(cv, e, p['x'], p['y'] + 6 * math.sin(u * 4), sc, al, rot)
            if p.get('cross') and u > 0.25:
                def mk():
                    sz = int(p['size'] * 1.05); im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                    d.line([12, 12, sz - 12, sz - 12], fill=(235, 30, 30), width=22); d.line([sz - 12, 12, 12, sz - 12], fill=(235, 30, 30), width=22)
                    return im
                paste(cv, s.c('x', mk), p['x'], p['y'], ease_back((u - 0.25) / 0.18), al)
        elif k == 'chip':
            im = s.c('i', lambda: pill(p['emoji'], p['text'], p.get('fs', 46)))
            paste(cv, im, 540, p['y'], sc, al)
        elif k == 'card':
            def mk():
                im = Image.open(f"{S}/gfx/{p['img']}.png").convert('RGBA')
                w = p['w']; h = int(im.height * w / im.width)
                im = im.resize((w, h), Image.LANCZOS)
                b = rbox(w + 16, h + 16, 30, (255, 255, 255, 255)); b.alpha_composite(im, (8, 8))
                return shadowed(b, 16, 10, 160)
            im = s.c('i', mk)
            x = p.get('x', 540)
            paste(cv, im, x, p['y'] + im.height / 2 - 30, 0.85 + 0.15 * sc, min(1, u / 0.12) * al, p.get('rot', 0))
            if p.get('src') or p.get('label'):
                lab = s.c('s', lambda: pill(None, ('Sumber: ' + p['src']) if p.get('src') else p['label'], 28 if p.get('src') else 34, WHITE, (0, 0, 0, 200), None if p.get('src') else GOLD))
                paste(cv, lab, x, p['y'] + im.height - 50, 0.85 + 0.15 * sc, min(1, u / 0.12) * al)
        elif k == 'gif':
            def load():
                g = Image.open(f"{S}/assets/{p['file']}"); fr = []; ds = []
                w = p['w']
                for i in range(g.n_frames):
                    g.seek(i); im = g.convert('RGBA'); h = int(im.height * w / im.width)
                    im = im.resize((w, h), Image.LANCZOS)
                    b = rbox(w + 16, h + 16, 26, (255, 255, 255, 255)); b.alpha_composite(im, (8, 8))
                    fr.append(shadowed(b, 14, 8, 160)); ds.append(max(0.03, g.info.get('duration', 70) / 1000))
                return fr, ds
            fr, ds = s.c('g', load)
            tt = (u * p.get('speed', 1.0)) % sum(ds); j = 0
            while tt > ds[j]: tt -= ds[j]; j += 1
            paste(cv, fr[j], p.get('x', 540), p['y'], sc, al, p.get('rot', 0))
        elif k in ('icons',):
            def mkt(): return rich(toks(p['title']), font('Inter-Black.otf', p.get('tfs', 52)), stroke=5)
            ti = s.c('t', mkt); paste(cv, ti, 540, p['y'], sc, al)
            n = len(p['items']); tw = p.get('tw', 220); th = int(tw * 250 / 220); gap = 26; x0 = 540 - (n * tw + (n - 1) * gap) / 2 + tw / 2
            for j, (em, lab, tt) in enumerate(p['items']):
                if t < tt: continue
                def mk(em=em, lab=lab):
                    b = rbox(tw, th, 30, (255, 255, 255, 245), GOLD, 6)
                    e = emoji(em, int(tw * 0.5)); b.alpha_composite(e, ((tw - e.width) // 2, int(th * 0.12)))
                    l = rich([(lab, NAVY)], font('Inter-Black.otf', int(tw * 0.19))); b.alpha_composite(l, ((tw - l.width) // 2, int(th * 0.66)))
                    return shadowed(b, 12, 8, 140)
                paste(cv, s.c(('it', j), mk), x0 + j * (tw + gap), p['y'] + 70 + th / 2, ease_back((t - tt) / 0.25), al)
        elif k == 'list':
            rows = len(p['items']); ph = 130 + rows * 150
            def mkp():
                b = rbox(960, ph, 36, (10, 16, 40, 225), GOLD, 4)
                ti = rich(toks(p['title'], GOLD), font('Inter-Black.otf', 50), maxw=900)
                b.alpha_composite(ti, ((960 - ti.width) // 2, 34)); return shadowed(b)
            panel = s.c('p', mkp); paste(cv, panel, 540, p['y'] + panel.height / 2, 0.9 + 0.1 * sc, min(1, u / 0.12) * al)
            for j, (em, lab, tt) in enumerate(p['items']):
                if t < tt: continue
                v = ease_out((t - tt) / 0.25)
                def mk(em=em, lab=lab, j=j):
                    last = p.get('check') and j == rows - 1
                    b = rbox(880, 124, 26, (255, 201, 40, 255) if last else (255, 255, 255, 245))
                    e = emoji(em, 84); b.alpha_composite(e, (22, (124 - e.height) // 2))
                    l = rich([(w, (200, 30, 40) if c == GOLD else c) for w, c in toks(lab, NAVY)], font('Inter-ExtraBold.otf', p.get('fs', 52)), maxw=720); b.alpha_composite(l, (130, (124 - l.height) // 2))
                    if p.get('check'):
                        c = emoji('✅', 70); b.alpha_composite(c, (880 - 96, (124 - c.height) // 2))
                    return b
                paste(cv, s.c(('r', j), mk), 540 - (1 - v) * 300, p['y'] + 150 + 40 + j * 150 + 62 + 30, 1.0, v * al)
        elif k == 'stamp':
            def mk():
                f = font('Inter-Black.otf', 170)
                t_ = rich([(p['text'], (235, 30, 30))], f)
                b = Image.new('RGBA', (t_.width + 60, t_.height + 40), (255, 255, 255, 215))
                d = ImageDraw.Draw(b); d.rectangle([0, 0, b.width - 1, b.height - 1], outline=(235, 30, 30), width=14)
                b.alpha_composite(t_, (30, 14)); return b
            sc2 = 2.2 - 1.2 * ease_out(u / 0.12)
            paste(cv, s.c('i', mk), 540, p.get('y', 1400), sc2, al, -10)
        elif k == 'neq':
            def mk():
                o = Image.new('RGBA', (960, 470), (0, 0, 0, 0))
                a = pill('🏦', '*OPR* (kadar dasar BNM)', 50); b = pill('🚗', 'Interest *loan kereta* korang', 50)
                o.alpha_composite(a, ((960 - a.width) // 2, 0))
                ne = rich([('≠', (255, 60, 60))], font('Inter-Black.otf', 170), stroke=8, sc=WHITE)
                o.alpha_composite(ne, ((960 - ne.width) // 2, 95))
                o.alpha_composite(b, ((960 - b.width) // 2, 470 - b.height)); return o
            paste(cv, s.c('i', mk), 540, 1440, sc, al)
        elif k == 'strike':
            im = s.c('i', lambda: pill(p.get('emoji', '🤑'), p['text'], p.get('fs', 52), NAVY, (255, 255, 255, 245), GOLD))
            paste(cv, im, 540, p['y'], sc, al)
            if t > p['strike_at']:
                v = ease_out((t - p['strike_at']) / 0.2)
                L = int((im.width - 60) * v)
                ln = Image.new('RGBA', (max(1, L), 16), (235, 30, 30, int(255 * al)))
                cv.alpha_composite(ln, (int(540 - im.width / 2 + 30), int(p['y'] - 8)))
        elif k == 'pricetag':
            def mk():
                t_ = rich([(p['text'], NAVY)], font('Inter-Black.otf', 96))
                e = emoji('🚗', 110)
                w = t_.width + e.width + 110; h = 170
                b = rbox(w, h, 30, (255, 201, 40, 255), (20, 20, 20, 255), 6)
                b.alpha_composite(e, (40, (h - e.height) // 2)); b.alpha_composite(t_, (e.width + 70, (h - t_.height) // 2))
                return shadowed(b)
            paste(cv, s.c('i', mk), 540, 1460, sc, al, 8 * math.sin(u * 7) * math.exp(-u * 2))
        elif k == 'ad':
            def mk(blink):
                w, h = 900, 250
                b = rbox(w, h, 26, (225, 25, 35, 250), (255, 230, 0, 255) if blink else WHITE, 10)
                f = font('Inter-Black.otf', 62)
                l1 = rich([('🔥', WHITE)], f) if False else None
                e = emoji('🔥', 80)
                t1 = rich([('PROMOSI!', (255, 230, 0)), ('Interest', WHITE), ('serendah', WHITE)], font('Inter-Black.otf', 56))
                t2 = rich([('X.XX%*', (255, 230, 0))], font('Inter-Black.otf', 80))
                t3 = rich([('*Terma & syarat dikenakan', (255, 230, 230))], font('Inter-SemiBold.otf', 30))
                b.alpha_composite(e, (30, 30)); b.alpha_composite(t1, (125, 32)); b.alpha_composite(t2, ((w - t2.width) // 2, 105))
                b.alpha_composite(t3, (w - t3.width - 80, h - t3.height - 14)); sm = emoji('😏', 40); b.alpha_composite(sm, (w - 70, h - sm.height - 12))
                return shadowed(b)
            blink = int(u * 6) % 2 == 0
            paste(cv, s.c(('i', blink), lambda: mk(blink)), 540, 1480, sc, al, -3)
        elif k == 'stats':
            for j, (em, lab, val, tt) in enumerate(p['items']):
                if t < tt: continue
                v = ease_out((t - tt) / 0.8)
                shown = fmt_count(val, v) + ('' if val.endswith('%') else ' unit')
                def mkb(em=em, lab=lab):
                    b = rbox(940, 232, 30, (255, 255, 255, 245), GOLD, 5)
                    e = emoji(em, 120); b.alpha_composite(e, (34, (240 - e.height) // 2))
                    l = rich([(lab, (70, 80, 110))], font('Inter-Bold.otf', 42), align='left'); b.alpha_composite(l, (190, 40))
                    return shadowed(b, 10, 6, 120)
                base = s.c(('b', j), mkb).copy()
                nt = rich([(shown, (20, 120, 60) if j < 2 else NAVY)], font('Inter-Black.otf', 104), align='left')
                base.alpha_composite(nt, (190 + 30, 30 + 92))
                paste(cv, base, 540, p['y'] + j * 262 + 125, ease_back((t - tt) / 0.25), al)
        elif k == 'chips':
            for j, (em, lab, tt) in enumerate(p['items']):
                if t < tt: continue
                im = s.c(('c', j), lambda em=em, lab=lab: pill(em, lab, p.get('fs', 44)))
                if p.get('row'):
                    n = len(p['items']); x = 540 + (j - (n - 1) / 2) * p.get('dx', 300); y = p['y'] + 40
                else:
                    x = 540; y = p['y'] + j * p.get('gap', 100)
                paste(cv, im, x, y, ease_back((t - tt) / 0.22), al)
        elif k == 'share':
            def mkp():
                b = rbox(960, 800, 36, (10, 16, 40, 230), GOLD, 4)
                ti = rich(toks('*Market share* Proton • Ogos 2026'), font('Inter-Black.otf', 48), maxw=900)
                b.alpha_composite(ti, ((960 - ti.width) // 2, 30)); return shadowed(b)
            pan = s.c('p', mkp); top = 250
            paste(cv, pan, 540, top + pan.height / 2 - 30, 0.9 + 0.1 * sc, min(1, u / 0.12) * al)
            if t >= p['t1']:
                v = ease_out((t - p['t1']) / 0.9); R0 = 200; cx, cy = 300, top + 360
                d = Image.new('RGBA', (2 * R0 + 4, 2 * R0 + 4), (0, 0, 0, 0)); dd = ImageDraw.Draw(d)
                dd.ellipse([2, 2, 2 * R0 + 2, 2 * R0 + 2], fill=(60, 70, 100, 255))
                dd.pieslice([2, 2, 2 * R0 + 2, 2 * R0 + 2], -90, -90 + 360 * 0.279 * v, fill=GOLD)
                dd.ellipse([2 + 70, 2 + 70, 2 * R0 + 2 - 70, 2 * R0 + 2 - 70], fill=(10, 16, 40, 255))
                pt = rich([(fmt_count('27.9%', v), WHITE)], font('Inter-Black.otf', 70))
                d.alpha_composite(pt, ((d.width - pt.width) // 2, (d.height - pt.height) // 2))
                paste(cv, d, cx, cy, ease_back((t - p['t1']) / 0.3), al)
                lab = s.c('lb', lambda: rich([('Proton', GOLD), ('vs', WHITE), ('jenama', WHITE), ('lain', WHITE)], font('Inter-ExtraBold.otf', 40)))
                paste(cv, lab, cx, cy + R0 + 45, 1, al)
            if t >= p['t2']:
                for j in range(4):
                    tj = p['t2'] + j * 0.12
                    if t < tj: continue
                    def mk(j=j):
                        b = rbox(170, 140, 24, (255, 201, 40, 255) if j == 0 else (255, 255, 255, 235))
                        e = emoji('🚗', 100); b.alpha_composite(e, ((170 - e.width) // 2, (140 - e.height) // 2)); return b
                    paste(cv, s.c(('c', j), mk), 640 + (j % 2) * 190, top + 230 + (j // 2) * 165, ease_back((t - tj) / 0.22), al)
                if t > p['t2'] + 0.6:
                    lt = s.c('lt', lambda: pill('🏁', '*1 dari 4* kereta baru', 40))
                    paste(cv, lt, 735, top + 690, ease_back((t - p['t2'] - 0.6) / 0.25), al)
        elif k == 'banner':
            def mk():
                txt = p['text']; em, rest = txt.split(' ', 1)
                col = (230, 30, 40, 250) if p.get('color') != 'gold' else (255, 201, 40, 250)
                return pill(em, rest, p.get('fs', 64), WHITE if p.get('color') != 'gold' else NAVY, col, WHITE)
            j = 5 * math.sin(u * 40) * math.exp(-u * 4)
            paste(cv, s.c('i', mk), 540 + j, p.get('y', 300), sc, al)
        elif k == 'compare':
            def mkp():
                b = rbox(960, 760, 36, (10, 16, 40, 230), GOLD, 4)
                t_ = rich(toks('Contoh: Loan *RM54,000* • *9 tahun*', WHITE), font('Inter-Black.otf', 46), maxw=900)
                t2 = rich([('(kiraan kadar rata, ilustrasi sahaja)', (170, 180, 210))], font('Inter-SemiBold.otf', 30))
                b.alpha_composite(t_, ((960 - t_.width) // 2, 30)); b.alpha_composite(t2, ((960 - t2.width) // 2, 98))
                return shadowed(b)
            pan = s.c('p', mkp); top = 265; paste(cv, pan, 540, top + pan.height / 2 - 30, 0.9 + 0.1 * sc, min(1, u / 0.12) * al)
            rows = [('2.5%', 12150, 'RM12,150', p['t1'], (80, 200, 120)), ('3.0%', 14580, 'RM14,580', p['t2'], (255, 90, 90))]
            for j, (rate, val, lab, tt, col) in enumerate(rows):
                if t < tt: continue
                v = ease_out((t - tt) / 0.5)
                y = top + 190 + j * 190
                lt = s.c(('l', j), lambda rate=rate: rich([('Kadar ' + rate, WHITE)], font('Inter-ExtraBold.otf', 44), align='left'))
                cv.alpha_composite(lt, (110, int(y)))
                bw = int(700 * val / 14580 * v)
                if bw > 2: cv.alpha_composite(rbox(bw, 62, 16, col + (255,)), (110, int(y + 62)))
                if v > 0.6:
                    vt = s.c(('v', j), lambda lab=lab: rich([('Faedah ' + lab, WHITE)], font('Inter-Black.otf', 40), stroke=4))
                    cv.alpha_composite(vt, (int(min(110 + bw + 14, 990 - vt.width)), int(y + 62 + (62 - vt.height) // 2)) if 110 + bw + 14 + vt.width < 1000 else (int(130), int(y + 62 + 3)))
            if t > p['t3']:
                im = s.c('d', lambda: pill('😱', 'Beza 0.5% = *RM2,430* lebih!', 50, WHITE, (220, 30, 40, 250), WHITE))
                paste(cv, im, 540, top + 640, ease_back((t - p['t3']) / 0.25), al)
        elif k == 'tenor':
            def mkp():
                b = rbox(960, 780, 36, (10, 16, 40, 230), GOLD, 4)
                t_ = rich(toks('Loan *RM54,000* @ *3.0%*', WHITE), font('Inter-Black.otf', 50), maxw=900)
                t2 = rich([('(kiraan kadar rata, ilustrasi sahaja)', (170, 180, 210))], font('Inter-SemiBold.otf', 30))
                b.alpha_composite(t_, ((960 - t_.width) // 2, 30)); b.alpha_composite(t2, ((960 - t2.width) // 2, 98))
                return shadowed(b)
            pan = s.c('p', mkp); top = 265; paste(cv, pan, 540, top + pan.height / 2 - 30, 0.9 + 0.1 * sc, min(1, u / 0.12) * al)
            cols = [('5 tahun', 'RM1,035', 'RM62,100', p['t1'], '🙂'), ('9 tahun', 'RM635', 'RM68,580', p['t2'], '😍')]
            for j, (ten, inst, tot, tt, em) in enumerate(cols):
                if t < tt: continue
                def mk(ten=ten, inst=inst, em=em, j=j):
                    b = rbox(420, 300, 28, (255, 255, 255, 245), GOLD if j == 1 else None, 6 if j == 1 else 0)
                    a = rich([(ten, (70, 80, 110))], font('Inter-ExtraBold.otf', 44)); b.alpha_composite(a, ((420 - a.width) // 2, 22))
                    c = rich([(inst, NAVY)], font('Inter-Black.otf', 78)); b.alpha_composite(c, ((420 - c.width) // 2, 90))
                    d = rich([('sebulan', (70, 80, 110))], font('Inter-Bold.otf', 36)); b.alpha_composite(d, ((420 - d.width) // 2, 190))
                    e = emoji(em, 70); b.alpha_composite(e, (420 - e.width - 16, 16))
                    return b
                paste(cv, s.c(('c', j), mk), 300 + j * 480, top + 160 + 150, ease_back((t - tt) / 0.22), al)
            if t > p['t3']:
                for j, (ten, inst, tot, tt, em) in enumerate(cols):
                    im = s.c(('t', j), lambda tot=tot, j=j: pill('😱' if j else '👍', 'Total ' + tot, 40, WHITE, ((220, 30, 40, 250) if j else (30, 140, 70, 250)), WHITE))
                    paste(cv, im, 300 + j * 480, top + 520, ease_back((t - p['t3']) / 0.22), al)
                im = s.c('x', lambda: rich(toks('Bayar *+RM6,480* lagi!', WHITE), font('Inter-Black.otf', 58), stroke=6))
                paste(cv, im, 540, top + 640, ease_back((t - p['t3'] - 0.3) / 0.25), al)
        elif k == 'qcards':
            for j, (em, lab, tt) in enumerate(p['items']):
                if t < tt: continue
                im = s.c(('q', j), lambda em=em, lab=lab: pill(em, lab, 54, NAVY, (255, 255, 255, 248), GOLD, maxw=940))
                paste(cv, im, 540, p['y'] + j * 260 + 100, ease_back((t - tt) / 0.25), al)
        elif k == 'broll':
            fr = br_frame(p['name'], u, s.t1 - s.t0, p.get('off', 0), p.get('kb', 0.06), p.get('maxf'))
            a = min(1, u / 0.12) * (min(1, (s.t1 - t) / 0.1) if p.get('fadeout') else 1)
            im = fr.convert('RGBA')
            if a < 0.999: im.putalpha(int(255 * a))
            cv.alpha_composite(im, (0, 0))
        elif k == 'collage':
            pos = [(283, 575), (797, 575), (283, 1090), (797, 1090)]
            for j, (nm, tt) in enumerate(p['items']):
                if t < tt: continue
                fr = br_frame(nm, t - tt, s.t1 - tt, 0, 0.0).convert('RGBA').resize((470, 470), Image.BILINEAR)
                m = Image.new('L', (470, 470), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 469, 469], 26, fill=255); fr.putalpha(m)
                b = rbox(486, 486, 32, (255, 255, 255, 255)); b.alpha_composite(fr, (8, 8))
                paste(cv, shadowed(b, 12, 6, 140), pos[j][0], pos[j][1], ease_back((t - tt) / 0.25), al, (-2, 2, 2, -2)[j])
        elif k == 'cmp2':
            for j, (em, head, big, col, tt) in enumerate(p['items']):
                if t < tt: continue
                def mk(em=em, head=head, big=big, col=col):
                    b = rbox(470, 560, 34, (255, 255, 255, 248), col + (255,), 7)
                    e = emoji(em, 130); b.alpha_composite(e, ((470 - e.width) // 2, 36))
                    h_ = rich([(head, (70, 80, 110))], font('Inter-ExtraBold.otf', 40), maxw=420); b.alpha_composite(h_, ((470 - h_.width) // 2, 200))
                    g = rich([(w, col) for w in big.split()], font('Inter-Black.otf', 60), maxw=430, lh=1.05); b.alpha_composite(g, ((470 - g.width) // 2, 290))
                    return shadowed(b, 12, 6, 130)
                paste(cv, s.c(('c', j), mk), 290 + j * 500, p['y'], ease_back((t - tt) / 0.25), al, (-2, 2)[j])
        elif k == 'bills':
            ti = s.c('t', lambda: pill('🚗', p['title'], 44, WHITE, (10, 16, 40, 235), GOLD, maxw=1010))
            paste(cv, ti, 540, p['y'], sc, al)
            for j, (em, lab, tt) in enumerate(p['items']):
                if t < tt: continue
                def mk(em=em, lab=lab):
                    b = rbox(300, 210, 28, (255, 255, 255, 245), GOLD, 5)
                    e = emoji(em, 100); b.alpha_composite(e, ((300 - e.width) // 2, 22))
                    l = rich([(lab, NAVY)], font('Inter-ExtraBold.otf', 44)); b.alpha_composite(l, ((300 - l.width) // 2, 138))
                    return shadowed(b, 10, 6, 120)
                row, col = (0, j) if j < 3 else (1, j - 3)
                n_ = 3 if row == 0 else len(p['items']) - 3
                x = 540 + (col - (n_ - 1) / 2) * 325
                paste(cv, s.c(('b', j), mk), x, p['y'] + 190 + row * 230, ease_back((t - tt) / 0.22), al)
            if p.get('more') and t >= p['more']:
                im = s.c('m', lambda: pill('➕', 'macam-macam lagi...', 42, NAVY, (255, 201, 40, 250), WHITE))
                paste(cv, im, 540, p['y'] + 190 + 2 * 230 - 50, ease_back((t - p['more']) / 0.22), al)
        elif k == 'three':
            ti = s.c('t', lambda: pill('🔥', p['title'], 50, WHITE, (10, 16, 40, 235), GOLD, maxw=1000))
            paste(cv, ti, 540, p['y'] - 250, sc, al)
            hl = p.get('hl'); hv = ease_out((t - hl) / 0.3) if hl and t >= hl else 0
            for j, (_n, tt) in enumerate(p['items']):
                if t < tt: continue
                def mk(j=j, gold=False):
                    lab = p.get('labels')
                    ch = 300 if not lab else 400
                    b = rbox(290, ch, 30, (255, 201, 40, 255) if gold else (255, 255, 255, 245), (230, 30, 40, 255) if gold else GOLD, 6)
                    l = rich([('SEBAB', (70, 80, 110) if not gold else NAVY)], font('Inter-ExtraBold.otf', 38)); b.alpha_composite(l, ((290 - l.width) // 2, 26))
                    n = rich([(str(j + 1), NAVY)], font('Inter-Black.otf', 170)); b.alpha_composite(n, ((290 - n.width) // 2, 70))
                    if lab:
                        lt = rich([(w, (200, 30, 40) if c == GOLD else c) for w, c in toks(lab[j], NAVY)], font('Inter-ExtraBold.otf', 36), maxw=260, lh=1.05)
                        b.alpha_composite(lt, ((290 - lt.width) // 2, 285 + (100 - lt.height) // 2))
                    return shadowed(b, 12, 6, 130)
                x = 540 + (j - 1) * 315; y = p['y']
                if j == 1 and hv > 0:
                    im = s.c(('g', j), lambda: mk(1, True)); scl = ease_back((t - hl) / 0.3) * (1.12 + 0.03 * math.sin((t - hl) * 7)); scl = max(scl, 1.0)
                    paste(cv, im, x, y, scl, al)
                else:
                    paste(cv, s.c(('c', j), lambda j=j: mk(j)), x, y, ease_back((t - tt) / 0.25), al * (1 - 0.45 * hv))
            if hv > 0:
                # red circle drawn around card 2, pointer emoji bobbing above
                R_ = (220, 220); ci = Image.new('RGBA', (2 * R_[0] + 20, 2 * R_[1] + 20), (0, 0, 0, 0))
                ImageDraw.Draw(ci).arc([10, 10, 2 * R_[0] + 10, 2 * R_[1] + 10], -100, -100 + 360 * ease_out((t - hl) / 0.45), fill=(235, 30, 30, 255), width=12)
                paste(cv, ci, 540, p['y'], 1.0, al)
            if p.get('chip_at') and t >= p['chip_at']:
                im = s.c('ch', lambda: pill('👀', p['chip'], 46, NAVY, (255, 255, 255, 248), GOLD))
                paste(cv, im, 540, p['y'] + 250, ease_back((t - p['chip_at']) / 0.25), al)
        elif k == 'big':
            ims = []; 
            for j, (txt, size, tt) in enumerate(p['items']):
                ims.append(s.c(('l', j), lambda txt=txt, size=size: shadowed(rich(toks(txt, p.get('base', WHITE)), font('Inter-Black.otf', size), maxw=980, stroke=max(4, size // 14), sc=(5, 8, 22)), 12, 8, 150)))
            tot = sum(im.height for im in ims) - 30 * (len(ims) - 1); y = p['y'] - tot / 2
            for j, (txt, size, tt) in enumerate(p['items']):
                im = ims[j]
                if t >= tt:
                    v = (t - tt) / 0.28
                    paste(cv, im, 540, y + im.height / 2 + (1 - ease_out(v)) * 40, 0.6 + 0.4 * ease_back(v), min(1, v * 2) * al)
                y += im.height - 30
        elif k == 'bigsec':
            # gold diagonal wipe
            if u < 0.45:
                x = -700 + (u / 0.45) * 2500
                band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(band)
                d.polygon([(x, 0), (x + 420, 0), (x - 280, H), (x - 700, H)], fill=(255, 201, 40, 235))
                d.polygon([(x + 450, 0), (x + 520, 0), (x - 180, H), (x - 250, H)], fill=(255, 255, 255, 200))
                cv.alpha_composite(band)
            cy_ = p.get('y', 820); a = ease_back((u - 0.12) / 0.35)
            if u > 0.12:
                def rays():
                    R_ = 620; im = Image.new('RGBA', (2 * R_, 2 * R_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                    for q in range(16):
                        a0 = q * 22.5; d.pieslice([0, 0, 2 * R_ - 1, 2 * R_ - 1], a0, a0 + 9, fill=(255, 201, 40, 38))
                    return im
                paste(cv, s.c('r', rays), 540, cy_, a, al, (u * 25) % 360)
                def circ():
                    R_ = 230; im = Image.new('RGBA', (2 * R_ + 24, 2 * R_ + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                    d.ellipse([0, 0, 2 * R_ + 23, 2 * R_ + 23], fill=WHITE); d.ellipse([12, 12, 2 * R_ + 11, 2 * R_ + 11], fill=GOLD)
                    n_ = rich([(str(p['n']), NAVY)], font('Inter-Black.otf', 330)); im.alpha_composite(n_, ((im.width - n_.width) // 2, (im.height - n_.height) // 2 - 22))
                    return shadowed(im, 20, 12, 170)
                paste(cv, s.c('c', circ), 540, cy_, a, al, -25 * (1 - ease_out((u - 0.12) / 0.35)))
                top = s.c('t', lambda: rich([('SEBAB', WHITE)], font('Inter-Black.otf', 96), stroke=6, sc=(5, 8, 22)))
                paste(cv, top, 540, cy_ - 360, ease_back((u - 0.25) / 0.3), al)
                lab = s.c('lb', lambda: rich([(p['label'], GOLD)], font('Inter-Black.otf', 104), stroke=7, sc=(5, 8, 22)))
                paste(cv, lab, 540, cy_ + 360, ease_back((u - 0.32) / 0.3), al)
        elif k == 'char':
            def mk():
                im = Image.open(f"{S}/stk/{p['name']}.png").convert('RGBA'); w = p.get('w', 430)
                im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
                return shadowed(im, 14, 8, 150)
            im = s.c('i', mk); a = ease_back(u / 0.3); v = s.t1 - t
            out_ = min(1, v / 0.12) if v < 0.12 else 1.0
            bob = 8 * math.sin(u * 3.2); rot = -10 * (1 - ease_out(u / 0.3)) + 1.5 * math.sin(u * 2.1)
            paste(cv, im, p.get('x', 540), p.get('y', 1220) + bob, a * (0.97 + 0.03 * out_) * (1 + 0.015 * math.sin(u * 4)), al * out_, rot)
        elif k == 'rain':
            rng = np.random.default_rng(7)
            for j in range(18):
                x = rng.uniform(60, 1020); sp = rng.uniform(900, 1500); d0 = rng.uniform(0, 0.6); sz = int(rng.uniform(80, 140))
                y = -100 + (u - d0) * sp
                if u > d0: paste(cv, emoji(p['emoji'], sz), x, y, 1, al, (u * 200 + j * 40) % 360 - 180)

overlays = [Ov(*o) for o in O]

QM = None
def qmarks():
    global QM
    if QM is None:
        QM = rich([('??', (40, 110, 230))], font('Inter-Black.otf', 700), stroke=16, sc=(255, 255, 255))
    return QM

def cap_img(words):
    f = font('Inter-ExtraBold.otf', 64)
    t = rich(words, f, maxw=860)
    b = rbox(t.width + 44, t.height + 22, 22, (0, 0, 0, 170)); b.alpha_composite(t, (22, 10))
    return b
_capc = {}

# ------------------------------------------------------------------ frame composer
OUT_N = int(2.6 * FPS)
_GB = None
def gfx_bg(t):
    global _GB
    if _GB is None:
        M = 160; w_, h_ = W + 2 * M, H + 2 * M
        y = np.linspace(0, 1, h_)[:, None, None]; x = np.linspace(0, 1, w_)[None, :, None]
        top = np.array([16, 28, 70.]); bot = np.array([4, 8, 26.])
        img = top * (1 - y) + bot * y + 0 * x
        for gx, gy, gr, col, st in ((0.15, 0.18, 0.55, (255, 190, 40), 0.20), (0.9, 0.75, 0.6, (40, 90, 220), 0.30)):
            r = np.sqrt(((x - gx) * w_ / h_) ** 2 + (y - gy) ** 2); g = np.clip(1 - r / gr, 0, 1) ** 2 * st
            img = img * (1 - g) + np.array(col, float) * g
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for gx in range(0, w_, 90): d.line([gx, 0, gx, h_], fill=(255, 255, 255, 10), width=2)
        for gy in range(0, h_, 90): d.line([0, gy, w_, gy], fill=(255, 255, 255, 10), width=2)
        # brand corner stripes (gold / dark)
        for k_ in range(5):
            o = k_ * 70
            d.polygon([(M - 200 + o, M), (M - 140 + o, M), (M, M - 140 + o), (M, M - 200 + o)], fill=(255, 201, 40, 230 if k_ % 2 == 0 else 0))
            X, Y = M + W, M + H
            d.polygon([(X + 200 - o, Y), (X + 140 - o, Y), (X, Y + 140 - o), (X, Y + 200 - o)], fill=(255, 201, 40, 230 if k_ % 2 == 0 else 0))
        d.polygon([(M, M + 330), (M, M + 360), (M + 360, M), (M + 330, M)], fill=(255, 201, 40, 255))
        d.polygon([(M + W, M + H - 330), (M + W, M + H - 360), (M + W - 360, M + H), (M + W - 330, M + H)], fill=(255, 201, 40, 255))
        rng = np.random.default_rng(5)
        for _ in range(26):
            cx, cy, rr = rng.integers(0, w_), rng.integers(0, h_), rng.integers(4, 10)
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 255, 255, int(rng.integers(20, 60))))
        im.alpha_composite(lay); _GB = im
    M = 160
    ox = M + 60 * math.sin(t / 5.0); oy = M + 60 * math.cos(t / 6.5)
    return _GB.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))

def compose(fr_raw, p, fi):
    """fi = global frame index"""
    t = fi / FPS; u = (fi - p['f0']) / FPS; dur = p['n'] / FPS
    op = p['op']
    if op.get('layout') == 'gfx':
        cv = gfx_bg(t)
        sh = op.get('shake')
        if sh and u < 0.6:
            rng = np.random.default_rng(fi); dx, dy = rng.uniform(-sh, sh, 2) * (1 - u / 0.6)
            cv = cv.transform(cv.size, Image.AFFINE, (1, 0, dx, 0, 1, dy))
        for o in [o for o in overlays if o.t0 <= t < o.t1]: o.draw(cv, t)
        watermark(cv, t)
        for c in captions:
            if c[0] <= t < c[1]:
                k = id(c)
                if k not in _capc: _capc[k] = cap_img(c[2])
                paste(cv, _capc[k], 540, 1505, 0.85 + 0.15 * ease_back((t - c[0]) / 0.12))
                break
        return cv.convert('RGB')
    lf_ = fi - p['f0']; g_ = [x for x in p['segs'] if x['f0'] <= lf_][-1]
    CF[:] = face_at(p['clip'], g_['s'] + (lf_ - g_['f0']) / FPS * SPEED)
    fr_raw = enhance(fr_raw)
    layout = op.get('layout', 'full')
    if layout == 'full':
        z = op.get('z', 1.0); z2 = op.get('z2')
        if z2: z = z + (z2 - z) * ease_io(u / dur)
        lf = fi - p['f0']; si = sum(1 for g in p['segs'] if g['f0'] <= lf) - 1
        if si % 2 == 1: z *= 1.07   # jump-cut punch-in on internal cuts
        dx = dy = 0
        sh = op.get('shake')
        if sh:
            rng = np.random.default_rng(fi); amp = sh * max(0.2, 1 - u * 1.5)
            dx, dy = rng.uniform(-amp, amp, 2)
        cv = cam_full(fr_raw, z, dx, dy)
    else:
        cv = cam_blur(fr_raw)
        if layout == 'pip':
            prev = pieces[p['i'] - 1]['op'].get('layout', 'full') if p['i'] > 0 else 'full'
            sc = ease_back(u / 0.25) if prev != 'pip' else 1.0
            person_pip(cv, fr_raw, sc)
    act = [o for o in overlays if o.t0 <= t < o.t1]
    full_br = False
    for o in act:
        if o.kind == 'broll': o.draw(cv, t); full_br = True
    for o in act:
        if o.kind != 'broll': o.draw(cv, t)
    watermark(cv, t)
    # captions
    cy = {'full': 1335, 'pip': 1125, 'blur': 1540}[layout]
    if full_br: cy = op.get('capy', 1335)
    for c in captions:
        if c[0] <= t < c[1]:
            k = id(c)
            if k not in _capc: _capc[k] = cap_img(c[2])
            v = (t - c[0]) / 0.12
            paste(cv, _capc[k], 540, cy, 0.85 + 0.15 * ease_back(v))
            break
    return cv.convert('RGB')

_obg = None
def outro(fi):
    global _obg
    t = fi / FPS; u = (fi - TOTAL) / FPS
    if _obg is None:
        _obg = gfx_bg(0)
    cv = _obg.copy()
    f = 1 + 0.03 * u
    cv = cv.resize((W, H), Image.BILINEAR, box=(W * (1 - 1 / f) / 2, H * (1 - 1 / f) / 2, W - W * (1 - 1 / f) / 2, H - H * (1 - 1 / f) / 2))
    big = shadowed(logo_img(600), 22, 12, 170)
    a = ease_out(u / 0.5)
    paste(cv, big, 540, 760 + (1 - a) * 40, 0.92 + 0.08 * a, a)
    if u > 0.5:
        tx = pill('🔔', OUTRO[0], 62, maxw=980)
        paste(cv, tx, 540, 1150, ease_back((u - 0.5) / 0.3))
    if u > 0.8:
        t2 = pill('✅', OUTRO[1], 38, NAVY, (255, 201, 40, 250), WHITE, maxw=1040)
        paste(cv, t2, 540, 1290, ease_back((u - 0.8) / 0.3))
    if getattr(SP, 'OUTRO_CHAR', None) and u > 0.9:
        im = Image.open(f"{S}/stk/{SP.OUTRO_CHAR}.png").convert('RGBA'); im = im.resize((380, int(im.height * 380 / im.width)), Image.LANCZOS)
        paste(cv, shadowed(im, 14, 8, 150), 540, 1560 + 8 * math.sin(u * 3), ease_back((u - 0.9) / 0.3))
    if u > 2.25:
        cv.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * min(1, (u - 2.25) / 0.35)))))
    return cv.convert('RGB')

# ------------------------------------------------------------------ workers
def render_range(a, b, out):
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for p in pieces:
      for g in p['segs']:
        G0 = p['f0'] + g['f0']
        lo = max(a, G0); hi = min(b, G0 + g['n'])
        if lo >= hi: continue
        st = g['s'] + (lo - G0) / FPS * SPEED
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{st + AOFF[p["clip"]]:.4f}', '-i', CLIPS[p['clip']], '-vf', f'setpts=(PTS-STARTPTS)/{SPEED},fps={FPS},{GRADE}', '-frames:v', str(hi - lo),
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        last = None
        for fi in range(lo, hi):
            buf = dec.stdout.read(720 * 1280 * 3)
            if len(buf) == 720 * 1280 * 3: last = np.frombuffer(buf, np.uint8).reshape(1280, 720, 3)
            enc.stdin.write(compose(last, p, fi).tobytes())
        dec.stdout.close(); dec.wait()
    for fi in range(max(a, TOTAL), min(b, TOTAL + OUT_N)):
        enc.stdin.write(outro(fi).tobytes())
    enc.stdin.close(); enc.wait()

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'info':
        print('pieces', len(pieces), 'frames', TOTAL + OUT_N, 'sec', (TOTAL + OUT_N) / FPS)
        for c in captions[:8]: print(round(c[0], 2), round(c[1], 2), ' '.join(w for w, _ in c[2]))
    elif cmd == 'still':
        # still <frame> <out.png>
        fi = int(sys.argv[2])
        if fi >= TOTAL: outro(fi).save(sys.argv[3]); sys.exit()
        p = [q for q in pieces if q['f0'] <= fi < q['f0'] + q['n']][0]
        g = [x for x in p['segs'] if x['f0'] <= fi - p['f0'] < x['f0'] + x['n']][0]
        st = g['s'] + (fi - p['f0'] - g['f0']) / FPS * SPEED
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{st + AOFF[p["clip"]]:.4f}', '-i', CLIPS[p['clip']], '-vf', GRADE, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        im = compose(np.frombuffer(raw, np.uint8).reshape(1280, 720, 3), p, fi)
        # warm previous overlays' state not needed
        im.save(sys.argv[3])
    elif cmd == 'range':
        render_range(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
