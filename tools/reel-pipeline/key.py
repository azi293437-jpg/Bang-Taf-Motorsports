import numpy as np, cv2
H,W=960,540
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# soft garbage matte: big ellipse around head/torso + everything low in frame, minus right-edge ring strip
ell=((xx-262)/285)**2+((yy-470)/440)**2
gm=np.clip((1.0-ell)*8,0,1)
gm=np.maximum(gm,(yy>600).astype(np.float32))
GM=cv2.GaussianBlur(gm,(31,31),0)
def key(rgb):
    f=rgb.astype(np.float32)
    r,g,b=f[...,0],f[...,1],f[...,2]
    m=np.maximum(r,b)
    gd=g-m
    a=1.0-np.clip((gd-12)/(38-12),0,1)
    a=a*GM
    # remove islands not connected to the body
    bw=(a>0.5).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(bw,8)
    if n>1:
        keep=np.zeros(n,bool)
        areas=st[1:,cv2.CC_STAT_AREA]
        big=1+np.argmax(areas); keep[big]=True
        for i in range(1,n):
            if st[i,cv2.CC_STAT_AREA]>4000: keep[i]=True
        k=keep[lab].astype(np.uint8)
        k=cv2.dilate(k,np.ones((5,5),np.uint8))
        a=a*k
    a=cv2.erode(a,np.ones((3,3),np.uint8))
    a=cv2.GaussianBlur(a,(3,3),0)
    g2=np.minimum(g,m+4)
    out=np.stack([r,g2,b],-1)
    return np.clip(out,0,255).astype(np.uint8),a
