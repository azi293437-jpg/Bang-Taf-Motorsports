# Pre-render B-roll cutaways: crop/scale, light grade, detect + track + blur licence plates.
import sys, os, json, subprocess, numpy as np, cv2
S = os.path.dirname(os.path.abspath(__file__))
from open_image_models import LicensePlateDetector
CUTS = {
 'deal':  ('b3', 0.00, 2.6, (146, 0, 788, 1400), (1080, 1920)),
 'sale':  ('b3', 2.95, 2.9, (146, 0, 788, 1400), (1080, 1920)),
 'cust1': ('b1', 6.20, 2.6, (162, 590, 576, 576), (500, 500)),
 'cust2': ('b1', 12.05, 2.6, (202, 590, 576, 576), (500, 500)),
 'cust3': ('b1', 17.30, 2.6, (162, 590, 576, 576), (500, 500)),
 'cust4': ('b1', 21.35, 2.4, (412, 590, 576, 576), (500, 500)),
 's70':   ('b4', 0.00, 5.4, (0, 0, 1080, 1920), (1080, 1920)),
 'x50':   ('b5', 0.30, 5.0, (0, 0, 1080, 1920), (1080, 1920)),
 'drive': ('b4', 12.8, 5.6, (0, 0, 1080, 1920), (1080, 1920)),
 # v3: car-only footage (no customer faces)
 'n4':  ('n4', 0.00, 1.45, (0, 0, 1080, 1920), (1080, 1920)),
 'n3a': ('n3', 1.90, 3.20, (0, 0, 1080, 1920), (1080, 1920)),
 'n6f': ('n6', 0.00, 5.20, (0, 0, 1080, 1920), (1080, 1920)),
 'n7':  ('n7', 0.00, 1.13, (0, 0, 1080, 1920), (1080, 1920)),
 'n2':  ('n2', 0.00, 3.80, (0, 0, 1080, 1920), (1080, 1920)),
 'n6r': ('n6', 18.0, 5.00, (0, 0, 1080, 1920), (1080, 1920)),
 'n8':  ('n8', 1.50, 5.00, (0, 0, 1080, 1920), (1080, 1920)),
 'n6s': ('n6', 6.00, 4.80, (0, 0, 1080, 1920), (1080, 1920)),   # headlight / side / door: no plate in frame
 'n6t': ('n6', 13.0, 4.40, (0, 0, 1080, 1920), (1080, 1920)),   # tail-light close-ups: no plate in frame
}
NODET = {'sale', 'cust1', 'cust2', 'cust3', 'cust4', 'n2', 'n6s', 'n6t'}   # verified: no plates in frame
MANUAL = json.load(open(S + '/work/br/manual.json')) if os.path.exists(S + '/work/br/manual.json') else {}
det = LicensePlateDetector(detection_model='yolo-v9-t-640-license-plate-end2end', conf_thresh=0.12)
# extra models for big close-up plates (the 640-tiny model misses them)
DETS2 = [LicensePlateDetector(detection_model=m, conf_thresh=0.15) for m in ('yolo-v9-s-608-license-plate-end2end', 'yolo-v9-t-512-license-plate-end2end')]

def frames(name):
    c, st, du, (x, y, w, h), (ow, oh) = CUTS[name]
    vf = f'fps=30,crop={w}:{h}:{x}:{y},scale={ow}:{oh}:flags=lanczos,eq=contrast=1.04:saturation=1.08'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(st), '-i', f'{S}/' + ('broll2' if c.startswith('n') else 'broll') + f'/{c}.mov', '-t', str(du), '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = ow * oh * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(oh, ow, 3)
    p.wait()

