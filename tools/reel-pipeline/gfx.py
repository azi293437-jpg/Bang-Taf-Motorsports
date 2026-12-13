# Graphics helpers: fonts, palette, icons, cards (PIL)
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = '/tmp/claude-0/s/876099857218/scratchpad'
W, H = 1080, 1920

NAVY = (10, 16, 32)
PANEL = (13, 20, 40)
YELLOW = (255, 198, 41)
WHITE = (255, 255, 255)
EV = (0, 214, 170)
PET = (255, 84, 84)
GREY = (168, 178, 200)
INK = (6, 9, 18)

_fc = {}


def anton(size):
    k = ('a', size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f'{ROOT}/fonts/Anton.ttf', size)
    return _fc[k]


def mont(size, weight=800):
    k = ('m', size, weight)
    if k not in _fc:
        f = ImageFont.truetype(f'{ROOT}/fonts/Montserrat.ttf', size)
        f.set_variation_by_axes([weight])
        _fc[k] = f
    return _fc[k]


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = min(max(x, 0.0), 1.0)
    return 3 * x * x - 2 * x * x * x


def ease_back(x):
    x = min(max(x, 0.0), 1.0)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def text_size(font, s):
    b = font.getbbox(s)
    return b[2] - b[0], b[3] - b[1], b


def shadowed(img, radius=18, offset=(0, 10), alpha=150):
    """Return a new RGBA image (bigger) with soft drop shadow under img."""
    pad = radius * 3
    out = Image.new('RGBA', (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 255))
    sh.putalpha(a)
    out.alpha_composite(sh, (pad + offset[0], pad + offset[1]))
    out = out.filter(ImageFilter.GaussianBlur(radius))
    out.alpha_composite(img, (pad, pad))
    return out, pad


def panel(w, h, accent=YELLOW, r=34, fill=PANEL + (236,), border=(255, 255, 255, 38), accent_h=8):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], r, fill=fill, outline=border, width=3)
    if accent:
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
        bar = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(bar).rectangle([0, 0, w, accent_h], fill=accent + (255,))
        bar.putalpha(Image.composite(bar.split()[3], Image.new('L', (w, h), 0), m))
        im.alpha_composite(bar)
    return im


