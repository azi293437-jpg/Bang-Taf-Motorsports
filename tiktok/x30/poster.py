#!/usr/bin/env python3
"""Poster cover TikTok 1080x1920: poster.py ASSETS_DIR OUT_DIR
Semua teks dan logo duduk dalam kawasan 3:4 di tengah (y 240-1680), iaitu bahagian yang nampak di grid profil."""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from scipy import ndimage as nd
A, OUT = Path(sys.argv[1]), Path(sys.argv[2])
W, H = 1080, 1920
NAVY, YEL, WHITE = (6, 20, 52), (246, 201, 45), (255, 255, 255)
F = lambda w, s: ImageFont.truetype(str(A / f"fonts/Poppins-{w}.ttf"), s)
# nama, tajuk, tag, stiker, (saat, pusat x, label ujian), bulatan lampu
P = [("EP1", ["PROTON LENJAN", "SUV BARU DIA!"], "4 UJIAN GILA", "shock", (56.3, 512, 0), None),
     ("EP2", ["KENAPA PAKAI", "BAJU BELANG?"], "BUKAN GAYA!", "think", (44.2, 440, 0), None),
     ("EP3", ["KERETA LALU", "BANJIR?"], "3 TIP PENTING", "list", (35.75, 560, 365), None),
     ("EP4", ["KORANG TAK", "PERASAN NI!"], "AKU PAUSE!", "point", (17.2, 520, 0), (268, 206, 58)),
     ("EP5", ["SIAPA BUAT", "SUV BARU NI?"], "ORANG KITA!", "fist", (21.2, 760, 0), None)]
REG = dict(think=(714, 0, 1092, 340), shock=(1098, 0, 1536, 340), point=(372, 340, 700, 664), list=(1140, 340, 1536, 664), fist=(1092, 670, 1536, 1024))
sheet = np.array(Image.open(A / "stickers.png").convert("RGBA")); lab, n = nd.label(sheet[..., 3] > 110)
boxes = nd.find_objects(lab); areas = np.bincount(lab.ravel())
def sticker(name, h):
    x0, y0, x1, y1 = REG[name]
    ids = [i+1 for i, b in enumerate(boxes) if areas[i+1] > 60 and b[1].start >= x0 and b[1].stop <= x1 and b[0].start >= y0 and b[0].stop <= y1]
    m = nd.binary_fill_holes(np.isin(lab, ids)); ys, xs = np.where(m); p = 14; s = np.s_[ys.min():ys.max()+1, xs.min():xs.max()+1]
    rgb = np.pad(sheet[s][..., :3], ((p, p), (p, p), (0, 0))); m = np.pad(m[s], p); d = nd.distance_transform_edt(~m)
    im = Image.fromarray(np.dstack([np.where(m[..., None], rgb, 255), np.clip(9-d, 0, 1)*255]).astype(np.uint8))
    return im.resize((round(im.width*h/im.height), h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 70, 2))
def shadow(fr, im, xy, blur=22, off=(0, 16), op=.6):
    s = Image.new("L", fr.size); s.paste(im.getchannel("A"), (xy[0]+off[0], xy[1]+off[1])); s = s.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v*op))
    fr.paste((0, 0, 0), (0, 0), s); fr.paste(im, xy, im)
