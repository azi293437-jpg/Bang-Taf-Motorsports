import numpy as np, onnxruntime as ort, sys, time
from PIL import Image
import os; P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
C={
 'hero':(0,40,582,1254),
 'exp_neutral':(563,490,661,640),'exp_smile':(677,490,778,640),'exp_talk':(793,490,893,640),
 'exp_think':(907,490,1008,640),'exp_surprised':(1023,490,1123,640),'exp_serious':(1139,490,1238,640),
 'pose_thumbs':(574,714,708,884),'pose_point':(713,714,828,884),'pose_open':(814,714,968,884),
 'pose_cross':(970,714,1090,884),'pose_present':(1078,714,1238,884),
 'body_front':(484,142,577,410),'body_45l':(592,142,667,410),'body_left':(684,142,745,410),'body_right':(1064,142,1139,410),'body_45r':(1142,142,1219,410),'body_back':(858,142,947,410),
 'body_full':(1130,960,1231,1221),
 'face_big':(564,1002,711,1213),
}
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.enable_cpu_mem_arena=False
up=ort.InferenceSession('/root/models/esrgan.onnx',so)
mat=ort.InferenceSession('/root/.u2net/BiRefNet-general-epoch_244.onnx',so)
def upscale(img):
    a=np.asarray(img).astype(np.float32)/255.
    H,W,_=a.shape; T=64; O=8; S=T-2*O
    pad=np.pad(a,((O,O+T),(O,O+T),(0,0)),mode='reflect')
    out=np.zeros((H*4,W*4,3),np.float32)
    for y in range(0,H,S):
        for x in range(0,W,S):
            t=pad[y:y+T,x:x+T].transpose(2,0,1)[None]
            r=up.run(None,{'input.1':t})[0][0].transpose(1,2,0)
            r=r[O*4:(O+S)*4,O*4:(O+S)*4]
            h=min(S,H-y); w=min(S,W-x)
            out[y*4:(y+h)*4,x*4:(x+w)*4]=r[:h*4,:w*4]
    return Image.fromarray((np.clip(out,0,1)*255+.5).astype(np.uint8))
def matte(img):
    W,H=img.size
    a=np.asarray(img.resize((1024,1024),Image.BICUBIC)).astype(np.float32)/255.
    a=(a-[0.485,0.456,0.406])/[0.229,0.224,0.225]
    m=mat.run(None,{'input_image':a.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]
    m=1/(1+np.exp(-m))
    return Image.fromarray((m*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
def largest_cc(mask):
    # keep largest connected component (4-neigh) on downsampled binary via flood fill using numpy labels (simple BFS)
    b=(np.asarray(mask)>128)
    h,w=b.shape; lab=np.zeros((h,w),np.int32); cur=0; sizes={}
    from collections import deque
    for y in range(0,h,4):
        for x in range(0,w,4):
            if b[y,x] and not lab[y,x]:
                cur+=1; q=deque([(y,x)]); lab[y,x]=cur; n=0
                while q:
                    cy,cx=q.popleft(); n+=1
                    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                        ny,nx=cy+dy,cx+dx
                        if 0<=ny<h and 0<=nx<w and b[ny,nx] and not lab[ny,nx]:
                            lab[ny,nx]=cur; q.append((ny,nx))
                sizes[cur]=n
    if not sizes: return mask
    k=max(sizes,key=sizes.get)
    keep=(lab==k)
    m=np.asarray(mask).copy(); m[~keep & (lab>0)]=0
    # also zero weak-alpha pixels not connected? leave
    return Image.fromarray(m)
src=Image.open(P+'assets/charsheet.png').convert('RGB')
names=sys.argv[1:] or list(C)
for k in names:
    t=time.time(); b=C[k]; c=src.crop(b)
    big = upscale(c) if k!='hero' else c.resize((c.width*2,c.height*2),Image.LANCZOS)
    m=matte(big); m=largest_cc(m)
    from PIL import ImageFilter
    m=m.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    # despill: pull bluish edge pixels toward darker neutral
    a=np.asarray(big).astype(np.float32); al=np.asarray(m).astype(np.float32)/255.
    edge=((al>0.02)&(al<0.9))[...,None]
    lum=a.mean(2,keepdims=True)
    a=np.where(edge, np.minimum(a, lum*0.85+a*0.15), a)
    big=Image.fromarray(a.clip(0,255).astype(np.uint8))
    rgba=big.convert('RGBA'); rgba.putalpha(m)
    bb=m.point(lambda v:255 if v>20 else 0).getbbox(); rgba=rgba.crop(bb)
    rgba.save(P+f'cut/{k}.png'); print(k,rgba.size,round(time.time()-t,1),flush=True)
