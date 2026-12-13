# BANG TAF reel renderer: keyed presenter + branded set + cards + captions
import sys, os, math, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from gfx import *
from timeline import WORDS, CHUNKS, T, END_SPEECH, word_color
from key import key

FPS = 30
SW, SH = 540, 960
OUTRO = 3.2
TOTAL = END_SPEECH + 0.35 + OUTRO
NFR = int(round(TOTAL * FPS))
SRC_FRAMES = int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',f'{ROOT}/work/cut.mov'],capture_output=True,text=True).stdout.strip())
A = f'{ROOT}/assets'

# ------------------------------------------------------------------ anchors
t_story = T('bayangkan')
t_kawan = T('lepas')
t_tapi1 = T('tapi', t_kawan)
t_jadi1 = T('jadi', t_tapi1)
t_sekarang = T('sekarang')
t_dulu = T('dulu', t_sekarang)
t_harini = T('tapi', t_dulu)
t_sampai = T('sampai', t_harini)
t_ok = T('ini', t_sampai) - 0.2
t_pada = T('pada', t_ok)
t_dan = T('dan', t_pada)
t_makna = T('maknanya')
t_walaupun = T('walaupun')
t_tapi2 = T('tapi', t_walaupun)
t_evjimat = T('ev', T('orang', t_tapi2))
t_rumah = T('rumah', t_evjimat)
t_tetapi = T('tetapi')
t_apart = T('apartmen')
t_jarak = T('jarak')
t_awam = T('awam')
t_jadi2 = T('jadi', t_awam)
t_kpetrol = T('kereta', t_jadi2)
t_stesen = T('stesen')
t_siapa = T('jadi', t_stesen)
t_parking = T('parking')
t_pasang = T('pasang')
t_bandar = T('bandar')
t_evpatut = T('ev', t_bandar)
t_tapi3 = T('tapi', t_evpatut)
t_jauh = T('jauh', t_tapi3)
t_charging3 = T('charging', t_tapi3)
t_flex = T('fleksibiliti')
t_better = T('better')
t_kesim = T('kesimpulannya')
t_tolak = T('tolak')
t_tekno = T('teknologi')
t_kemampuan = T('kemampuan')
t_okcta = T('ok', t_kemampuan)
t_komen = T('komen')
t_follow = T('follow')
t_end = END_SPEECH + 0.35

# ------------------------------------------------------------------ layout modes
# person transform: out = F + (src - face) * s ; face src point
FACE = (270.0, 400.0)
MODES = {
    'full': (2.00, 540, 800),
    'mid': (1.80, 540, 1004),
    'card': (1.50, 540, 1190),
}
CAP_Y = {'full': 1330, 'mid': 1440, 'card': 1548}

mode_keys = [
    (0.0, 'mid'), (t_story - 0.05, 'full'), (t_kawan, 'card'), (t_sekarang, 'full'), (t_dulu, 'card'),
    (t_sampai, 'full'), (t_ok, 'card'), (t_tapi2, 'mid'), (t_evjimat, 'card'), (t_siapa - 0.05, 'card'),
    (t_kesim, 'card'), (t_okcta, 'card'), (t_end, 'card'),
]


def mode_at(t):
    """returns (s, Fx, Fy, capY) with 0.45s eased transitions"""
    cur = mode_keys[0][1]; prev = cur; tstart = -10
    for tk, m in mode_keys:
        if t >= tk:
            if m != cur:
                prev, cur, tstart = cur, m, tk
        else:
            break
    k = ease_in_out((t - tstart) / 0.45)
    a = MODES[prev]; b = MODES[cur]
    vals = [a[i] + (b[i] - a[i]) * k for i in range(3)]
    cy = CAP_Y[prev] + (CAP_Y[cur] - CAP_Y[prev]) * k
    return vals[0], vals[1], vals[2], cy


# jump-cut punch-ins: toggle zoom at range joints in full/mid mode
EDL = json.load(open(f'{ROOT}/work/edl.json'))
joints = [g['out_s'] for i, g in enumerate(EDL) if i and (EDL[i - 1]['range'] != g['range'] or (EDL[i - 1].get('next_gap') or 0) > 0.55)]


def zoom_at(t):
    n = sum(1 for j in joints if j <= t)
    z = 1.0 if n % 2 == 0 else 1.09
    # slow push-in during the reflective beat
    if t_sampai <= t < t_ok:
        z = 1.0 + 0.13 * ease_in_out((t - t_sampai) / (t_ok - t_sampai))
    return z


# ------------------------------------------------------------------ background set
def make_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - 540) / 900) ** 2 + ((yy - 760) / 1100) ** 2)
    c0 = np.array([24, 38, 74], np.float32); c1 = np.array([5, 8, 16], np.float32)
    k = np.clip(d, 0, 1)[..., None] ** 1.2
    bg = c0 * (1 - k) + c1 * k
    # faint diagonal pinstripes
    stripe = ((xx + yy * 0.6) % 46 < 2).astype(np.float32)[..., None] * 6
    return np.clip(bg + stripe, 0, 255).astype(np.float32)


BG = make_bg()


def photo_bg(path, dim=0.30, blur=22, tint=None):
    im = Image.open(path).convert('RGB')
    sc = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * sc) + 2, int(im.height * sc) + 2), Image.LANCZOS)
    x0 = (im.width - W) // 2; y0 = (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im).astype(np.float32)
    if tint is not None:
        a = a * 0.6 + np.array(tint, np.float32) * 0.4
    return a * dim + BG * (1 - dim) * 0.8


