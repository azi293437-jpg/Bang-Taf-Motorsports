#!/usr/bin/env python3
"""Bang Taf Motorsport - TikTok explainer video generator.

Renders a 1080x1920 vertical video (30 fps) with PIL + numpy, generates a
music bed and sound effects with numpy, then muxes everything with ffmpeg.

Usage:  python3 make_video.py <logo-image> <car-photo> <output.mp4>
"""
import math
import os
import random
import subprocess
import sys
import wave
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
SR = 44100

# ---------------------------------------------------------------- palette
BG = (11, 11, 13)
GOLD = (247, 196, 22)
GOLD_L = (255, 224, 102)
WHITE = (255, 255, 255)
GREY = (150, 150, 158)
RED = (232, 56, 48)
GREEN = (48, 209, 108)
BLACK = (0, 0, 0)

FONT_DIR = "/usr/share/fonts/opentype/inter/"
FONTS = {
    "blackit": "Inter-BlackItalic.otf",
    "black": "Inter-Black.otf",
    "xbold": "Inter-ExtraBold.otf",
    "xboldit": "Inter-ExtraBoldItalic.otf",
    "bold": "Inter-Bold.otf",
}


@lru_cache(maxsize=None)
def font(kind, size):
    return ImageFont.truetype(FONT_DIR + FONTS[kind], size)


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_cubic(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_out_back(x, s=1.9):
    x = clamp(x)
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def ease_in_out(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- sprites
def with_alpha(img, a):
    if a >= 0.999:
        return img
    img = img.copy()
    alpha = img.getchannel("A").point(lambda v: int(v * a))
    img.putalpha(alpha)
    return img


def paste(canvas, sprite, cx, cy, scale=1.0, alpha=1.0, anchor="c"):
    if alpha <= 0.003 or scale <= 0.01:
        return
    if abs(scale - 1) > 0.002:
        w = max(1, int(sprite.width * scale))
        h = max(1, int(sprite.height * scale))
        sprite = sprite.resize((w, h), Image.BICUBIC)
    sprite = with_alpha(sprite, alpha)
    if anchor == "c":
        x, y = int(cx - sprite.width / 2), int(cy - sprite.height / 2)
    elif anchor == "l":
        x, y = int(cx), int(cy - sprite.height / 2)
    else:  # right
        x, y = int(cx - sprite.width), int(cy - sprite.height / 2)
    if 0 <= x and 0 <= y and x + sprite.width <= W and y + sprite.height <= H:
        canvas.alpha_composite(sprite, (x, y))
    else:
        _safe_composite(canvas, sprite, x, y)


def _safe_composite(canvas, sprite, x, y):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.paste(sprite, (x, y))
    canvas.alpha_composite(layer)


def pop(canvas, sprite, cx, cy, t, start, dur=0.35, anchor="c"):
    """Pop-in with overshoot."""
    p = (t - start) / dur
    if p <= 0:
        return
    s = ease_out_back(p)
    paste(canvas, sprite, cx, cy, scale=max(0.01, s), alpha=clamp(p * 2.5), anchor=anchor)


@lru_cache(maxsize=None)
def text_sprite(text, kind, size, color, stroke=0, stroke_color=BLACK, shadow=True, glow=None):
    f = font(kind, size)
    pad = stroke + 30
    bbox = f.getbbox(text, stroke_width=stroke)
    w = bbox[2] - bbox[0] + pad * 2
    h = bbox[3] - bbox[1] + pad * 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ox, oy = pad - bbox[0], pad - bbox[1]
    if glow:
        g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((ox, oy), text, font=f, fill=glow + (200,), stroke_width=stroke + 4,
                               stroke_fill=glow + (200,))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
    if shadow:
        s = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(s).text((ox + 6, oy + 8), text, font=f, fill=(0, 0, 0, 170), stroke_width=stroke,
                               stroke_fill=(0, 0, 0, 170))
        img.alpha_composite(s.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(img).text((ox, oy), text, font=f, fill=color + (255,), stroke_width=stroke,
                             stroke_fill=stroke_color + (255,))
    return img


def runs_sprite(runs, kind, size, stroke=0):
    """Multi-colour single line: runs = ((text, colour), ...)."""
    parts = [text_sprite(t, kind, size, c, stroke) for t, c in runs]
    f = font(kind, size)
    widths = [f.getlength(t) for t, _ in runs]
    pad = parts[0].width - widths[0]
    w = int(sum(widths) + pad)
    h = max(p.height for p in parts)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = 0
    for p, wd in zip(parts, widths):
        img.alpha_composite(p, (int(x), 0))
        x += wd
    return img


_runs_cache = {}


def runs(runs_, kind, size, stroke=0):
    key = (runs_, kind, size, stroke)
    if key not in _runs_cache:
        _runs_cache[key] = runs_sprite(runs_, kind, size, stroke)
    return _runs_cache[key]


@lru_cache(maxsize=None)
def pill(text, color, filled=False, size=40):
    f = font("xbold", size)
    tw = f.getlength(text)
    bb = f.getbbox(text)
    th = bb[3] - bb[1]
    padx, pady, border = 34, 20, 4
    w, h = int(tw + padx * 2), int(th + pady * 2)
    m = 24
    img = Image.new("RGBA", (w + m * 2, h + m * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((m, m + 6, m + w, m + h + 6), radius=h // 2, fill=(0, 0, 0, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    if filled:
        d.rounded_rectangle((m, m, m + w, m + h), radius=h // 2, fill=color + (255,))
        tc = BLACK if sum(color) > 400 else WHITE
    else:
        d.rounded_rectangle((m, m, m + w, m + h), radius=h // 2, fill=color + (34,), outline=color + (255,),
                            width=border)
        tc = color
    d.text((m + padx, m + pady - bb[1]), text, font=f, fill=tc + (255,))
    return img


# ---------------------------------------------------------------- icons (drawn 2x, downsampled)
def _canvas(sz):
    img = Image.new("RGBA", (sz * 2, sz * 2), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _finish(img, sz, glow=GOLD):
    img = img.resize((sz, sz), Image.LANCZOS)
    out = Image.new("RGBA", (sz + 80, sz + 80), (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", out.size, (0, 0, 0, 0))
        g.paste(Image.new("RGBA", img.size, glow + (110,)), (40, 40), img)
        out.alpha_composite(g.filter(ImageFilter.GaussianBlur(26)))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", img.size, (0, 0, 0, 160)), (48, 56), img)
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    out.alpha_composite(img, (40, 40))
    return out


def icon_tyre(sz=420):
    img, d = _canvas(sz)
    S = sz * 2
    c = S / 2
    r = S * 0.47
    d.ellipse((c - r, c - r, c + r, c + r), fill=(28, 28, 30))
    # tread blocks
    for i in range(36):
        a = i * 2 * math.pi / 36
        pts = []
        for da, rr in ((-0.05, r), (0.05, r), (0.035, r * 0.9), (-0.035, r * 0.9)):
            pts.append((c + rr * math.cos(a + da), c + rr * math.sin(a + da)))
        d.polygon(pts, fill=(55, 55, 58))
    r2 = r * 0.86
    d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=(20, 20, 22))
    r3 = r * 0.62
    d.ellipse((c - r3, c - r3, c + r3, c + r3), fill=(200, 200, 206))
    r4 = r * 0.56
    d.ellipse((c - r4, c - r4, c + r4, c + r4), fill=(40, 40, 44))
    for i in range(5):  # spokes
        a = i * 2 * math.pi / 5 - math.pi / 2
        w = 0.17
        pts = [(c + r * 0.12 * math.cos(a - 0.9), c + r * 0.12 * math.sin(a - 0.9)),
               (c + r4 * math.cos(a - w), c + r4 * math.sin(a - w)),
               (c + r4 * math.cos(a + w), c + r4 * math.sin(a + w)),
               (c + r * 0.12 * math.cos(a + 0.9), c + r * 0.12 * math.sin(a + 0.9))]
        d.polygon(pts, fill=(215, 215, 222))
    r5 = r * 0.15
    d.ellipse((c - r5, c - r5, c + r5, c + r5), fill=GOLD)
    r6 = r * 0.06
    d.ellipse((c - r6, c - r6, c + r6, c + r6), fill=(60, 50, 10))
    # brake caliper peeking (gold)
    d.arc((c - r4 * 0.92, c - r4 * 0.92, c + r4 * 0.92, c + r4 * 0.92), 200, 250, fill=GOLD, width=int(S * 0.04))
    return _finish(img, sz)


def icon_oil(sz=420):
    img, d = _canvas(sz)
    S = sz * 2
    cx = S / 2
    # drop: circle + triangle
    r = S * 0.3
    cy = S * 0.62
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GOLD)
    d.polygon([(cx, S * 0.06), (cx - r * 0.93, cy - r * 0.36), (cx + r * 0.93, cy - r * 0.36)], fill=GOLD)
    # darker inner drop (oil) + highlight
    r2 = r * 0.8
    d.ellipse((cx - r2, cy - r2 + 10, cx + r2, cy + r2 + 10), fill=(32, 26, 8))
    d.polygon([(cx, S * 0.16), (cx - r2 * 0.9, cy - r2 * 0.3), (cx + r2 * 0.9, cy - r2 * 0.3)], fill=(32, 26, 8))
    d.ellipse((cx - r2 * 0.55, cy - r2 * 0.25, cx - r2 * 0.25, cy + r2 * 0.25), fill=(255, 235, 150))
    f = font("blackit", int(S * 0.1))
    d.text((cx + 20, cy + r2 * 0.35), "5W-30", font=f, fill=GOLD, anchor="mm")
    return _finish(img, sz)


def icon_brake(sz=420):
    img, d = _canvas(sz)
    S = sz * 2
    c = S / 2
    r = S * 0.44
    d.ellipse((c - r, c - r, c + r, c + r), fill=(170, 170, 178))
    d.ellipse((c - r * 0.97, c - r * 0.97, c + r * 0.97, c + r * 0.97), fill=(140, 140, 148))
    for ring, n in ((0.8, 18), (0.66, 14)):
        for i in range(n):
            a = i * 2 * math.pi / n + ring
            x, y = c + r * ring * math.cos(a), c + r * ring * math.sin(a)
            hr = S * 0.018
            d.ellipse((x - hr, y - hr, x + hr, y + hr), fill=(60, 60, 66))
    r2 = r * 0.45
    d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=(90, 90, 98))
    for i in range(5):
        a = i * 2 * math.pi / 5
        x, y = c + r2 * 0.6 * math.cos(a), c + r2 * 0.6 * math.sin(a)
        hr = S * 0.025
        d.ellipse((x - hr, y - hr, x + hr, y + hr), fill=(40, 40, 44))
    r3 = r2 * 0.3
    d.ellipse((c - r3, c - r3, c + r3, c + r3), fill=(30, 30, 34))
    # caliper (red) on upper right
    d.arc((c - r * 1.02, c - r * 1.02, c + r * 1.02, c + r * 1.02), 280, 350, fill=RED, width=int(S * 0.13))
    f = font("blackit", int(S * 0.045))
    d.text((c + r * 0.62, c - r * 0.62), "BT", font=f, fill=WHITE, anchor="mm")
    return _finish(img, sz, glow=RED)


def icon_battery(sz=420):
    img, d = _canvas(sz)
    S = sz * 2
    x0, y0, x1, y1 = S * 0.1, S * 0.28, S * 0.9, S * 0.86
    d.rounded_rectangle((S * 0.2, S * 0.17, S * 0.34, S * 0.3), radius=14, fill=(200, 200, 206))
    d.rounded_rectangle((S * 0.66, S * 0.17, S * 0.8, S * 0.3), radius=14, fill=(200, 200, 206))
    d.rounded_rectangle((x0, y0, x1, y1), radius=40, fill=(32, 32, 36))
    d.rounded_rectangle((x0, y0, x1, y0 + S * 0.12), radius=40, fill=GOLD)
    d.rectangle((x0, y0 + S * 0.07, x1, y0 + S * 0.12), fill=GOLD)
    f = font("black", int(S * 0.11))
    d.text((S * 0.27, y0 + S * 0.06), "+", font=f, fill=BLACK, anchor="mm")
    d.text((S * 0.73, y0 + S * 0.055), "–", font=f, fill=BLACK, anchor="mm")
    # bolt
    cx, cy = S / 2, S * 0.62
    k = S * 0.0021
    bolt = [(20, -95), (-45, 10), (0, 10), (-20, 95), (45, -15), (2, -15), (25, -95)]
    d.polygon([(cx + x * k, cy + y * k) for x, y in bolt], fill=GOLD)
    return _finish(img, sz)


def icon_light(sz=420):
    img, d = _canvas(sz)
    S = sz * 2
    # headlight housing (rounded trapezoid) + beams + rain drops
    d.rounded_rectangle((S * 0.08, S * 0.3, S * 0.5, S * 0.7), radius=70, fill=(40, 40, 46))
    d.ellipse((S * 0.14, S * 0.36, S * 0.42, S * 0.64), fill=(255, 245, 200))
    d.ellipse((S * 0.2, S * 0.42, S * 0.36, S * 0.58), fill=WHITE)
    for i, yy in enumerate((0.33, 0.42, 0.5, 0.58, 0.67)):
        d.line((S * 0.56, S * yy, S * 0.9, S * (yy + (yy - 0.5) * 0.6)), fill=GOLD_L, width=int(S * 0.035))
    for (x, y) in ((0.62, 0.12), (0.82, 0.2), (0.72, 0.8), (0.9, 0.86), (0.18, 0.12)):
        r = S * 0.04
        X, Y = S * x, S * y
        d.ellipse((X - r, Y - r + r * 0.6, X + r, Y + r + r * 0.6), fill=(110, 190, 255))
        d.polygon([(X, Y - r * 1.3), (X - r * 0.93, Y + r * 0.3), (X + r * 0.93, Y + r * 0.3)], fill=(110, 190, 255))
    return _finish(img, sz)


def icon_car(w=860, body=(235, 235, 240), accent=GOLD, glow=GOLD):
    S = 2
    cw, ch = 1000, 380
    img = Image.new("RGBA", (cw * S, ch * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = lambda pts: [(x * S, y * S) for x, y in pts]
    bodyp = [(30, 262), (40, 212), (90, 190), (250, 168), (360, 98), (420, 86), (610, 86), (700, 120),
             (790, 168), (930, 186), (972, 214), (975, 262), (955, 292), (40, 292)]
    d.polygon(k(bodyp), fill=body)
    d.polygon(k([(388, 108), (505, 104), (505, 170), (300, 172)]), fill=(28, 30, 36))
    d.polygon(k([(520, 104), (602, 104), (690, 168), (520, 170)]), fill=(28, 30, 36))
    d.polygon(k([(60, 236), (960, 222), (962, 236), (60, 250)]), fill=accent)  # stripe
    d.polygon(k([(880, 196), (960, 202), (958, 214), (884, 212)]), fill=(255, 250, 220))  # headlight
    d.polygon(k([(36, 210), (70, 202), (70, 222), (36, 226)]), fill=RED)  # taillight
    for wx in (230, 790):
        d.ellipse(k([(wx - 82, 210), (wx + 82, 374)]), fill=(15, 15, 17))
        d.ellipse(k([(wx - 82, 210), (wx + 82, 374)]), fill=(20, 20, 22))
        d.ellipse(k([(wx - 50, 242), (wx + 50, 342)]), fill=(190, 190, 198))
        d.ellipse(k([(wx - 40, 252), (wx + 40, 332)]), fill=(45, 45, 50))
        for i in range(5):
            a = i * 2 * math.pi / 5
            d.line(k([(wx, 292), (wx + 40 * math.cos(a), 292 + 40 * math.sin(a))]), fill=(200, 200, 208),
                   width=10 * S)
        d.ellipse(k([(wx - 10, 282), (wx + 10, 302)]), fill=accent)
    img = img.resize((cw, ch), Image.LANCZOS)
    h = int(ch * w / cw)
    img = img.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    g = Image.new("RGBA", out.size, (0, 0, 0, 0))
    g.paste(Image.new("RGBA", img.size, glow + (90,)), (40, 40), img)
    out.alpha_composite(g.filter(ImageFilter.GaussianBlur(24)))
    out.alpha_composite(img, (40, 40))
    return out


def icon_bookmark(sz=360):
    img, d = _canvas(sz)
    S = sz * 2
    d.polygon([(S * .22, S * .08), (S * .78, S * .08), (S * .78, S * .92), (S * .5, S * .7), (S * .22, S * .92)],
              fill=GOLD)
    d.polygon([(S * .3, S * .16), (S * .7, S * .16), (S * .7, S * .3), (S * .3, S * .3)], fill=(255, 230, 120))
    return _finish(img, sz)


def icon_heart(sz=170, color=RED):
    img, d = _canvas(sz)
    S = sz * 2
    r = S * 0.24
    d.ellipse((S * .5 - 2 * r + 6, S * .18, S * .5 + 6, S * .18 + 2 * r), fill=color)
    d.ellipse((S * .5 - 6, S * .18, S * .5 + 2 * r - 6, S * .18 + 2 * r), fill=color)
    d.polygon([(S * .06, S * .46), (S * .94, S * .46), (S * .5, S * .9)], fill=color)
    return _finish(img, sz, glow=color)


def icon_comment(sz=170, color=WHITE):
    img, d = _canvas(sz)
    S = sz * 2
    d.ellipse((S * .06, S * .1, S * .94, S * .8), fill=color)
    d.polygon([(S * .22, S * .62), (S * .14, S * .94), (S * .45, S * .74)], fill=color)
    for x in (.3, .5, .7):
        r = S * .055
        d.ellipse((S * x - r, S * .45 - r, S * x + r, S * .45 + r), fill=(20, 20, 24))
    return _finish(img, sz, glow=None)


def icon_plus(sz=170, color=GOLD):
    img, d = _canvas(sz)
    S = sz * 2
    d.ellipse((S * .05, S * .05, S * .95, S * .95), fill=color)
    w = S * .09
    d.rounded_rectangle((S * .5 - w, S * .24, S * .5 + w, S * .76), radius=int(w), fill=BLACK)
    d.rounded_rectangle((S * .24, S * .5 - w, S * .76, S * .5 + w), radius=int(w), fill=BLACK)
    return _finish(img, sz)


def icon_warning(sz=300):
    img, d = _canvas(sz)
    S = sz * 2
    d.polygon([(S * .5, S * .06), (S * .96, S * .9), (S * .04, S * .9)], fill=GOLD)
    d.polygon([(S * .5, S * .2), (S * .84, S * .83), (S * .16, S * .83)], fill=(20, 20, 22))
    d.rounded_rectangle((S * .46, S * .36, S * .54, S * .66), radius=12, fill=GOLD)
    d.ellipse((S * .455, S * .7, S * .545, S * .79), fill=GOLD)
    return _finish(img, sz)


# ---------------------------------------------------------------- logo & background
LOGO = None
CAR = None


def load_logo(path):
    """Feather the logo's carbon-fibre edges so it melts into the dark background."""
    im = Image.open(path).convert("RGB")
    im = im.crop((24, 0, im.width, im.height))  # drop stray gold sliver at far left
    w, h = im.size
    big = im.resize((w * 3, h * 3), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
    W2, H2 = big.size
    a = np.ones((H2, W2), np.float32)
    fx = np.minimum(np.arange(W2), np.arange(W2)[::-1]) / (W2 * 0.12)
    fy = np.minimum(np.arange(H2), np.arange(H2)[::-1]) / (H2 * 0.16)
    a *= np.clip(fx, 0, 1)[None, :] * np.clip(fy, 0, 1)[:, None]
    out = big.convert("RGBA")
    out.putalpha(Image.fromarray((a ** 1.2 * 255).astype(np.uint8)))
    return out


def make_background():
    tile = np.zeros((16, 16, 3), np.float32)
    yy, xx = np.mgrid[0:16, 0:16]
    weave = ((xx // 8 + yy // 8) % 2 == 0)
    g1 = 18 + 10 * (xx % 8) / 7.0
    g2 = 18 + 10 * (yy % 8) / 7.0
    v = np.where(weave, g1, g2)
    tile[..., 0] = v
    tile[..., 1] = v
    tile[..., 2] = v + 2
    bg = np.tile(tile, (H // 16 + 1, W // 16 + 1, 1))[:H, :W]
    # vignette
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.sqrt(((X - W / 2) / (W * 0.75)) ** 2 + ((Y - H * 0.42) / (H * 0.62)) ** 2)
    vig = np.clip(1.15 - dist * 0.9, 0.25, 1.0)
    bg = bg * vig[..., None] * 0.72 + np.array(BG, np.float32) * 0.35
    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # diagonal racing stripes (bottom-left & top-right corners)
    for i, (col, a) in enumerate(((GOLD, 110), (WHITE, 40), (GOLD, 60))):
        o = i * 46
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.polygon([(-200, H - 260 + o), (-200, H - 232 + o), (520 + o, H + 40), (480 + o, H + 40)], fill=col + (a,))
        od.polygon([(W + 200, 300 - o), (W + 200, 272 - o), (W - 560 - o, -40), (W - 520 - o, -40)], fill=col + (a,))
        img.alpha_composite(ov)
    return img.convert("RGB")


def make_speedlines():
    rnd = random.Random(7)
    layer = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(46):
        y = rnd.randint(250, H - 250)
        x = rnd.randint(0, W * 2)
        ln = rnd.randint(120, 420)
        col = GOLD if rnd.random() < 0.4 else WHITE
        d.line((x, y, x + ln, y), fill=col + (rnd.randint(10, 28),), width=rnd.choice((2, 3, 4)))
    return layer


# ---------------------------------------------------------------- captions
def caption_sprite(text, size=62, maxw=900):
    words = text.split()
    f = font("black", size)
    space = f.getlength(" ")
    lines, cur, curw = [], [], 0
    for wd in words:
        hl = wd.startswith("*") or wd.endswith("*")
        clean = wd.strip("*")
        wl = f.getlength(clean)
        if cur and curw + space + wl > maxw:
            lines.append(cur)
            cur, curw = [], 0
        cur.append((clean, hl))
        curw += (space if len(cur) > 1 else 0) + wl
    if cur:
        lines.append(cur)
    lh = int(size * 1.22)
    img = Image.new("RGBA", (maxw + 120, lh * len(lines) + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for li, line in enumerate(lines):
        lw = sum(f.getlength(w) for w, _ in line) + space * (len(line) - 1)
        x = (img.width - lw) / 2
        y = 40 + li * lh
        for w, hl in line:
            d.text((x, y), w, font=f, fill=(GOLD if hl else WHITE) + (255,), stroke_width=9,
                   stroke_fill=(0, 0, 0, 255))
            x += f.getlength(w) + space
    return img


_cap_cache = {}


def draw_captions(canvas, caps, t):
    for (a, b, text) in caps:
        if a <= t < b:
            if text not in _cap_cache:
                _cap_cache[text] = caption_sprite(text)
            sp = _cap_cache[text]
            p = (t - a) / 0.16
            s = 0.85 + 0.15 * ease_out_back(p)
            paste(canvas, sp, W / 2, 1470, scale=s, alpha=clamp(p * 2))


# ---------------------------------------------------------------- content
ITEMS = [
    dict(num="01", name="TAYAR", icon="tyre",
         pills=(("BUNGA TAYAR > 1.6 MM", GOLD), ("TEKANAN IKUT STIKER PINTU", WHITE)),
         tip="JANGAN LUPA CHECK TAYAR SPARE SEKALI",
         caps=("Satu, *tayar.*", "Bunga tayar jangan bawah *1.6mm.*", "Tekanan angin ikut stiker pintu.",
               "Jangan lupa check *tayar spare* sekali.")),
    dict(num="02", name="MINYAK HITAM", icon="oil",
         pills=(("SETIAP 5,000–10,000 KM", GOLD), ("HITAM PEKAT = TUKAR", WHITE)),
         tip="BUKA BONET, CHECK PARAS DIPSTICK",
         caps=("Dua, *minyak hitam.*", "Tukar setiap *5 hingga 10 ribu km.*", "Dah hitam pekat? Tukar.",
               "Buka bonet, check *dipstick.*")),
    dict(num="03", name="BREK", icon="brake",
         pills=(("BUNYI BERDECIT?", RED), ("PEDAL RASA DALAM?", WHITE)),
         tip="CHECK PAD BREK & MINYAK BREK",
         caps=("Tiga, *brek.*", "Bunyi *berdecit?*", "Pedal rasa dalam? Pad dah nipis tu.",
               "Check *pad* dan *minyak brek* sekali.")),
    dict(num="04", name="BATERI", icon="battery",
         pills=(("UMUR 2–3 TAHUN", GOLD), ("PAGI START LAMBAT", WHITE)),
         tip="BAWA KABEL JUMPER DALAM BOOT",
         caps=("Empat, *bateri.*", "Umur dah *2 ke 3 tahun?*", "Jangan tunggu mati tepi highway.",
               "Bawa *kabel jumper* dalam boot.")),
    dict(num="05", name="WIPER & LAMPU", icon="light",
         pills=(("MUSIM TENGKUJUH", GOLD), ("SEMUA LAMPU MENYALA?", WHITE)),
         tip="GETAH WIPER DAH KERAS? TUKAR",
         caps=("Lima, *wiper* dan *lampu.*", "Sekarang musim *tengkujuh.*", "Pastikan semua lampu menyala.",
               "Getah wiper dah keras? *Tukar.*")),
]

# on-screen text that is not part of ITEMS (override for other videos)
TEXT = dict(header="TIPS CUTI SEKOLAH", hook1="NAK BALIK", hook2="KAMPUNG?", hook_pill="CHECK 5 BENDA NI DULU",
            save_p1="NANTI TAK LUPA", save_p2="SHARE DENGAN GENG BALIK KAMPUNG", ready_title="SIAP BALIK KAMPUNG!",
            ready_pill="SELAMAT SAMPAI!", cta_pill="NAK CHECK SEBELUM BALIK?",
            cta_note="Komen kereta apa kau bawa balik kampung")
SCENE_DURS = dict(hook=3.3, save=2.5, ready=7.0, cta=7.0)
CRF = "19"  # x264 quality (higher = smaller file)
OVERLAY = None  # optional fn(canvas, t) drawn over the background, under the content

ITEM_DUR = 6.3
ITEM_TIMES = (0.0, 1.3, 2.6, 4.0)  # default (no voiceover) line starts: title, pill1, pill2, tip

# Voiceover timeline (from voiceover.py).  Set VO_DIR to a folder holding vo.wav + timeline.json.
VO_DIR = os.environ.get("VO_DIR")
VO_OFFSET = 1.85  # VO starts here (just after the logo intro)

SCENES = []  # (name, start, dur, payload, lines) ; lines = ((rel_start, rel_end, text), ...)

DEFAULT_LINES = {
    "hook": ((0.0, "Nak balik kampung cuti sekolah ni?"), (1.6, "Check *5 benda* ni dulu.")),
    "save": ((0.0, "*Save* video ni,"), (1.2, "nanti tak lupa.")),
    "ready": ((0.0, "Semua dah check?"), (1.0, "Tayar, minyak, brek, bateri, *lampu.*"),
              (4.0, "Baru balik kampung dengan *tenang.*")),
    "cta": ((0.0, "Nak check kereta sebelum balik?"), (2.6, "Singgah *Bang Taf Motorsport.*"),
            (4.3, "*Like,* komen, *follow!*")),
}


def _lines(rel, dur):
    """[(start, text)] -> ((start, end, text)) with each line held until the next one."""
    out = []
    for k, (t0, txt) in enumerate(rel):
        t1 = rel[k + 1][0] if k + 1 < len(rel) else dur
        out.append((t0, t1, txt))
    return tuple(out)


def build_timeline():
    if VO_DIR:
        import json
        with open(os.path.join(VO_DIR, "timeline.json")) as f:
            tl = json.load(f)
        order = ["hook", "save"] + [f"item{i}" for i in range(5)] + ["ready", "cta"]
        lead = 0.3
        starts = [VO_OFFSET - 0.05] + [VO_OFFSET + tl["scenes"][k][0][0] - lead for k in order[1:]]
        cta_end = VO_OFFSET + tl["speech_end"] + 1.0
        SCENES.append(("intro", 0.0, starts[0], None, ()))
        for i, key in enumerate(order):
            st = starts[i]
            en = starts[i + 1] if i + 1 < len(order) else cta_end
            rel = [(VO_OFFSET + t - st, txt) for t, txt in tl["scenes"][key]]
            name = "item" if key.startswith("item") else key
            payload = (int(key[4:]), ITEMS[int(key[4:])]) if name == "item" else None
            SCENES.append((name, st, en - st, payload, _lines(rel, en - st)))
        SCENES.append(("outro", cta_end, 2.6, None, ()))
        return cta_end + 2.6
    t = 0.0
    SCENES.append(("intro", t, 1.8, None, ()))
    t += 1.8
    for name in ("hook", "save"):
        dur = SCENE_DURS[name]
        SCENES.append((name, t, dur, None, _lines(DEFAULT_LINES[name], dur)))
        t += dur
    for i, it in enumerate(ITEMS):
        SCENES.append(("item", t, ITEM_DUR, (i, it), _lines(tuple(zip(ITEM_TIMES, it["caps"])), ITEM_DUR)))
        t += ITEM_DUR
    for name in ("ready", "cta"):
        dur = SCENE_DURS[name]
        SCENES.append((name, t, dur, None, _lines(DEFAULT_LINES[name], dur)))
        t += dur
    SCENES.append(("outro", t, 2.6, None, ()))
    return t + 2.6


TOTAL = build_timeline()


def mark(lines, k, default=0.0):
    return lines[k][0] if k < len(lines) else default


# global sprite holders (built lazily per worker)
SPR = {}


def sprites():
    if SPR:
        return SPR
    SPR["bg"] = make_background()
    SPR["speed"] = make_speedlines()
    SPR["tyre"] = icon_tyre()
    SPR["oil"] = icon_oil()
    SPR["brake"] = icon_brake()
    SPR["battery"] = icon_battery()
    SPR["light"] = icon_light()
    SPR["car_card"] = photo_card(CAR, 920)
    SPR["car_card_s"] = photo_card(CAR, 720)
    SPR["bookmark"] = icon_bookmark()
    SPR["heart"] = icon_heart()
    SPR["comment"] = icon_comment()
    SPR["plus"] = icon_plus()
    SPR["warn"] = icon_warning()
    lg = LOGO
    SPR["logo_hdr"] = lg.resize((int(lg.width * 150 / lg.height), 150), Image.LANCZOS)
    SPR["logo_mid"] = lg.resize((820, int(lg.height * 820 / lg.width)), Image.LANCZOS)
    SPR["logo_big"] = lg.resize((960, int(lg.height * 960 / lg.width)), Image.LANCZOS)
    return SPR


def draw_header(c, item_idx=None):
    s = SPR
    c.alpha_composite(s["logo_hdr"], (28, 52))
    d = ImageDraw.Draw(c)
    if item_idx is None:
        tag = text_sprite(TEXT["header"], "xboldit", 30, GOLD, shadow=False)
        c.alpha_composite(tag, (W - tag.width - 30, 112 - tag.height // 2))
    else:
        for i in range(5):
            x = W - 70 - (4 - i) * 46
            col = GOLD if i <= item_idx else (70, 70, 76)
            r = 13 if i == item_idx else 10
            d.ellipse((x - r, 112 - r, x + r, 112 + r), fill=col)
        lab = text_sprite(f"{item_idx + 1}/5", "xboldit", 28, WHITE, shadow=False)
        c.alpha_composite(lab, (W - 70 - 4 * 46 - 40 - lab.width, 112 - lab.height // 2))
    d.line((40, 232, W - 40, 232), fill=GOLD + (90,), width=3)
    d.line((40, 232, 220, 232), fill=GOLD + (255,), width=6)


def scene_intro(c, t, dur):
    s = SPR
    p = t / 0.45
    sc = 1.0 + 0.9 * (1 - ease_out_cubic(p))
    paste(c, s["logo_big"], W / 2, 800, scale=sc, alpha=clamp(p * 1.6))
    if t > 0.45:
        tag = text_sprite("PRESENTS", "xboldit", 44, GOLD, shadow=False)
        q = (t - 0.6) / 0.4
        paste(c, tag, W / 2 + (1 - ease_out_cubic(q)) * 200, 1140, alpha=clamp(q))


def fit_text(text, kind, size, color, glow=None, maxw=980):
    while size > 60 and font(kind, size).getlength(text) > maxw:
        size -= 6
    return text_sprite(text, kind, size, color, glow=glow)


def scene_hook(c, t, dur, L):
    s = SPR
    pop(c, fit_text(TEXT["hook1"], "blackit", 150, WHITE), W / 2, 380, t, 0.0)
    pop(c, fit_text(TEXT["hook2"], "blackit", 170, GOLD, glow=GOLD), W / 2, 545, t, 0.15)
    q = ease_out_cubic((t - 0.3) / 0.55)
    zoom = 1.0 + 0.04 * clamp((t - 0.85) / 2.5)
    paste(c, s["car_card"], -520 + q * (W / 2 + 520), 925, scale=zoom, alpha=clamp(q * 3))
    pop(c, pill(TEXT["hook_pill"], RED, filled=True, size=50), W / 2, 1235, t, mark(L, 1, 1.6))


def scene_save(c, t, dur, L):
    s = SPR
    pop(c, text_sprite("SAVE DULU!", "blackit", 160, GOLD, glow=GOLD), W / 2, 400, t, 0.0)
    bob = math.sin(t * 5) * 10
    pop(c, s["bookmark"], W / 2, 740 + bob, t, 0.2)
    pop(c, pill(TEXT["save_p1"], WHITE), W / 2, 1040, t, mark(L, 1, 1.0))
    pop(c, pill(TEXT["save_p2"], GOLD), W / 2, 1140, t, mark(L, 1, 1.0) + 0.5)


def scene_item(c, t, dur, L, idx, it):
    s = SPR
    title = runs(((it["num"] + " ", GOLD), (it["name"], WHITE)), "blackit", 112 if len(it["name"]) < 10 else 88)
    pop(c, title, W / 2, 330, t, 0.0, dur=0.3)
    ic = s[it["icon"]]
    p = (t - 0.15) / 0.4
    if p > 0:
        sc = ease_out_back(p)
        if it["icon"] == "tyre":
            spin = ic.rotate(-t * 140, resample=Image.BICUBIC)
            paste(c, spin, W / 2, 680, scale=sc, alpha=clamp(p * 2.5))
        else:
            bob = math.sin(t * 4) * 10
            paste(c, ic, W / 2, 680 + bob, scale=sc, alpha=clamp(p * 2.5))
    pop(c, pill(it["pills"][0][0], it["pills"][0][1]), W / 2, 960, t, mark(L, 1))
    pop(c, pill(it["pills"][1][0], it["pills"][1][1]), W / 2, 1060, t, mark(L, 2))
    tp = t - mark(L, 3)
    if tp > 0:
        panel = tip_panel(it["tip"])
        paste(c, panel, W / 2, 1230, scale=0.75 + 0.25 * ease_out_back(tp / 0.35), alpha=clamp(tp * 4))


@lru_cache(maxsize=None)
def tip_panel(text):
    pw, ph = 900, 190
    m = 30
    img = Image.new("RGBA", (pw + 2 * m, ph + 2 * m), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((m, m + 8, m + pw, m + ph + 8), radius=28, fill=(0, 0, 0, 180))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((m, m, m + pw, m + ph), radius=28, fill=(28, 26, 18, 245), outline=GOLD + (255,), width=4)
    d.rounded_rectangle((m, m, m + 26, m + ph), radius=12, fill=GOLD + (255,))
    lab = font("blackit", 34)
    d.text((m + 60, m + 26), "TIP BANG TAF", font=lab, fill=GOLD + (255,))
    # wrap tip text into max 2 lines
    for fs in (46, 40, 34):
        f = font("black", fs)
        words, lines, cur = text.split(), [], ""
        for w in words:
            nxt = (cur + " " + w).strip()
            if f.getlength(nxt) > pw - 110 and cur:
                lines.append(cur)
                cur = w
            else:
                cur = nxt
        lines.append(cur)
        if len(lines) <= 2:
            break
    y = m + 78 if len(lines) == 1 else m + 72
    for ln in lines[:2]:
        d.text((m + 60, y), ln, font=f, fill=WHITE + (255,))
        y += 54
    return img


CHECKLIST = ("TAYAR", "MINYAK HITAM", "BREK", "BATERI", "WIPER & LAMPU")


def ready_marks(L):
    """Checklist ticks spread across the 'Tayar, minyak, brek, bateri, lampu' line."""
    t0, t1 = (L[1][0], L[1][1]) if len(L) > 1 else (1.0, 3.5)
    step = min(0.5, (t1 - t0) / 5.5)
    return [t0 + i * step for i in range(len(CHECKLIST))]


@lru_cache(maxsize=None)
def check_row(text, size=46):
    f = font("xbold", size)
    img = Image.new("RGBA", (int(110 + f.getlength(text) + 10), 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((6, 9, 78, 81), fill=GREEN + (255,))
    d.line([(24, 46), (38, 60), (62, 32)], fill=WHITE + (255,), width=9, joint="curve")
    d.text((104, 45), text, font=f, fill=WHITE + (255,), anchor="lm")
    return img


def scene_ready(c, t, dur, L):
    s = SPR
    pop(c, text_sprite(TEXT["ready_title"], "blackit", 86, GOLD, glow=GOLD), W / 2, 320, t, 0.0)
    q = ease_out_cubic((t - 0.1) / 0.5)
    paste(c, s["car_card_s"], W / 2 + (1 - q) * 700, 600, alpha=clamp(q * 2))
    size = 46 if max(len(x) for x in CHECKLIST) <= 16 else 38
    x0 = (W - max(check_row(x, size).width for x in CHECKLIST)) / 2
    for i, (txt, tm) in enumerate(zip(CHECKLIST, ready_marks(L))):
        pop(c, check_row(txt, size), x0, 880 + i * 76, t, tm, anchor="l")
    pop(c, pill(TEXT["ready_pill"], GOLD, filled=True, size=52), W / 2, 1290, t, mark(L, 2, 4.0))


def cta_marks(L):
    t0 = mark(L, 2, 2.6)
    return [t0 + i * 0.3 for i in range(3)]


def scene_cta(c, t, dur, L):
    s = SPR
    pop(c, s["logo_mid"], W / 2, 520, t, 0.0, dur=0.45)
    pop(c, pill(TEXT["cta_pill"], GOLD, filled=True, size=46), W / 2, 830, t, 0.4)
    cm = cta_marks(L)
    for i, (key, lab) in enumerate((("heart", "LIKE"), ("comment", "KOMEN"), ("plus", "FOLLOW"))):
        x = W / 2 + (i - 1) * 250
        st = cm[i]
        bob = math.sin((t - st) * 6) * 6 if t > st + 0.4 else 0
        pop(c, s[key], x, 1010 + bob, t, st)
        pop(c, text_sprite(lab, "xbold", 36, WHITE, shadow=False), x, 1125, t, st + 0.1)
    pop(c, text_sprite(TEXT["cta_note"], "bold", 34, GREY, shadow=False),
        W / 2, 1215, t, cm[2] + 0.6)


def scene_outro(c, t, dur):
    s = SPR
    p = t / 0.5
    paste(c, s["logo_big"], W / 2, 860, scale=1.15 - 0.15 * ease_out_cubic(p), alpha=clamp(p * 2))
    pop(c, text_sprite("FOLLOW UNTUK TIPS LAGI", "xboldit", 46, GOLD, shadow=False), W / 2, 1180, t, 0.5)


def render_frame(fi):
    s = sprites()
    t = fi / FPS
    c = s["bg"].convert("RGBA")
    # moving speed lines
    off = int((t * 900) % W)
    c.alpha_composite(s["speed"].crop((off, 0, off + W, H)))
    if OVERLAY:
        OVERLAY(c, t)
    for name, st, dur, payload, L in SCENES:
        if st <= t < st + dur or (name == "outro" and t >= st):
            lt = t - st
            break
    if name not in ("intro", "outro"):
        draw_header(c, payload[0] if name == "item" else None)
    if name == "intro":
        scene_intro(c, lt, dur)
    elif name == "hook":
        scene_hook(c, lt, dur, L)
    elif name == "save":
        scene_save(c, lt, dur, L)
    elif name == "item":
        scene_item(c, lt, dur, L, *payload)
    elif name == "ready":
        scene_ready(c, lt, dur, L)
    elif name == "cta":
        scene_cta(c, lt, dur, L)
    elif name == "outro":
        scene_outro(c, lt, dur)
    draw_captions(c, L, lt)
    # cut flash
    if lt < 0.12 and st > 0:
        fl = Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - lt / 0.12))))
        c.alpha_composite(fl)
    if name == "intro" and lt < 0.25:
        c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - lt / 0.25)))))
    if name == "outro" and lt > dur - 0.9:
        k = clamp((lt - (dur - 0.9)) / 0.9)
        c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * k))))
    return c.convert("RGB").tobytes()


def photo_card(photo, width):
    """Car photo in a rounded card with gold border, glow and drop shadow."""
    h = int(photo.height * width / photo.width)
    ph = photo.resize((width, h), Image.LANCZOS)
    m = 50
    out = Image.new("RGBA", (width + 2 * m, h + 2 * m), (0, 0, 0, 0))
    mask = Image.new("L", (width, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width - 1, h - 1), radius=34, fill=255)
    g = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle((m - 6, m - 6, m + width + 6, m + h + 6), radius=40, fill=GOLD + (120,))
    out.alpha_composite(g.filter(ImageFilter.GaussianBlur(22)))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((m, m + 14, m + width, m + h + 14), radius=34, fill=(0, 0, 0, 190))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    out.paste(ph, (m, m), mask)
    ImageDraw.Draw(out).rounded_rectangle((m, m, m + width - 1, m + h - 1), radius=34, outline=GOLD + (255,), width=6)
    return out


def load_car(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    # crop around the car (source framing: car centred, sky above, floor below)
    box = (int(w * 0.13), int(h * 0.15), int(w * 0.91), int(h * 0.88))
    return im.crop(box)


def init_worker(logo_path, car_path):
    global LOGO, CAR
    LOGO = load_logo(logo_path)
    CAR = load_car(car_path)
    sprites()


# ---------------------------------------------------------------- audio
def env_exp(n, k):
    return np.exp(-np.arange(n) / SR * k)


def lowpass(x, a):
    y = np.empty_like(x)
    acc = 0.0
    if np.isscalar(a):
        a = np.full(len(x), a)
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def make_audio(path_music, path_sfx):
    rng = np.random.default_rng(3)
    n = int((TOTAL + 0.5) * SR)
    mix = np.zeros(n, np.float64)

    def add(sig, t, g=1.0):
        i = int(t * SR)
        if i >= n:
            return
        j = min(n, i + len(sig))
        mix[i:j] += sig[: j - i] * g

    # --- drum one-shots
    kn = int(0.4 * SR)
    tt = np.arange(kn) / SR
    kick = np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-tt * 28)) / SR) * env_exp(kn, 7)
    cn = int(0.22 * SR)
    noise = rng.standard_normal(cn)
    clap = (noise - lowpass(noise, 0.15)) * env_exp(cn, 22) * 0.55
    hn = int(0.06 * SR)
    hn_noise = rng.standard_normal(hn)
    hat = (hn_noise - lowpass(hn_noise, 0.5)) * env_exp(hn, 70) * 0.25

    bpm = 100
    beat = 60 / bpm
    m_start = SCENES[1][1]  # music starts at hook
    m_end = TOTAL - 0.4
    roots = (55.0, 43.65, 65.41, 49.0)  # A F C G
    t = m_start
    b = 0
    while t < m_end:
        bar = b // 4
        pos = b % 4
        add(kick, t, 0.9)
        if pos == 2:
            add(kick, t + beat * 0.5, 0.6)
        if pos in (1, 3):
            add(clap, t, 1.0)
        add(hat, t + beat * 0.5, 1.0)
        add(hat, t, 0.4)
        # bass: 8ths on root
        f = roots[bar % 4]
        for h8 in (0, 0.5):
            ln = int(beat * 0.45 * SR)
            ts = np.arange(ln) / SR
            saw = 2 * ((ts * f) % 1) - 1
            sig = lowpass(saw, 0.06) * env_exp(ln, 6) * 0.55 + np.sin(2 * np.pi * f * ts) * env_exp(ln, 5) * 0.5
            add(sig, t + beat * h8, 0.8)
        # pluck arp on offbeats
        chord = (f * 4, f * 4 * 1.2, f * 4 * 1.5)
        pf = chord[b % 3]
        ln = int(0.25 * SR)
        ts = np.arange(ln) / SR
        pl = (np.sin(2 * np.pi * pf * ts) + 0.3 * np.sin(4 * np.pi * pf * ts)) * env_exp(ln, 14)
        add(pl, t + beat * 0.75, 0.12)
        t += beat
        b += 1

    music = mix.copy()
    mix[:] = 0
    # fade music in/out
    fo = int(2.2 * SR)
    music[-fo:] *= np.linspace(1, 0, fo)

    # --- SFX
    def whoosh(dur=0.38):
        ln = int(dur * SR)
        x = rng.standard_normal(ln)
        a = 0.02 + 0.25 * np.sin(np.linspace(0, np.pi, ln)) ** 2
        return lowpass(x, a) * np.sin(np.linspace(0, np.pi, ln)) ** 1.5 * 0.7

    def blip(f0=700, f1=1300, dur=0.09):
        ln = int(dur * SR)
        ts = np.arange(ln) / SR
        fr = np.linspace(f0, f1, ln)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env_exp(ln, 40) * 0.4

    def ding():
        ln = int(0.5 * SR)
        ts = np.arange(ln) / SR
        return (np.sin(2 * np.pi * 1318.5 * ts) * env_exp(ln, 9) + np.sin(2 * np.pi * 1975.5 * ts)
                * env_exp(ln, 12) * 0.6) * 0.28

    def impact():
        ln = int(1.4 * SR)
        ts = np.arange(ln) / SR
        boom = np.sin(2 * np.pi * np.cumsum(35 + 70 * np.exp(-ts * 8)) / SR) * env_exp(ln, 3)
        nz = rng.standard_normal(ln)
        return boom * 1.1 + lowpass(nz, 0.08) * env_exp(ln, 6) * 0.8

    add(impact(), 0.12, 0.9)
    for name, st, dur, payload, L in SCENES[1:]:
        add(whoosh(), max(0, st - 0.12), 0.9)
        if name == "hook":
            add(whoosh(0.6), st + 0.35, 0.6)
            add(blip(500, 900), st + mark(L, 1, 1.6))
        elif name == "save":
            add(blip(), st + 0.2)
            add(blip(), st + mark(L, 1, 1.0))
            add(blip(), st + mark(L, 1, 1.0) + 0.5)
        elif name == "item":
            add(blip(600, 1100), st + 0.15)
            add(blip(), st + mark(L, 1))
            add(blip(), st + mark(L, 2))
            add(ding(), st + mark(L, 3))
        elif name == "ready":
            for i, tm in enumerate(ready_marks(L)):
                add(blip(700 + i * 120, 1300 + i * 120), st + tm)
            add(ding(), st + mark(L, 2, 4.0))
        elif name == "cta":
            add(blip(), st + 0.4)
            for i, tm in enumerate(cta_marks(L)):
                add(blip(800 + i * 200, 1500 + i * 200), st + tm)
        elif name == "outro":
            add(impact()[: int(0.9 * SR)], st, 0.5)
    sfx = mix

    peak = max(1e-6, np.max(np.abs(music * 0.42 + sfx * 0.8))) / 0.89
    for sig, path in ((music * 0.42 / peak, path_music), (sfx * 0.8 / peak, path_sfx)):
        st = np.stack([sig, sig], 1)
        data = (np.clip(st, -1, 1) * 32767).astype(np.int16)
        with wave.open(path, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(data.tobytes())


# ---------------------------------------------------------------- main
def main():
    logo_path, car_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
    tmpdir = os.path.dirname(os.path.abspath(out))
    wav_m = os.path.join(tmpdir, "_music.wav")
    wav_s = os.path.join(tmpdir, "_sfx.wav")
    silent = os.path.join(tmpdir, "_video.mp4")
    print(f"duration {TOTAL:.1f}s, frames {int(TOTAL * FPS)}", flush=True)
    make_audio(wav_m, wav_s)
    print("audio done", flush=True)
    nframes = int(TOTAL * FPS)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", CRF,
                           "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), initializer=init_worker, initargs=(logo_path, car_path)) as pool:
        for i, fr in enumerate(pool.imap(render_frame, range(nframes), chunksize=8)):
            ff.stdin.write(fr)
            if i % 150 == 0:
                print(f"frame {i}/{nframes}", flush=True)
    ff.stdin.close()
    ff.wait()
    if VO_DIR:
        ms = int(VO_OFFSET * 1000)
        fc = (f"[3:a]aresample=48000,highpass=f=80,acompressor=threshold=-22dB:ratio=3:attack=5:release=150:"
              f"makeup=2,adelay={ms},apad,pan=stereo|c0=c0|c1=c0,asplit=2[vo][sc];"
              f"[1:a]aresample=48000,volume=0.42[mu];"
              f"[mu][sc]sidechaincompress=threshold=0.02:ratio=4:attack=20:release=500[duck];"
              f"[2:a]aresample=48000,volume=0.5[fx];"
              f"[duck][fx][vo]amix=inputs=3:duration=first:normalize=0,"
              f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
        audio_args = ["-i", wav_m, "-i", wav_s, "-i", os.path.join(VO_DIR, "vo.wav"),
                      "-filter_complex", fc, "-map", "0:v", "-map", "[a]"]
    else:
        audio_args = ["-i", wav_m, "-i", wav_s, "-filter_complex", "[1:a][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
                      "-map", "0:v", "-map", "[a]"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, *audio_args, "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    os.remove(wav_m)
    os.remove(wav_s)
    os.remove(silent)
    print("done", out)


if __name__ == "__main__":
    main()
