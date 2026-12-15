"""Cut the 4x3 sticker sheet into individual transparent PNGs.

Keeps the main figure plus its own props (speech marks, bulb, clipboard),
drops slivers of neighbouring stickers that cross the cell edge, and fills
see-through holes (e.g. the watch face) so the cut-out sits cleanly on any
background.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

src, outdir = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA")
W, H = im.size
cw, ch = W / 4, H / 3
pad = 40  # look a bit beyond the cell so props that overhang are kept
for r in range(3):
    for c in range(4):
        x0, y0 = int(c * cw), int(r * ch)
        x1, y1 = int((c + 1) * cw), int((r + 1) * ch)
        X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
        cell = np.array(im.crop((X0, Y0, X1, Y1)))
        mask = cell[:, :, 3] > 24
        lab, n = ndimage.label(mask)
        sizes = ndimage.sum(mask, lab, range(1, n + 1))
        # centre of the true cell in local coords
        cx0, cy0, cx1, cy1 = x0 - X0, y0 - Y0, x1 - X0, y1 - Y0
        keep = np.zeros_like(mask)
        main = int(np.argmax(sizes)) + 1
        for i in range(1, n + 1):
            ys, xs = np.where(lab == i)
            # centroid must lie inside this cell, and blob must be meaningful
            mx, my = xs.mean(), ys.mean()
            inside = cx0 <= mx < cx1 and cy0 <= my < cy1
            crosses = xs.min() < cx0 - 2 or xs.max() > cx1 + 2
            if i == main or (inside and not crosses and sizes[i - 1] > 150):
                keep |= lab == i
        filled = ndimage.binary_fill_holes(keep)
        holes = filled & ~keep
        out = cell.copy()
        out[~filled] = 0
        # small holes (watch faces) -> dark grey; large ones (thought bubbles) -> white
        hl, hn = ndimage.label(holes)
        for j in range(1, hn + 1):
            m = hl == j
            out[m] = [38, 40, 44, 255] if m.sum() < 2500 else [255, 255, 255, 255]
        # soften: also make semi-transparent pixels inside holes opaque
        a = out[:, :, 3]
        ys, xs = np.where(a > 24)
        out = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        Image.fromarray(out).save(f"{outdir}/sticker_{r*4+c:02d}.png")
        print(r * 4 + c, out.shape[1], out.shape[0], "components", n)
