import cv2, numpy as np
def detect(rgb, minh=8, maxh=120):
    """Find black plates with white characters. Returns list of (x,y,w,h,score)."""
    g=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
    out=[]
    for thr in (150,185):
        _,bw=cv2.threshold(g,thr,255,cv2.THRESH_BINARY)
        n,lab,st,cen=cv2.connectedComponentsWithStats(bw,8)
        chars=[]
        for i in range(1,n):
            x,y,w,h,a=st[i]
            if not(minh<=h<=maxh): continue
            if not(0.12<=w/h<=1.0): continue
            if a<0.15*w*h: continue
            # surrounding must be dark
            pad=max(2,h//4)
            x0,y0,x1,y1=max(0,x-pad),max(0,y-pad),min(g.shape[1],x+w+pad),min(g.shape[0],y+h+pad)
            reg=g[y0:y1,x0:x1]; m=lab[y0:y1,x0:x1]!=i
            bg=reg[m]
            if bg.size==0 or np.median(bg)>90: continue
            chars.append((x,y,w,h))
        chars.sort()
        used=set()
        for i,c in enumerate(chars):
            if i in used: continue
            grp=[c]; last=c
            for j in range(i+1,len(chars)):
                d=chars[j]
                if j in used: continue
                if abs(d[3]-c[3])>0.3*c[3]: continue
                if abs((d[1]+d[3]/2)-(c[1]+c[3]/2))>0.35*c[3]: continue
                gap=d[0]-(last[0]+last[2])
                if -2<=gap<=1.6*c[3]:
                    grp.append(d); last=d; used.add(j)
            if len(grp)>=4:
                xs=[a[0] for a in grp]; ys=[a[1] for a in grp]
                x0=min(xs); y0=min(ys); x1=max(a[0]+a[2] for a in grp); y1=max(a[1]+a[3] for a in grp)
                hh=y1-y0
                if (x1-x0)/hh<1.5 or (x1-x0)/hh>8: continue
                out.append((x0,y0,x1-x0,hh,len(grp)))
    # dedupe
    res=[]
    for b in sorted(out,key=lambda b:-b[4]):
        if all(abs(b[0]-r[0])>r[2]*0.5 or abs(b[1]-r[1])>r[3] for r in res): res.append(b)
    return res
