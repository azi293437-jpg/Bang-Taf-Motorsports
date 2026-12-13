import json
sil=json.load(open('work/sil.json'))['sil']
R=[(1.55,5.45),(6.95,31.75),(33.95,52.30),(55.15,62.00),(77.38,88.85),(97.45,113.45),
   (116.50,121.95),(125.12,159.10),(161.65,188.95),(192.22,218.95),(220.60,238.45)]
segs=[]
for ri,(a,b) in enumerate(R):
    cur=a
    for s,e in sil:
        if s<=a or e>=b: continue
        d=e-s
        if d<0.34: continue
        keep=0.30 if d>0.9 else 0.22
        cut_s=s+keep*0.45; cut_e=e-keep*0.55
        segs.append({'s':round(cur,3),'e':round(cut_s,3),'range':ri,'gap_removed':0})
        segs[-1]['next_gap']=round(cut_e-cut_s,3)
        cur=cut_e
    segs.append({'s':round(cur,3),'e':b,'range':ri,'next_gap':None})
t=0
for g in segs: g['out_s']=round(t,3); t+=g['e']-g['s']; g['out_e']=round(t,3)
json.dump(segs,open('work/edl.json','w'),indent=1)
print(len(segs),'segments, final duration',round(t,2))
