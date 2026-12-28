#!/usr/bin/env python3
"""Logo Bang Taf tanpa latar: logo.py profile.png logo.png
Ambil huruf asal dari gambar profil, buang latar, tambah plat hitam dan garis emas."""
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
S = 4
im = Image.open(sys.argv[1]).convert("RGB").crop((320, 865, 900, 1180)); a = np.array(im).astype(int)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
white = (a.min(2) > 150) & (a.max(2)-a.min(2) < 50); yel = (r > 170) & (g > 130) & (b < 130) & (r-b > 90)
lab, n = nd.label(white | yel); keep = np.zeros(lab.shape, bool); ym = np.zeros(lab.shape, bool)
for i, s in enumerate(nd.find_objects(lab)):
    m = lab[s] == i+1; c = m.sum(); y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
    big = c > 10000; name = y0 >= 200 and y1 <= 262 and c > 1000; small = 262 < y0 < 270 and y1 <= 295 and c > 100
    if (big or name or small) and x1 < 540:
        keep[s] |= m
        if yel[s][m].mean() > .5: ym[s] |= m
near = nd.binary_dilation(keep, iterations=2); luma = np.where(near, np.maximum(r, g), 0).astype(np.uint8)
up = lambda z: np.array(Image.fromarray(z).resize((z.shape[1]*S, z.shape[0]*S), Image.LANCZOS)).astype(float)
P = 26*S
soft = np.pad(np.clip((nd.gaussian_filter(up(luma), 1.6)-105)/60, 0, 1), P)
isy = np.pad(up((nd.binary_dilation(ym, iterations=4)*255).astype(np.uint8)) > 127, P)
solid = soft > .5; h, w = soft.shape; yy = np.linspace(0, 1, h)[:, None, None]
fill = np.where(isy[..., None], np.array([255, 222, 40])*(1-yy)+np.array([246, 186, 8])*yy, np.array([255, 255, 255])*(1-yy)+np.array([232, 236, 242])*yy)
d = nd.distance_transform_edt(~solid)/S
plat = nd.binary_fill_holes(nd.gaussian_filter((nd.distance_transform_edt(d < 26) > 16*S).astype(float), 2*S) > .5)  # tutup celah, lembutkan tepi
d = np.where(plat, 10-nd.distance_transform_edt(plat)/S, 10+nd.distance_transform_edt(~plat)/S)
edge = lambda t: np.clip((t-d)*S+.5, 0, 1)[..., None]
gold = np.array([255, 214, 60])*(1-yy)+np.array([214, 150, 10])*yy
out = np.zeros((h, w, 3)); alpha = edge(17)
out = out*(1-edge(13.4))+gold*edge(13.4); out = out*(1-edge(10))+np.array([8, 10, 16])*edge(10)
out = out*(1-soft[..., None])+fill*soft[..., None]
res = Image.fromarray(np.dstack([out, alpha*255]).clip(0, 255).astype(np.uint8)); res = res.crop(res.getbbox())
res.resize((res.width//2, res.height//2), Image.LANCZOS).save(sys.argv[2])