def detect(fr):
    H, W = fr.shape[:2]; bgr = cv2.cvtColor(fr, cv2.COLOR_RGB2BGR); out = []
    tiles = [(0, 0, W, H)]
    if H > 1000:
        tiles += [(0, y0, W, min(H, y0 + W)) for y0 in range(0, H - W + 1, (H - W) // 2 or 1)]
    # big-plate passes: full frame and frame padded 2x (plate appears smaller), with the extra models
    pad = np.full((H * 2, W * 2, 3), 114, np.uint8); pad[:H, :W] = bgr
    for dd in DETS2:
        for inp in (bgr, pad):
            for o in dd.predict(inp):
                b = o.bounding_box; x1, y1, x2, y2 = max(0, b.x1), max(0, b.y1), min(W, b.x2), min(H, b.y2)
                bw, bh = x2 - x1, y2 - y1
                if bw <= 0 or bh <= 0 or bw / bh < 1.2 or bw / bh > 7: continue
                out.append([x1, y1, x2, y2, float(o.confidence)])
    for (x0, y0, x1, y1) in tiles:
        for o in det.predict(bgr[y0:y1, x0:x1]):
            b = o.bounding_box; bw, bh = b.x2 - b.x1, b.y2 - b.y1
            if bw <= 0 or bh <= 0 or bw > 0.98 * W or bw / bh < 1.2 or bw / bh > 7: continue
            out.append([b.x1 + x0, b.y1 + y0, b.x2 + x0, b.y2 + y0, float(o.confidence)])
    # nms
    out.sort(key=lambda r: -r[4]); keep = []
    for r in out:
        if all(iou(r, k) < 0.3 for k in keep): keep.append(r)
    return keep

def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy; u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u else 0

def track(D, n):
    """D: list per frame of boxes. Link into tracks, interpolate gaps <=15 frames, hold 5 frames at ends."""
    tracks = []
    for f, bs in enumerate(D):
        for b in bs:
            best = None
            for t in tracks:
                lf, lb = t[-1]
                if f - lf <= 15 and lf < f:
                    cx = (b[0] + b[2]) / 2 - (lb[0] + lb[2]) / 2; cy = (b[1] + b[3]) / 2 - (lb[1] + lb[3]) / 2
                    if abs(cx) < 2 * (lb[2] - lb[0]) + 40 and abs(cy) < 3 * (lb[3] - lb[1]) + 40: best = t; break
            if best: best.append((f, b))
            else: tracks.append([(f, b)])
    boxes = [[] for _ in range(n)]
    for t in tracks:
        if len(t) == 1 and t[0][1][4] < 0.35: continue   # lone weak detection -> ignore
        for (f0, a), (f1, b) in zip(t, t[1:] + [t[-1]]):
            for f in range(f0, f1 + 1 if f1 > f0 else f0 + 1):
                k = (f - f0) / (f1 - f0) if f1 > f0 else 0
                boxes[f].append([a[i] + (b[i] - a[i]) * k for i in range(4)])
        for f in range(max(0, t[0][0] - 5), t[0][0]): boxes[f].append(t[0][1][:4])
        for f in range(t[-1][0] + 1, min(n, t[-1][0] + 6)): boxes[f].append(t[-1][1][:4])
    return boxes

def blur(fr, boxes):
    im = fr.copy(); H, W = im.shape[:2]
    for x1, y1, x2, y2 in boxes:
        w, h = x2 - x1, y2 - y1; px, py = 0.35 * w + 12, 0.55 * h + 12
        a, b, c, d = int(max(0, x1 - px)), int(max(0, y1 - py)), int(min(W, x2 + px)), int(min(H, y2 + py))
        if c - a < 4 or d - b < 4: continue
        roi = im[b:d, a:c]
        k = max(15, int(max(c - a, d - b) * 0.45) | 1)
        bl = cv2.GaussianBlur(cv2.resize(roi, (max(2, (c - a) // 6), max(2, (d - b) // 6)), interpolation=cv2.INTER_AREA), (0, 0), 1.5)
        bl = cv2.GaussianBlur(cv2.resize(bl, (c - a, d - b), interpolation=cv2.INTER_LINEAR), (k, k), 0)
        m = np.zeros((d - b, c - a), np.float32)
        cv2.rectangle(m, (int(px * 0.5), int(py * 0.5)), (c - a - int(px * 0.5), d - b - int(py * 0.5)), 1, -1)
        m = cv2.GaussianBlur(m, (0, 0), max(2, min(px, py) * 0.4))[..., None]
        im[b:d, a:c] = (bl * m + roi * (1 - m)).astype(np.uint8)
    return im

def run(name):
    fs = list(frames(name)) if CUTS[name][4][0] < 1080 else None
    D = []
    src = fs if fs is not None else frames(name)
    if os.environ.get('REUSE') and os.path.exists(f'{S}/work/br/{name}.raw.json'):
        boxes = json.load(open(f'{S}/work/br/{name}.raw.json')); n = len(boxes)
    else:
        for fr in src: D.append([] if name in NODET else detect(fr))
        n = len(D); boxes = track(D, n)
        json.dump(boxes, open(f'{S}/work/br/{name}.raw.json', 'w'))
    for m in MANUAL.get(name, []):   # [f0, f1, x1, y1, x2, y2, (x1b,y1b,x2b,y2b)]  linear between first and second box
        f0, f1 = m[0], m[1]; a = m[2:6]; b = m[6:10] if len(m) >= 10 else a
        for f in range(f0, min(n, f1 + 1)):
            k = (f - f0) / max(1, f1 - f0); boxes[f].append([a[i] + (b[i] - a[i]) * k for i in range(4)])
    json.dump(boxes, open(f'{S}/work/br/{name}.json', 'w'))
    ow, oh = CUTS[name][4]
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ow}x{oh}', '-r', '30', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', f'{S}/work/br/{name}.mp4'], stdin=subprocess.PIPE)
    for f, fr in enumerate(fs if fs is not None else frames(name)):
        if f >= n: break
        enc.stdin.write(blur(fr, boxes[f]).tobytes())
    enc.stdin.close(); enc.wait()
    print(name, n, 'frames, frames with plate boxes:', sum(1 for b in boxes if b), 'raw dets:', sum(1 for d in D if d), flush=True)

if __name__ == '__main__':
    for nm in (sys.argv[1:] or CUTS): run(nm)
