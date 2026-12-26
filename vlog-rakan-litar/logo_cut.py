"""Potong lockup BT dari gambar profile (1254px) -> PNG telus. Guna: python3 logo_cut.py profile.png logo/bt.png"""
import cv2, numpy as np, sys
im = cv2.imread(sys.argv[1], cv2.IMREAD_COLOR)[850:1190, 320:920]; K = 4
im = cv2.resize(im, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4); h, w = im.shape[:2]
sh = np.array([(303,53),(695,51),(724,60),(744,80),(757,108),(764,140),(1115,140),(1020,296),(900,296),(822,419),(600,419),(545,412),(86,414),(240,180),(208,178),(262,122)], np.float32)*K/2
S = np.zeros((h, w), np.uint8); cv2.fillPoly(S, [np.int32(sh)], 255, cv2.LINE_AA)
B, G, R = [c.astype(int) for c in cv2.split(im)]
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); L = ((R > 120) & (G > 95)).astype(np.uint8)
reg = np.zeros((h, w), np.uint8)
cv2.fillPoly(reg, [np.int32(np.array([(118,434),(1075,434),(1000,556),(935,556),(905,618),(145,618),(172,556),(50,556)], np.float32)*K/2)], 1)
L &= reg
P = np.zeros((h, w), np.uint8); cv2.fillPoly(P, [np.int32(np.array([(104,424),(1112,424),(1020,562),(950,562),(914,628),(126,628),(160,562),(28,562)], np.float32)*K/2)], 255, cv2.LINE_AA)   # plat hitam macam asal
l = cv2.GaussianBlur(cv2.dilate(L, np.ones((5, 5), np.uint8))*255, (0, 0), 1.5)[:, :, None]/255
pl = im*l                                    # huruf atas plat hitam
s = cv2.GaussianBlur(S, (0, 0), 1.5)[:, :, None]/255.; p = cv2.GaussianBlur(P, (0, 0), 1.5)[:, :, None]/255.
a = np.maximum(s, p); rgb = im*s+pl*(1-s)
o = np.dstack([np.clip(rgb, 0, 255), a*255]).astype(np.uint8); o = cv2.resize(o, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
ys, xs = np.nonzero(o[:, :, 3] > 8); o = o[ys.min():ys.max()+1, xs.min():xs.max()+1]; cv2.imwrite(sys.argv[2], o); print(o.shape)