def text(t, font, fg, bg=None, px=0, py=0, stroke=0):
    c = font.getbbox("H"); ch = c[3]-c[1]; w = round(font.getlength(t))+2*px+2*stroke; h = ch+2*py+2*stroke+round(ch*.1)
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    if bg: d.rounded_rectangle((0, 0, w-1, h-1), 24, fill=bg)
    d.text((px+stroke, (h-ch)//2-c[1]), t, font=font, fill=fg, stroke_width=stroke, stroke_fill=NAVY); return im
def fit(t, w, size, mx):
    while F(w, size).getlength(t) > mx: size -= 2
    return F(w, size)
def rot(im, a): return im.rotate(a, Image.BICUBIC, expand=True)
def poly(pts):
    m = Image.new("L", (W*2, H*2)); ImageDraw.Draw(m).polygon([(x*2, y*2) for x, y in pts], fill=255); return m.resize((W, H), Image.LANCZOS)
TOP, BOT, SL = 860, 1500, 110      # panel gambar condong
for name, title, tag, st, (t, cx, lb), ring in P:
    vf = (f"delogo=x=66:y=414:w={lb}:h=56," if lb else "")+"eq=contrast=1.1:saturation=1.25"
    raw = subprocess.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",str(A/"src.mp4"),"-frames:v","1","-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"])
    src = Image.frombytes("RGB", (1024, 576), raw).crop((0, 74, 1024, 486)); ph = BOT-TOP+SL; k = ph/src.height; w = W/k
    x0 = min(max(0, cx-w/2), 1024-w); hero = src.resize((W, ph), Image.LANCZOS, box=(x0, 0, x0+w, src.height)).filter(ImageFilter.UnsharpMask(3, 90, 2))
    # latar: gambar sama dikaburkan, dicelup biru
    bg = ImageEnhance.Brightness(src.resize((round(1024*H/412), H)).crop((round((x0+w/2)*H/412)-540, 0, round((x0+w/2)*H/412)+540, H)).filter(ImageFilter.GaussianBlur(38))).enhance(.75)
    fr = Image.blend(bg, Image.new("RGB", (W, H), NAVY), .74)
    y, x = np.mgrid[0:H, 0:W]; st_ = Image.fromarray((((x+y*.45) % 240 < 90)*16).astype(np.uint8)); fr.paste((70, 110, 200), (0, 0), st_)
    q = lambda a, b: [(0, a+SL), (W, a), (W, b), (0, b+SL)]
    fr.paste(YEL, (0, 0), poly(q(TOP-20, BOT-SL+20))); lay = Image.new("RGB", (W, H)); lay.paste(hero, (0, TOP))
    if ring:
        rx, ry, r = ring; X, Y, R = (rx-x0)*k, TOP+(ry-74)*k, r*k; o = Image.new("RGBA", (W*2, H*2)); ImageDraw.Draw(o).ellipse([v*2 for v in (X-R, Y-R, X+R, Y+R)], outline=YEL+(255,), width=24); o = o.resize((W, H), Image.LANCZOS); lay.paste(o, (0, 0), o)
    fr.paste(lay, (0, 0), poly(q(TOP, BOT-SL)))
    fade = np.zeros((H, W), np.uint8); fade[1200:] = np.clip((np.arange(1200, H)-1200)/300, 0, 1)[:, None]*150; fr.paste(NAVY, (0, 0), Image.composite(Image.fromarray(fade), Image.new("L", (W, H)), poly(q(TOP, BOT-SL))))
    logo = Image.open(A/"logo.png"); logo = logo.resize((400, round(logo.height*400/logo.width)), Image.LANCZOS); shadow(fr, logo, (54, 262))
    ep = text(name[:2]+" "+name[2], F(800, 92), NAVY, YEL, 38, 26); shadow(fr, rot(ep, 4), (W-ep.width-72, 280))
    a = rot(text(title[0], fit(title[0], 800, 150, 960), WHITE, None, 4, 14, 5), 3); shadow(fr, a, ((W-a.width)//2, 500), 14, (0, 10), .8)
    b = rot(text(title[1], fit(title[1], 800, 164, 880), NAVY, YEL, 46, 34), 3); shadow(fr, b, ((W-b.width)//2, 650), 18, (0, 14), .7)
    s = sticker(st, 490); shadow(fr, s, (W-s.width-14, 1630-s.height))
    g = rot(text(tag, fit(tag, 800, 66, 960-s.width+20), WHITE, (214, 40, 40), 30, 24), 3); shadow(fr, g, (36, 1470), 14, (0, 10), .7)
    c = text("Video: @protoncarsofficial", F(500, 26), (190, 202, 228), None, 0, 4); fr.paste(c, (48, 1641), c)
    fr.save(OUT/f"{name}_Cover.png")