def chip(text, font, fg=INK, bg=YELLOW, padx=22, pady=10, r=14):
    tw, th, b = text_size(font, text)
    im = Image.new('RGBA', (tw + padx * 2, th + pady * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=bg + (255,) if len(bg) == 3 else bg)
    d.text((padx - b[0], pady - b[1]), text, font=font, fill=fg)
    return im


# ---------------- icons (drawn at 4x then downsampled) ----------------
def _canvas(s):
    return Image.new('RGBA', (s * 4, s * 4), (0, 0, 0, 0))


def _fin(im, s):
    return im.resize((s, s), Image.LANCZOS)


def icon_bolt(s, col):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    pts = [(58, 4), (18, 56), (46, 56), (38, 96), (82, 40), (54, 40), (64, 4)]
    d.polygon([(x * k, y * k) for x, y in pts], fill=col)
    return _fin(im, s)


def icon_pump(s, col):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    d.rounded_rectangle([14 * k, 10 * k, 62 * k, 92 * k], 8 * k, fill=col)
    d.rectangle([22 * k, 20 * k, 54 * k, 42 * k], fill=(0, 0, 0, 0))
    d.rectangle([8 * k, 86 * k, 68 * k, 96 * k], fill=col)
    d.line([(62 * k, 30 * k), (78 * k, 40 * k), (78 * k, 76 * k), (86 * k, 80 * k), (90 * k, 70 * k), (90 * k, 40 * k)], fill=col, width=int(7 * k), joint='curve')
    return _fin(im, s)


def icon_check(s, col, bg=None):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    if bg:
        d.ellipse([0, 0, 100 * k, 100 * k], fill=bg)
    d.line([(26 * k, 52 * k), (44 * k, 70 * k), (76 * k, 32 * k)], fill=col, width=int(12 * k), joint='curve')
    return _fin(im, s)


def icon_cross(s, col, bg=None):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    if bg:
        d.ellipse([0, 0, 100 * k, 100 * k], fill=bg)
    d.line([(30 * k, 30 * k), (70 * k, 70 * k)], fill=col, width=int(12 * k))
    d.line([(70 * k, 30 * k), (30 * k, 70 * k)], fill=col, width=int(12 * k))
    return _fin(im, s)


def icon_house(s, col):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    d.polygon([(50 * k, 6 * k), (94 * k, 46 * k), (6 * k, 46 * k)], fill=col)
    d.rectangle([16 * k, 44 * k, 84 * k, 94 * k], fill=col)
    # plug cut-out
    d.rounded_rectangle([38 * k, 56 * k, 62 * k, 78 * k], 4 * k, fill=(0, 0, 0, 0))
    d.rectangle([42 * k, 48 * k, 46 * k, 58 * k], fill=(0, 0, 0, 0))
    d.rectangle([54 * k, 48 * k, 58 * k, 58 * k], fill=(0, 0, 0, 0))
    d.rectangle([47 * k, 76 * k, 53 * k, 94 * k], fill=(0, 0, 0, 0))
    return _fin(im, s)


def icon_arrow_up(s, col):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    d.polygon([(50 * k, 6 * k), (90 * k, 50 * k), (64 * k, 50 * k), (64 * k, 94 * k), (36 * k, 94 * k), (36 * k, 50 * k), (10 * k, 50 * k)], fill=col)
    return _fin(im, s)


def icon_road(s, col):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    d.polygon([(38 * k, 4 * k), (62 * k, 4 * k), (96 * k, 96 * k), (4 * k, 96 * k)], fill=col)
    for y0 in (14, 40, 68):
        d.rectangle([47 * k, y0 * k, 53 * k, (y0 + 16) * k], fill=(0, 0, 0, 0))
    return _fin(im, s)


def icon_building(s, col):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    d.rectangle([18 * k, 6 * k, 82 * k, 96 * k], fill=col)
    for r in range(4):
        for c in range(3):
            x = 28 + c * 18; y = 16 + r * 18
            d.rectangle([x * k, y * k, (x + 9) * k, (y + 10) * k], fill=(0, 0, 0, 0))
    return _fin(im, s)


def icon_plug(s, col):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    d.rectangle([32 * k, 6 * k, 42 * k, 30 * k], fill=col)
    d.rectangle([58 * k, 6 * k, 68 * k, 30 * k], fill=col)
    d.rounded_rectangle([20 * k, 28 * k, 80 * k, 62 * k], 10 * k, fill=col)
    d.polygon([(30 * k, 62 * k), (70 * k, 62 * k), (58 * k, 78 * k), (42 * k, 78 * k)], fill=col)
    d.rectangle([45 * k, 76 * k, 55 * k, 96 * k], fill=col)
    return _fin(im, s)


def icon_heart(s, col):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    d.ellipse([8 * k, 14 * k, 52 * k, 58 * k], fill=col)
    d.ellipse([48 * k, 14 * k, 92 * k, 58 * k], fill=col)
    d.polygon([(10 * k, 44 * k), (90 * k, 44 * k), (50 * k, 90 * k)], fill=col)
    return _fin(im, s)


def icon_share(s, col):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    d.polygon([(56 * k, 8 * k), (96 * k, 46 * k), (56 * k, 84 * k), (56 * k, 62 * k), (10 * k, 70 * k), (24 * k, 36 * k), (56 * k, 30 * k)], fill=col)
    return _fin(im, s)


def icon_person_plus(s, col):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    d.ellipse([18 * k, 8 * k, 54 * k, 44 * k], fill=col)
    d.pieslice([4 * k, 50 * k, 68 * k, 120 * k], 180, 360, fill=col)
    d.rectangle([74 * k, 36 * k, 82 * k, 68 * k], fill=col)
    d.rectangle([62 * k, 48 * k, 94 * k, 56 * k], fill=col)
    return _fin(im, s)


def icon_comment(s, col):
    im = _canvas(s); d = ImageDraw.Draw(im); k = s * 4 / 100
    d.rounded_rectangle([6 * k, 10 * k, 94 * k, 72 * k], 22 * k, fill=col)
    d.polygon([(24 * k, 66 * k), (48 * k, 70 * k), (20 * k, 94 * k)], fill=col)
    for x in (30, 50, 70):
        d.ellipse([(x - 6) * k, 35 * k, (x + 6) * k, 47 * k], fill=(0, 0, 0, 0))
    return _fin(im, s)


def photo_card(path, w, h, r=28, crop_center=(0.5, 0.5), zoom=1.0):
    im = Image.open(path).convert('RGB')
    sc = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * sc + 0.5), int(im.height * sc + 0.5)), Image.LANCZOS)
    cx = int(im.width * crop_center[0]); cy = int(im.height * crop_center[1])
    x0 = min(max(cx - w // 2, 0), im.width - w); y0 = min(max(cy - h // 2, 0), im.height - h)
    im = im.crop((x0, y0, x0 + w, y0 + h)).convert('RGBA')
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    im.putalpha(m)
    return im


def grad_overlay(w, h, top_a=0, bot_a=220, col=INK, r=28):
    g = Image.new('L', (1, h))
    for y in range(h):
        g.putpixel((0, y), int(top_a + (bot_a - top_a) * (y / (h - 1)) ** 1.6))
    g = g.resize((w, h))
    im = Image.new('RGBA', (w, h), col + (0,))
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    from PIL import ImageChops
    im.putalpha(ImageChops.multiply(g, m))
    return im


def wrap(text, font, maxw):
    words = text.split(); lines = []; cur = ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if text_size(font, t)[0] <= maxw:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w_
    if cur: lines.append(cur)
    return lines