def split_hook_bg():
    l = Image.open(f'{A}/IMG_1583.png').convert('RGB'); r = Image.open(f'{A}/IMG_1580.png').convert('RGB')
    def fit(im, w, h):
        sc = max(w / im.width, h / im.height); im = im.resize((int(im.width * sc) + 2, int(im.height * sc) + 2), Image.LANCZOS)
        x0 = (im.width - w) // 2; y0 = (im.height - h) // 2
        return np.asarray(im.crop((x0, y0, x0 + w, y0 + h))).astype(np.float32)
    L = fit(l, W, H); R = fit(r, W, H)
    L = L * 0.55 + np.array(EV, np.float32) * 0.15
    R = R * 0.55 + np.array(PET, np.float32) * 0.15
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    m = np.clip(((xx - 540) + (yy - 960) * 0.25) / 6 + 0.5, 0, 1)[..., None]
    out = L * (1 - m) + R * m
    line = np.exp(-(((xx - 540) + (yy - 960) * 0.25) / 4) ** 2)[..., None] * np.array([255, 230, 150], np.float32)
    out = out * 0.75 + line
    return np.clip(out, 0, 255)


BGS = {
    'hook': split_hook_bg(),
    'studio': BG,
    'road': photo_bg(f'{A}/IMG_1579.png', 0.32),
    'charge': photo_bg(f'{A}/IMG_1583.png', 0.32),
    'fuel': photo_bg(f'{A}/IMG_1580.png', 0.30),
    'jam': photo_bg(f'{A}/IMG_1578.png', 0.30),
}
bg_keys = [(0, 'hook'), (t_story - 0.2, 'road'), (t_sekarang, 'studio'), (t_harini, 'charge'), (t_sampai, 'studio'),
           (t_tetapi, 'charge'), (t_kpetrol, 'fuel'), (t_siapa, 'studio'), (t_tapi3, 'road'), (t_kesim, 'studio')]


def bg_at(t):
    cur = 'hook'; prev = 'hook'; ts = -10
    for tk, k in bg_keys:
        if t >= tk:
            if k != cur: prev, cur, ts = cur, k, tk
    a = (t - ts) / 0.5
    if a >= 1: return BGS[cur]
    a = ease_in_out(a)
    return BGS[prev] * (1 - a) + BGS[cur] * a


# ------------------------------------------------------------------ presenter
wm = np.load(f'{ROOT}/work/wm_acc.npy') > 0.35
WM = np.zeros((SH, SW), np.uint8); WM[700:820, 430:540] = wm.astype(np.uint8) * 255
WM = cv2.dilate(WM, np.ones((11, 11), np.uint8))


def grade(rgb):
    f = rgb.astype(np.float32) / 255
    f = np.clip((f - 0.5) * 1.07 + 0.5 + 0.01, 0, 1)
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    f = lum[..., None] + (f - lum[..., None]) * 1.06
    f[..., 0] *= 1.015; f[..., 2] *= 0.985
    return np.clip(f * 255, 0, 255).astype(np.uint8)


