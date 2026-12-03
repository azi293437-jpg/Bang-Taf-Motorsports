import cv2, numpy as np, json, sys
cap=cv2.VideoCapture(sys.argv[1])
REF=900
cap.set(cv2.CAP_PROP_POS_FRAMES,REF); ok,f=cap.read()
rg=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
mask=np.zeros_like(rg); mask[880:1650,250:820]=255   # car region (people overlap edges; RANSAC rejects)
sift=cv2.SIFT_create(3000)
kr,dr=sift.detectAndCompute(rg,mask)
bf=cv2.BFMatcher()
plate=np.float32([[372,1405],[635,1405],[635,1488],[372,1488]]).reshape(-1,1,2)
cap.set(cv2.CAP_PROP_POS_FRAMES,0)
out=[];i=0;prevM=np.float32([[1,0,0],[0,1,0]])
while True:
    ok,f=cap.read()
    if not ok:break
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    # search region: shifted by previous transform, generous
    t=prevM[:,2]
    m2=np.zeros_like(g); x0=int(max(0,150+t[0]));y0=int(max(0,780+t[1])); m2[y0:int(1800+t[1]),x0:int(950+t[0])]=255
    kf,df=sift.detectAndCompute(g,m2)
    M=None;inl=0
    if df is not None and len(kf)>10:
        ms=bf.knnMatch(dr,df,k=2)
        good=[a for a,b in (p for p in ms if len(p)==2) if a.distance<0.75*b.distance]
        if len(good)>=8:
            src=np.float32([kr[a.queryIdx].pt for a in good]);dst=np.float32([kf[a.trainIdx].pt for a in good])
            M,msk=cv2.estimateAffinePartial2D(src,dst,method=cv2.RANSAC,ransacReprojThreshold=4)
            inl=int(msk.sum()) if msk is not None else 0
    if M is None or inl<12: M=prevM
    else: prevM=M
    p=cv2.transform(plate,M).reshape(-1,2)
    out.append([i,*[round(float(v),1) for v in p.min(0)],*[round(float(v),1) for v in p.max(0)],inl]);i+=1
    if i%500==0:print(i,out[-1],flush=True)
json.dump(out,open(sys.argv[2],"w"))
inl=np.array([o[5] for o in out]);print("inliers min",inl.min(),"<12:",(inl<12).sum(),"<25:",(inl<25).sum())
