"""Matte orang (u2net human seg) untuk efek teks-di-belakang & sticker freeze-frame."""
import cv2, numpy as np, onnxruntime as ort, os
from edl import *
from extract import path
OUT = f'{WORK}/work/matte'; os.makedirs(OUT, exist_ok=True)
JOBS = {'show': 60, 'rev': 60, 'cta': 60, 'freeze': 1}
if __name__ == '__main__':
    so = ort.SessionOptions(); so.intra_op_num_threads = 4
    S = ort.InferenceSession(f'{WORK}/work/u2net_human.onnx', so); nm = S.get_inputs()[0].name
    for j, n in JOBS.items():
        cap = cv2.VideoCapture(path(V[NAME[j]])); ms = []
        for i in range(n):
            ok, im = cap.read()
            if not ok: break
            if i % 2 and n > 1: ms.append(None); continue
            x = cv2.resize(im, (320, 320), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)
            x = (x/x.max()-[.485, .456, .406])/[.229, .224, .225]
            y = S.run(None, {nm: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
            y = (y-y.min())/(y.max()-y.min()+1e-6); ms.append(np.clip((y-.25)/.5, 0, 1))
        for i in range(1, len(ms)):
            if ms[i] is None: ms[i] = (ms[i-1]+ms[i+1])/2 if i+1 < len(ms) else ms[i-1]
        np.save(f'{OUT}/{j}.npy', (np.stack(ms)*255).astype(np.uint8)); print(j, len(ms))