def presenter(src, t):
    if t > 1.6:
        src = cv2.inpaint(src, WM, 5, cv2.INPAINT_TELEA)
    fg, a = key(src)
    a = a * EDGE
    fg = grade(fg)
    fg = cv2.filter2D(fg, -1, np.array([[0, -0.25, 0], [-0.25, 2, -0.25], [0, -0.25, 0]], np.float32))
    s, Fx, Fy, cy = mode_at(t)
    s *= zoom_at(t)
    M = np.array([[s, 0, Fx - FACE[0] * s], [0, s, Fy - FACE[1] * s]], np.float32)
    fgo = cv2.warpAffine(fg, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    # extend alpha at the bottom edge so body never floats
    ao = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    bottom_src = Fy + (SH - FACE[1]) * s
    if bottom_src < H:
        yb = int(bottom_src) - 2
        ao[yb:] = ao[yb - 1:yb][...]
        fgo[yb:] = fgo[yb - 1:yb]
    return fgo, np.clip(ao, 0, 1), cy


# ------------------------------------------------------------------ overlay elements
def place(canvas, im, x, y, alpha=1.0, scale=1.0, anchor='tl'):
    if alpha <= 0.01: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 0.999:
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    if anchor == 'c':
        x -= im.width // 2; y -= im.height // 2
    elif anchor == 'tc':
        x -= im.width // 2
    canvas.alpha_composite(im, (int(x), int(y)))


def life(t, t0, t1, fin=0.35, fout=0.25):
    """entry progress (0..1, eased later) and exit alpha"""
    if t < t0 or t > t1: return None
    return (t - t0) / fin, min(1.0, (t1 - t) / fout)


CARD_X, CARD_W = 70, 940


def card_anim(canvas, img, t, t0, t1, y, x=CARD_X, shadow=True):
    l = life(t, t0, t1)
    if not l: return
    p, out = l
    e = ease_back(p)
    a = min(1, p * 2.5) * out
    sc = 0.92 + 0.08 * e
    yy = y + (1 - ease_out(p)) * 50
    xx = x + img.width * (1 - sc) / 2
    place(canvas, img, xx, yy, a, sc)


_cache = {}


def cached(key_, fn):
    if key_ not in _cache: _cache[key_] = fn()
    return _cache[key_]


def S(im):  # add shadow, return (img, pad)
    return shadowed(im, 16, (0, 10), 160)


# ---- brand bug (top-left)
def brand_bug():
    lg = Image.open(f'{A}/logo_bt.png').convert('RGBA')
    w = 210; lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    im, pad = shadowed(lg, 10, (0, 4), 200)
    return im.crop((pad - 14, pad - 14, pad + lg.width + 14, pad + lg.height + 14))


BUG = brand_bug()


# ---- hook title
def hook_layer(canvas, t):
    if t > t_story + 0.1: return
    out = min(1, (t_story + 0.1 - t) / 0.25)
    fA = anton(210); fv = anton(90)
    # EV (left) and PETROL (right) slam in
    pe = ease_back(t / 0.35); pp = ease_back((t - 0.18) / 0.35)
    ev = cached('h_ev', lambda: S(txt_img('EV', fA, EV, stroke=6))[0])
    pt = cached('h_pt', lambda: S(txt_img('PETROL', fA, PET, stroke=6))[0])
    vs = cached('h_vs', lambda: S(txt_img('VS', fv, WHITE, stroke=5))[0])
    gap = 0
    x_ev = 60; x_pt = 1020 - pt.width + 48
    vs_x = (x_ev + ev.width - 48 + x_pt + 48) // 2
    place(canvas, ev, x_ev - (1 - pe) * 300, 170, min(1, t / 0.15) * out)
    place(canvas, pt, x_pt + (1 - pp) * 300, 170, min(1, max(0, t - 0.18) / 0.15) * out)
    if t > 0.3:
        place(canvas, vs, vs_x, 330, out, 0.8 + 0.2 * ease_back((t - 0.3) / 0.3), anchor='c')
    if t > 1.55:
        q = cached('h_q', lambda: S(chip('MANA LEBIH BERBALOI?', mont(56, 900), INK, YELLOW, 30, 18, 16))[0])
        p = ease_back((t - 1.55) / 0.35)
        place(canvas, q, 540, 480 - (1 - p) * 40, min(1, (t - 1.55) / 0.15) * out, 0.85 + 0.15 * p, anchor='tc')
    if t > 2.9:
        m = cached('h_m', lambda: S(chip('DI MALAYSIA • 2026', mont(30, 800), WHITE, (0, 0, 0, 170), 20, 10, 12))[0])
        place(canvas, m, 540, 610, min(1, (t - 2.9) / 0.2) * out, anchor='tc')


def txt_img(s, font, col, stroke=0, stroke_col=(0, 0, 0)):
    b = font.getbbox(s, stroke_width=stroke)
    im = Image.new('RGBA', (b[2] - b[0] + 4, b[3] - b[1] + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - b[0], 2 - b[1]), s, font=font, fill=col, stroke_width=stroke, stroke_fill=stroke_col)
    return im


# ---- lower third
def lower_third(canvas, t):
    t0 = t_story + 0.3; t1 = t_story + 0.3 + 3.4
    if not (t0 <= t <= t1): return
    lt = cached('lt', make_lower_third)
    p = ease_out((t - t0) / 0.45); out = min(1, (t1 - t) / 0.3)
    w = int(lt.width * p)
    if w < 2: return
    place(canvas, lt.crop((0, 0, w, lt.height)), 60, 1085, out)


def make_lower_third():
    lg = Image.open(f'{A}/logo_bt.png').convert('RGBA')
    lw = 190; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    f1 = mont(34, 900); f2 = mont(26, 700)
    w = 680; h = lg.height + 36
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 18, fill=(8, 12, 24, 230))
    d.rectangle([0, 0, 10, h], fill=YELLOW)
    im.alpha_composite(lg, (26, 18))
    x = 26 + lw + 24
    d.line([(x - 12, 24), (x - 12, h - 24)], fill=(255, 255, 255, 60), width=2)
    b = f1.getbbox('Proton Sales Advisor'); d.text((x - b[0], h // 2 - 44 - b[1]), 'Proton Sales Advisor', font=f1, fill=WHITE)
    b = f2.getbbox('Nasihat jujur sebelum beli'); d.text((x - b[0], h // 2 + 10 - b[1]), 'Nasihat jujur sebelum beli', font=f2, fill=YELLOW)
    return im


# ---- chat bubbles (story)
def bubble(label, text, col, align='l', w=760):
    fl = mont(24, 900); ft = mont(40, 800)
    lines = wrap(text, ft, w - 80)
    h = 70 + len(lines) * 52 + 26
    im = Image.new('RGBA', (w, h + 26), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 30, fill=(250, 250, 252, 250))
    tail = [(60, h - 2), (110, h - 2), (54, h + 24)] if align == 'l' else [(w - 60, h - 2), (w - 110, h - 2), (w - 54, h + 24)]
    d.polygon(tail, fill=(250, 250, 252, 250))
    c = chip(label, fl, WHITE, col, 14, 7, 10); im.alpha_composite(c, (34, 22))
    for i, ln in enumerate(lines):
        b = ft.getbbox(ln); d.text((38 - b[0], 76 + i * 52 - b[1]), ln, font=ft, fill=INK)
    return im


def story_layer(canvas, t):
    t_a0 = T('kawan') - 0.1
    if t_a0 <= t <= t_sekarang:
        A_ = cached('bA', lambda: S(bubble('KAWAN A', 'Beli EV lah! Tak payah isi minyak, kos perjalanan lagi murah & jimat.', EV))[0])
        dim = 0.55 if t > t_tapi1 else 1.0
        l = life(t, t_a0, t_sekarang)
        if l:
            p, out = l; e = ease_back(p)
            place(canvas, A_, 40 - (1 - e) * 60, 235 + (1 - ease_out(p)) * 30, min(1, p * 3) * out * dim, 0.9 + 0.1 * e)
    if t_tapi1 <= t <= t_sekarang:
        B_ = cached('bB', lambda: S(bubble('KAWAN B', 'Jangan beli EV dulu. Susah nak cari charging station!', PET, 'r'))[0])
        l = life(t, t_tapi1, t_sekarang)
        if l:
            p, out = l; e = ease_back(p)
            place(canvas, B_, W - B_.width - 40 + (1 - e) * 60, 485 + (1 - ease_out(p)) * 30, min(1, p * 3) * out, 0.9 + 0.1 * e)
    if t_jadi1 <= t <= t_sekarang:
        q = cached('siapa', lambda: S(chip('SIAPA YANG BETUL?', anton(92), INK, YELLOW, 34, 16, 18))[0])
        l = life(t, t_jadi1 + 0.45, t_sekarang)
        if l:
            p, out = l
            place(canvas, q, 540, 800, min(1, p * 3) * out, 0.6 + 0.4 * ease_back(p), anchor='c')


# ---- dulu vs hari ni
def era_card(stage):
    w, h = CARD_W, 480
    im = panel(w, h, YELLOW)
    d = ImageDraw.Draw(im)
    ft = mont(30, 900); fb = anton(70); fs = mont(30, 700)
    c = chip('PILIHAN KERETA DI MALAYSIA', ft, INK, YELLOW, 18, 9, 10); im.alpha_composite(c, ((w - c.width) // 2, 34))
    # left: dulu
    colw = (w - 60) // 2
    def col(x0, title, items, active):
        a = 255 if active else 110
        b = fb.getbbox(title); d.text((x0 + (colw - (b[2] - b[0])) // 2 - b[0], 120 - b[1]), title, font=fb, fill=(255, 255, 255, a))
        for i, (ic, label, cc) in enumerate(items):
            y = 230 + i * 72
            icn = ic(48, cc + (a,)); im.alpha_composite(icn, (x0 + 40, y))
            b = fs.getbbox(label); d.text((x0 + 104 - b[0], y + 8 - b[1]), label, font=fs, fill=(235, 238, 245, a))
    col(30, 'DULU', [(icon_pump, 'Petrol je', PET)], stage >= 0)
    d.line([(w // 2, 120), (w // 2, h - 50)], fill=(255, 255, 255, 50), width=3)
    if stage >= 1:
        col(30 + colw + 0, 'HARI NI', [(icon_pump, 'Petrol', PET), (icon_plug, 'Hibrid', YELLOW), (icon_bolt, 'Elektrik (EV)', EV)], True)
    return S(im)[0]


def era_layer(canvas, t):
    if not (t_dulu - 0.1 <= t <= t_sampai): return
    st = 1 if t >= t_harini else 0
    img = cached(f'era{st}', lambda: era_card(st))
    card_anim(canvas, img, t, t_dulu - 0.1, t_sampai, 200, CARD_X - 48)


# ---- facts
def fact_chip_layer(canvas, t):
    if not (t_ok - 0.05 <= t <= t_pada + 0.2): return
    c = cached('fakta', lambda: S(chip('FAKTA MENARIK', anton(110), INK, YELLOW, 40, 20, 20))[0])
    l = life(t, t_ok - 0.05, t_pada + 0.2)
    p, out = l
    place(canvas, c, 540, 460, min(1, p * 3) * out, 0.5 + 0.5 * ease_back(p), anchor='c')


def counter_card(t, t0, t1, value, tag, sub, src, plus=False):
    l = life(t, t0, t1)
    if not l: return None
    base = cached(('cc', tag), lambda: counter_base(tag, sub, src))
    p = (t - t0 - 0.25) / 1.3
    v = int(round(value * ease_out(p))) if p < 1 else value
    im = base.copy(); d = ImageDraw.Draw(im)
    s = f'{v:,}' + ('+' if plus and p >= 1 else '')
    f = anton(190); b = f.getbbox(s)
    pad = (im.width - CARD_W) // 2
    d.text((pad + (CARD_W - (b[2] - b[0])) // 2 - b[0], pad + 118 - b[1]), s, font=f, fill=WHITE)
    return im


def counter_base(tag, sub, src):
    w, h = CARD_W, 520
    im = panel(w, h, EV)
    d = ImageDraw.Draw(im)
    c = chip(tag, mont(32, 900), INK, YELLOW, 20, 10, 10); im.alpha_composite(c, ((w - c.width) // 2, 40))
    ic = icon_bolt(70, EV + (255,)); im.alpha_composite(ic, (60, 150))
    im.alpha_composite(ic.transpose(Image.FLIP_LEFT_RIGHT), (w - 130, 150))
    fs = mont(44, 800)
    for i, ln in enumerate(wrap(sub, fs, w - 120)):
        b = fs.getbbox(ln); d.text(((w - (b[2] - b[0])) // 2 - b[0], 350 + i * 56 - b[1]), ln, font=fs, fill=EV)
    f3 = mont(22, 600); b = f3.getbbox(src)
    d.text(((w - (b[2] - b[0])) // 2 - b[0], h - 48 - b[1]), src, font=f3, fill=GREY)
    return S(im)[0]


def facts_layer(canvas, t):
    t0 = T('merekodkan') - 0.4
    im = counter_card(t, t0, t_dan, 3798, 'NOVEMBER 2026', 'pendaftaran EV baharu di Malaysia', 'Sumber: data pendaftaran JPJ (dilaporkan paultan.org, Dis 2026)')
    if im: card_anim(canvas, im, t, t0, t_dan, 200, CARD_X - 48)
    im = counter_card(t, t_dan, t_makna, 61000, 'JANUARI – NOVEMBER 2026', 'EV telah didaftarkan tahun ini', 'Sumber: data pendaftaran JPJ (dilaporkan paultan.org, Dis 2026)', plus=True)
    if im: card_anim(canvas, im, t, t_dan, t_makna, 200, CARD_X - 48)
    if t_makna <= t <= t_tapi2:
        st = 1 if t >= t_walaupun else 0
        img = cached(f'mkt{st}', lambda: market_card(st))
        card_anim(canvas, img, t, t_makna, t_tapi2, 220, CARD_X - 48)


def market_card(st):
    w, h = CARD_W, 400
    im = panel(w, h, EV); d = ImageDraw.Draw(im)
    f = anton(62); fs = mont(30, 700)
    im.alpha_composite(icon_arrow_up(92, EV + (255,)), (54, 56))
    d.text((176, 50), 'PASARAN EV', font=f, fill=WHITE)
    d.text((178, 140), 'sedang berkembang', font=fs, fill=EV)
    if st:
        d.line([(50, 205), (w - 50, 205)], fill=(255, 255, 255, 50), width=2)
        im.alpha_composite(icon_pump(92, PET + (255,)), (54, 236))
        d.text((176, 230), 'TAPI PETROL', font=f, fill=WHITE)
        d.text((178, 320), 'masih pilihan utama', font=fs, fill=PET)
    return S(im)[0]


# ---- warning chip (mid mode)
def warn_layer(canvas, t):
    if not (t_tapi2 <= t <= t_evjimat): return
    c = cached('warn', lambda: S(warn_card())[0])
    card_anim(canvas, c, t, t_tapi2 + 0.15, t_evjimat, 210, (W - c.width) // 2)


def warn_card():
    w, h = 940, 230
    im = panel(w, h, PET); d = ImageDraw.Draw(im)
    f = anton(62); fs = mont(34, 700)
    s = 'EV TAK SEMESTINYA LEBIH MURAH'
    b = f.getbbox(s); d.text(((w - (b[2] - b[0])) // 2 - b[0], 44 - b[1]), s, font=f, fill=WHITE)
    s = 'untuk semua orang'
    b = fs.getbbox(s); d.text(((w - (b[2] - b[0])) // 2 - b[0], 150 - b[1]), s, font=fs, fill=PET)
    return im


# ---- home charging card
def home_card():
    w, h = CARD_W, 480
    im = panel(w, h, EV); d = ImageDraw.Draw(im)
    im.alpha_composite(icon_house(150, EV + (255,)), (60, 70))
    f = anton(66); fs = mont(30, 700); fx = mont(24, 600)
    d.text((250, 70), 'CAS DI RUMAH', font=f, fill=WHITE)
    d.text((252, 160), '= kos perjalanan paling jimat', font=fs, fill=EV)
    lines = ['Guna tarif elektrik domestik — biasanya', 'jauh lebih rendah berbanding cas awam.']
    for i, ln in enumerate(lines):
        d.text((60, 270 + i * 44), ln, font=mont(30, 600), fill=(225, 230, 240))
    d.text((60, h - 60), 'Kadar cas awam ditentukan oleh operator masing-masing.', font=fx, fill=GREY)
    return S(im)[0]


def home_layer(canvas, t):
    t0 = T('terutama') - 0.2
    if t0 <= t <= t_tetapi:
        card_anim(canvas, cached('home', home_card), t, t0, t_tetapi, 200, CARD_X - 48)


# ---- apartment / public charging checklist with photo
def public_card(n):
    w, h = CARD_W, 560
    im = panel(w, h, PET)
    ph = photo_card(f'{A}/IMG_1583.png', w - 40, 250, 22, (0.5, 0.55))
    im.alpha_composite(ph, (20, 20))
    im.alpha_composite(grad_overlay(w - 40, 250, 0, 200, r=22), (20, 20))
    d = ImageDraw.Draw(im)
    d.text((44, 216), 'BILA EV KURANG SESUAI?', font=anton(40), fill=WHITE)
    items = [(icon_building, 'Tinggal apartmen tanpa pengecas'), (icon_road, 'Jarak kerja jauh / long-distance'), (icon_plug, 'Bergantung pada cas awam')]
    for i, (ic, label) in enumerate(items[:n]):
        y = 300 + i * 82
        im.alpha_composite(icon_cross(56, WHITE + (255,), PET + (255,)), (44, y))
        im.alpha_composite(ic(46, (200, 208, 225, 255)), (118, y + 5))
        d.text((182, y + 8), label, font=mont(34, 700), fill=WHITE)
    return S(im)[0]


def public_layer(canvas, t):
    if not (t_tetapi <= t <= t_jadi2): return
    n = 1 + (t >= t_jarak - 0.1) + (t >= T('bergantung') - 0.1)
    card_anim(canvas, cached(f'pub{n}', lambda: public_card(n)), t, t_tetapi, t_jadi2, 200, CARD_X - 48)


def charger_stat_card(p):
    w, h = CARD_W, 470
    im = panel(w, h, YELLOW); d = ImageDraw.Draw(im)
    c = chip('TITIK CAS AWAM DI MALAYSIA', mont(30, 900), INK, YELLOW, 18, 9, 10); im.alpha_composite(c, (50, 40))
    v = int(7341 * ease_out(p))
    d.text((50, 105), f'{v:,}', font=anton(150), fill=WHITE)
    d.text((440, 150), 'setakat', font=mont(30, 600), fill=GREY)
    d.text((440, 190), '30 Sept 2026', font=mont(36, 800), fill=WHITE)
    # progress bar to 30,000 target
    x0, y0, bw, bh = 50, 320, w - 100, 34
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 17, fill=(255, 255, 255, 40))
    fr = 7341 / 30000 * ease_out(p)
    d.rounded_rectangle([x0, y0, x0 + max(bh, int(bw * fr)), y0 + bh], 17, fill=YELLOW)
    d.text((x0, y0 + 50), f'{int(round(fr * 100))}% daripada sasaran 30,000 menjelang 2030', font=mont(28, 700), fill=(230, 234, 242))
    d.text((x0, h - 44), 'Sumber: MITI (jawapan Parlimen, Nov 2026)', font=mont(22, 600), fill=GREY)
    return S(im)[0]


def charger_layer(canvas, t):
    if not (t_jadi2 <= t <= t_kpetrol): return
    p = min(1, (t - t_jadi2 - 0.2) / 1.2)
    key_ = ('cs', int(max(p, 0) * 40))
    img = cached(key_, lambda: charger_stat_card(max(p, 0)))
    card_anim(canvas, img, t, t_jadi2, t_kpetrol, 200, CARD_X - 48)


def fuel_card():
    w, h = CARD_W, 560
    im = panel(w, h, PET)
    ph = photo_card(f'{A}/IMG_1580.png', w - 40, 290, 22, (0.5, 0.5))
    im.alpha_composite(ph, (20, 20))
    im.alpha_composite(grad_overlay(w - 40, 290, 0, 210, r=22), (20, 20))
    d = ImageDraw.Draw(im)
    d.text((44, 250), 'STESEN MINYAK ADA DI MANA-MANA', font=anton(38), fill=WHITE)
    # price chips
    c1 = chip('RON95 BUDI95  RM1.99/L', mont(34, 900), INK, YELLOW, 18, 12, 12)
    c2 = chip('Tanpa subsidi  RM3.42/L', mont(34, 800), WHITE, (60, 66, 84), 18, 12, 12)
    im.alpha_composite(c1, (40, 340)); im.alpha_composite(c2, (40, 420))
    d.text((44, h - 46), 'Harga 10–16 Dis 2026 (Kementerian Kewangan). Harga berubah setiap minggu.', font=mont(21, 600), fill=GREY)
    return S(im)[0]


def fuel_layer(canvas, t):
    if not (t_kpetrol <= t <= t_siapa): return
    card_anim(canvas, cached('fuel', fuel_card), t, t_kpetrol, t_siapa, 200, CARD_X - 48)


# ---- who should choose
def choose_card(title, col, items, n, verdict, show_v):
    w, h = CARD_W, 590
    im = panel(w, h, col); d = ImageDraw.Draw(im)
    ic = (icon_bolt if col == EV else icon_pump)(74, col + (255,))
    im.alpha_composite(ic, (44, 36))
    d.text((134, 38), title, font=anton(62), fill=WHITE)
    for i, label in enumerate(items[:n]):
        y = 150 + i * 92
        im.alpha_composite(icon_check(60, INK + (255,), col + (255,)), (48, y))
        d.text((130, y + 8), label, font=mont(38, 800), fill=WHITE)
    if show_v:
        c = chip(verdict, mont(38, 900), INK, col, 24, 14, 14)
        im.alpha_composite(c, ((w - c.width) // 2, h - c.height - 34))
    return S(im)[0]


def choose_layer(canvas, t):
    if t_siapa <= t <= t_tapi3:
        n = (t >= t_parking - 0.3) + (t >= t_pasang - 0.2) + (t >= T('kebanyakan', t_pasang) - 0.1)
        v = t >= t_evpatut
        img = cached(('ch1', n, v), lambda: choose_card('SIAPA PATUT PILIH EV?', EV, ['Ada parking sendiri', 'Boleh pasang pengecas', 'Kebanyakan perjalanan dalam bandar'], n, 'EV PATUT DIPERTIMBANGKAN', v))
        card_anim(canvas, img, t, t_siapa, t_tapi3, 200, CARD_X - 48)
    if t_tapi3 <= t <= t_kesim:
        n = (t >= T('selalu', t_tapi3) - 0.1) + (t >= T('belum') - 0.1) + (t >= t_flex - 0.2)
        v = t >= t_better
        img = cached(('ch2', n, v), lambda: choose_card('PETROL LEBIH SESUAI JIKA…', PET, ['Kerap perjalanan jauh', 'Belum ada kemudahan cas', 'Mahu fleksibiliti isi minyak'], n, 'BETTER AMBIL PETROL', v))
        card_anim(canvas, img, t, t_tapi3, t_kesim, 200, CARD_X - 48)


# ---- conclusion
def concl_card(n):
    w, h = CARD_W, 600
    im = panel(w, h, YELLOW); d = ImageDraw.Draw(im)
    c = chip('KESIMPULAN', anton(58), INK, YELLOW, 26, 10, 12); im.alpha_composite(c, ((w - c.width) // 2, 36))
    rows = [('Jangan beli EV sebab', 'ikut trend je'), ('Jangan tolak EV sebab', 'dah biasa dengan petrol')]
    for i, (a, b) in enumerate(rows[:min(n, 2)]):
        y = 150 + i * 120
        im.alpha_composite(icon_cross(64, WHITE + (255,), PET + (255,)), (50, y + 8))
        d.text((140, y), a, font=mont(34, 600), fill=(220, 225, 235))
        d.text((140, y + 44), b, font=mont(40, 900), fill=WHITE)
    if n >= 3:
        d.line([(50, 410), (w - 50, 410)], fill=(255, 255, 255, 50), width=2)
        d.text((50, 432), 'PILIH IKUT', font=mont(32, 700), fill=GREY)
        d.text((50, 476), 'KEMAMPUAN & GAYA HIDUP', font=anton(70), fill=YELLOW)
    return S(im)[0]


def concl_layer(canvas, t):
    if not (t_kesim <= t <= t_okcta): return
    n = 1 + (t >= T('dan', t_kesim) - 0.1) + (t >= t_kemampuan - 0.3)
    card_anim(canvas, cached(('cc', n), lambda: concl_card(n)), t, t_kesim, t_okcta, 200, CARD_X - 48)


# ---- CTA
def cta_card(stage):
    w, h = CARD_W, 560
    im = panel(w, h, YELLOW); d = ImageDraw.Draw(im)
    s = 'KORANG PILIH YANG MANA?'
    f = anton(66); b = f.getbbox(s); d.text(((w - (b[2] - b[0])) // 2 - b[0], 40 - b[1]), s, font=f, fill=WHITE)
    bw = (w - 150) // 2
    for i, (lab, col, ic) in enumerate([('EV', EV, icon_bolt), ('PETROL', PET, icon_pump)]):
        x = 50 + i * (bw + 50); y = 150
        d.rounded_rectangle([x, y, x + bw, y + 190], 26, fill=col + (255,))
        im.alpha_composite(ic(80, INK + (255,)), (x + (bw - 80) // 2, y + 18))
        ff = anton(66); b = ff.getbbox(lab); d.text((x + (bw - (b[2] - b[0])) // 2 - b[0], y + 112 - b[1]), lab, font=ff, fill=INK)
    if stage >= 1:
        im.alpha_composite(icon_comment(64, YELLOW + (255,)), (60, 390))
        d.text((146, 392), 'KOMEN DI BAWAH', font=anton(54), fill=YELLOW)
        d.text((148, 462), 'Bang Taf nak tahu alasan korang', font=mont(30, 700), fill=(230, 234, 242))
    return S(im)[0]


def follow_bar():
    w, h = 900, 120
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    items = [(icon_person_plus, 'FOLLOW'), (icon_heart, 'LIKE'), (icon_share, 'SHARE')]
    bw = (w - 40) // 3
    for i, (ic, lab) in enumerate(items):
        x = i * (bw + 20)
        d.rounded_rectangle([x, 0, x + bw, h - 1], 24, fill=(8, 12, 24, 230), outline=YELLOW + (255,), width=3)
        im.alpha_composite(ic(52, YELLOW + (255,)), (x + 26, 34))
        d.text((x + 92, 36), lab, font=anton(46), fill=WHITE)
    return S(im)[0]


def cta_layer(canvas, t):
    if t_okcta <= t <= t_end:
        st = 1 if t >= t_komen - 0.2 else 0
        card_anim(canvas, cached(('cta', st), lambda: cta_card(st)), t, t_okcta, t_end, 200, CARD_X - 48)
    if t_follow - 0.3 <= t <= t_end:
        fb = cached('fb', follow_bar)
        l = life(t, t_follow - 0.3, t_end)
        p, out = l
        place(canvas, fb, 540, 815 + (1 - ease_out(p)) * 40, min(1, p * 3) * out, 0.9 + 0.1 * ease_back(p), anchor='tc')


# ---- captions
def caption_layer(canvas, t, cy):
    if t < t_story - 0.05 or t > END_SPEECH + 0.3: return
    ch = None
    for c in CHUNKS:
        if c['s'] - 0.04 <= t < c['e']:
            ch = c; break
    if not ch: return
    f = mont(66, 900)
    words = [(w['w'][:-1] if w['w'].endswith('.') else w['w']).upper() for w in ch['words']]
    sp = text_size(f, ' ')[0] * 0.55 + 6
    ws = [text_size(f, w)[0] for w in words]
    total = sum(ws) + sp * (len(words) - 1)
    scale = min(1.0, 920 / total)
    p = (t - ch['s']) / 0.12
    pop = 0.86 + 0.14 * ease_back(p)
    key_ = ('cap', id(ch))
    # render line image with active word highlight
    act = -1
    for i, w in enumerate(ch['words']):
        if w['s'] - 0.03 <= t: act = i
    k2 = (id(ch), act)
    def mk():
        hgt = 110
        im = Image.new('RGBA', (int(total) + 60, hgt + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        x = 30
        for i, (w, wd) in enumerate(zip(words, ws)):
            colk = word_color(ch['words'][i]['w'])
            col = {'ev': EV, 'pet': PET, 'y': YELLOW}.get(colk, WHITE)
            if i == act and colk is None: col = YELLOW
            if i > act: col = tuple(int(c * 0.82) for c in col)
            b = f.getbbox(w, stroke_width=7)
            d.text((x - f.getbbox(w)[0], 20 - f.getbbox(w)[1]), w, font=f, fill=col, stroke_width=7, stroke_fill=(0, 0, 0))
            x += wd + sp
        sh = im.copy(); sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        a = im.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.6)
        sh.putalpha(a)
        out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.alpha_composite(sh, (0, 6)); out.alpha_composite(im)
        return out
    img = cached(('capimg',) + k2, mk)
    place(canvas, img, 540, cy, 1.0, scale * pop, anchor='c')


# ---- outro
def outro_card():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lg = Image.open(f'{A}/logo_bt.png').convert('RGBA')
    lw = 760; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    sh, pad = shadowed(lg, 24, (0, 12), 200)
    im.alpha_composite(sh, ((W - lg.width) // 2 - pad, 470 - pad))
    y = 470 + lg.height + 40
    s = 'PROTON SALES ADVISOR'; f = mont(44, 800); b = text_size(f, s)[0]
    d.text(((W - b) // 2, y), s, font=f, fill=WHITE)
    d.rectangle([W // 2 - 120, y + 80, W // 2 + 120, y + 86], fill=YELLOW)
    for i, s in enumerate(['Fahamkan dulu, baru beli.', 'Komen atau DM untuk info lanjut']):
        f = mont(40 if i == 0 else 34, 700 if i == 0 else 600); b = text_size(f, s)[0]
        d.text(((W - b) // 2, y + 120 + i * 70), s, font=f, fill=(230, 234, 242) if i == 0 else EV)
    return im


def outro_layer(canvas, t):
    if t < t_end - 0.4: return
    a = min(1, (t - t_end + 0.4) / 0.5)
    o = cached('outro', outro_card)
    sc = 0.94 + 0.06 * ease_out(a)
    place(canvas, o, 540, 960, a, sc, anchor='c')


# ------------------------------------------------------------------ frame
def frame(t, src_rgb):
    bg = bg_at(t)
    fg, a, cy = presenter(src_rgb, t)
    # fade presenter out for the outro
    if t > t_end - 0.4:
        k = 1 - min(1, (t - t_end + 0.4) / 0.4)
        a = a * k
    a3 = a[..., None]
    base = bg * (1 - a3) + fg.astype(np.float32) * a3
    if t > t_end - 0.4:
        dk = min(1, (t - t_end + 0.4) / 0.5)
        base = base * (1 - 0.55 * dk)
    # vignette
    base *= VIG
    cv = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    hook_layer(cv, t)
    story_layer(cv, t)
    era_layer(cv, t)
    fact_chip_layer(cv, t)
    facts_layer(cv, t)
    warn_layer(cv, t)
    home_layer(cv, t)
    public_layer(cv, t)
    charger_layer(cv, t)
    fuel_layer(cv, t)
    choose_layer(cv, t)
    concl_layer(cv, t)
    cta_layer(cv, t)
    lower_third(cv, t)
    if t < t_end - 0.3:
        if t >= t_story - 0.1:
            place(cv, BUG, 40, 100, min(1, (t - t_story + 0.1) / 0.3))
    caption_layer(cv, t, cy)
    outro_layer(cv, t)
    return np.asarray(cv.convert('RGB'))


_ey, _ex = np.mgrid[0:SH, 0:SW].astype(np.float32)
EDGE = (np.clip(_ex / 36, 0, 1) * np.clip((SW - 1 - _ex) / 36, 0, 1)).astype(np.float32)
EDGE = EDGE ** 0.8
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.28 * np.clip(np.sqrt(((xx - 540) / 760) ** 2 + ((yy - 960) / 1200) ** 2) - 0.45, 0, 1) ** 1.5)[..., None]


def run(f0, f1, out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{f0 / FPS:.4f}', '-i', f'{ROOT}/work/cut.mov', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    last = None
    for fi in range(f0, f1):
        t = fi / FPS
        if fi < SRC_FRAMES:
            b = p.stdout.read(SW * SH * 3)
            if len(b) == SW * SH * 3:
                last = np.frombuffer(b, np.uint8).reshape(SH, SW, 3).copy()
        enc.stdin.write(frame(t, last).tobytes())
    enc.stdin.close(); enc.wait(); p.kill()


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        ts = [float(x) for x in sys.argv[2].split(',')]
        for t in ts:
            fi = int(t * FPS)
            r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{min(fi, SRC_FRAMES - 1) / FPS:.4f}', '-i', f'{ROOT}/work/cut.mov', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
            src = np.frombuffer(r.stdout, np.uint8).reshape(SH, SW, 3).copy()
            Image.fromarray(frame(t, src)).save(f'{ROOT}/work/still_{t:06.2f}.jpg', quality=88)
    elif sys.argv[1] == 'info':
        print('TOTAL', TOTAL, 'NFR', NFR, 'end', t_end)
    else:
        f0, f1 = int(sys.argv[2]), int(sys.argv[3])
        run(f0, min(f1, NFR), sys.argv[4])
