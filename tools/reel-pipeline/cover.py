import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import render as R
from gfx import *
from key import key
S = R.S

def person(path, s, Fx, Fy):
    src = np.asarray(Image.open(path).convert('RGB')).copy()
    src = cv2.inpaint(src, R.WM, 5, cv2.INPAINT_TELEA)
    fg, a = key(src); a = a * R.EDGE; fg = R.grade(fg)
    M = np.array([[s, 0, Fx - R.FACE[0] * s], [0, s, Fy - R.FACE[1] * s]], np.float32)
    fgo = cv2.warpAffine(fg, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    ao = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)
    return fgo.astype(np.float32), ao[..., None]

def comp(bg, fg, a):
    base = bg * (1 - a) + fg * a
    base *= R.VIG
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')

def centered(cv, im, y):
    cv.alpha_composite(im, ((W - im.width) // 2, int(y)))

# ---------- TikTok cover
fg, a = person('cand_98.0.png', 2.05, 540, 1120)
cv = comp(R.BGS['hook'] * 0.85, fg, a)
ev = S(R.txt_img('EV', anton(215), EV, 7))[0]; pt = S(R.txt_img('PETROL', anton(215), PET, 7))[0]; vs = S(R.txt_img('VS', anton(84), WHITE, 5))[0]
xe = 12; xp = W - pt.width + 12
cv.alpha_composite(ev, (xe, 250)); cv.alpha_composite(pt, (xp, 250))
gx = (xe + ev.width - 48 + xp + 48) // 2
cv.alpha_composite(vs, (gx - vs.width // 2, 250 + ev.height // 2 - vs.height // 2 + 10))
centered(cv, S(chip('MANA LEBIH BERBALOI?', mont(64, 900), INK, YELLOW, 34, 20, 18))[0], 560)
centered(cv, S(chip('Siapa patut pilih EV & siapa patut kekal petrol', mont(30, 700), WHITE, (0, 0, 0, 190), 22, 12, 12))[0], 700)
bug = S(R.BUG)[0]; cv.alpha_composite(bug, (20, 1440))
cv.convert('RGB').save(f'{R.ROOT}/out/cover_tiktok_1080x1920.jpg', quality=93)

# ---------- Facebook Reels cover (key content inside centre 4:5 area y 285-1635)
fg, a = person('cand_47.0.png', 1.7, 540, 1230)
bg = R.BGS['charge'] * 0.9
cv = comp(bg, fg, a)
d = ImageDraw.Draw(cv)
t1 = S(R.txt_img('EV ATAU PETROL?', anton(150), WHITE, 7))[0]
centered(cv, t1, 300)
c = S(chip('Jangan beli ikut trend je!', mont(52, 900), INK, YELLOW, 30, 16, 16))[0]
centered(cv, c, 500)
# side tags
tg1 = S(chip('PARKING SENDIRI = EV', mont(32, 900), INK, EV, 18, 10, 12))[0]
tg2 = S(chip('KERAP JAUH = PETROL', mont(32, 900), WHITE, PET, 18, 10, 12))[0]
cv.alpha_composite(tg1, (W // 2 - tg1.width - 4 + 24, 610)); cv.alpha_composite(tg2, (W // 2 - 24 - 4, 610))
cv.alpha_composite(bug, (20, 1500))
cv.convert('RGB').save(f'{R.ROOT}/out/cover_facebook_1080x1920.jpg', quality=93)
# 4:5 crop preview for FB feed
cv.convert('RGB').crop((0, 285, 1080, 1635)).save(f'{R.ROOT}/out/cover_facebook_feed_crop_1080x1350.jpg', quality=93)
print('ok')
