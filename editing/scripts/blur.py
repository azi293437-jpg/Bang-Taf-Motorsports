import json, cv2, numpy as np, glob
class Plates:
    def __init__(self, files):
        self.tr=[]
        for f in files:
            d=json.load(open(f)); bx=d['boxes']
            # smooth coords over +-3 frames for stability
            arr=np.array([b[1:5] for b in bx],float); ok=np.array([b[0]!='none' for b in bx])
            sm=arr.copy()
            for i in range(len(arr)):
                lo,hi=max(0,i-3),min(len(arr),i+4); m=ok[lo:hi]
                if ok[i] and m.sum(): sm[i]=arr[lo:hi][m].mean(0)
            self.tr.append((d['src'].split('/')[-1].split('.')[0],d['t0'],d['t1'],bx,sm,ok))
    def boxes(self, src, t):
        out=[]
        for s,t0,t1,bx,sm,ok in self.tr:
            if s!=src or not(t0-1e-6<=t<t1): continue
            i=int(round((t-t0)*30))
            for j in (i-1,i,i+1):   # union with neighbours for safety
                if 0<=j<len(bx) and ok[j]:
                    out.append(list(bx[j][1:5])); out.append(list(sm[j]))
                    out+= [list(e) for e in bx[j][5]]
        return out
def apply(frame, boxes):
    H,W=frame.shape[:2]
    for x,y,w,h in boxes:
        if w<=0: continue
        px,py=w*0.22+10,h*0.55+10
        x0,y0,x1,y1=int(max(0,x-px)),int(max(0,y-py)),int(min(W,x+w+px)),int(min(H,y+h+py))
        if x1-x0<4 or y1-y0<4: continue
        roi=frame[y0:y1,x0:x1]
        sm=cv2.resize(roi,(max(1,(x1-x0)//14),max(1,(y1-y0)//14)),interpolation=cv2.INTER_AREA)
        bl=cv2.resize(sm,(x1-x0,y1-y0),interpolation=cv2.INTER_LINEAR)
        k=int(max(9,(y1-y0)//3))|1; bl=cv2.GaussianBlur(bl,(k,k),0)
        m=np.zeros((y1-y0,x1-x0),np.float32)
        r=int(min(x1-x0,y1-y0)*0.25)
        cv2.rectangle(m,(r//2,r//2),(x1-x0-1-r//2,y1-y0-1-r//2),1,-1); m=cv2.GaussianBlur(m,(0,0),max(1,r/3))
        # keep core fully opaque
        m=np.clip(m*1.6,0,1)[...,None]
        frame[y0:y1,x0:x1]=(bl*m+roi*(1-m)).astype(np.uint8)
    return frame
