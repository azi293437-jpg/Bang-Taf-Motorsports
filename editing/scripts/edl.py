# Edit decision list. Times in seconds of source clips (30fps SDR intermediates).
CLIPS=[
 # name, vsrc, vin, dur, asrc_in (from 1297) or None, zoom(z,cx,cy)
 ('A','1303', 0.00, None, (26.10,32.12), (1.0,540,960)),
 ('B','1297', None,None,(38.20,39.72), (1.0,540,960)),
 ('C','1297', None,None,(42.90,49.00), (1.0,540,960)),
 ('D1','1297',None,None,(50.10,55.82), (1.12,600,900)),
 ('D2','1297',None,None,(56.85,59.86), (1.0,540,960)),
 ('F','1297', None,None,(66.52,68.38), (1.15,470,840)),
 ('G1','1297',None,None,(81.90,84.28), (1.0,540,960)),
 ('G2','1297',None,None,(85.00,88.20), (1.15,610,840)),
 ('H','1297', None,None,(89.66,92.20), (1.0,540,960)),
 ('I','1297', None,None,(101.78,106.18),(1.15,610,840)),
 ('J1','1297',None,None,(108.24,112.02),(1.0,540,960)),
 ('J2','1297',None,None,(112.86,113.84),(1.15,610,840)),
 ('K1','1297',None,None,(125.50,127.32),(1.0,540,960)),
 ('K2','1297',None,None,(127.76,130.58),(1.15,540,840)),
 ('X','1303', 14.75, 2.50, None, (1.0,540,960)),
 ('CTA',None, None, 6.0, None, None),
]
# Subtitle word fixes (ASR -> what was said / proper spelling)
FIX={'Mantaf':'Bang Taf','Tauf':'Taf','Kip':'KIP','bus':'booth','tiktok':'TikTok'}
def timeline():
    out=[]; t=0.0
    for name,vs,vin,dur,a,zoom in CLIPS:
        if a: 
            d=a[1]-a[0]
            if vin is None: vin=a[0]
        else: d=dur
        d=round(d*30)/30
        out.append(dict(name=name,vsrc=vs,vin=vin,dur=d,a=a,zoom=zoom,start=t))
        t+=d
    return out,t
