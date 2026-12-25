import json,wave,numpy as np
SR=48000; W={}
def wav(n):
    if n not in W:
        w=wave.open(f'wav/IMG_{n}.wav'); W[n]=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return W[n]
def db(n):
    x=wav(n); r=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same'))[::480]; return 20*np.log10(r+1e-6)
D={}
def tight(n,a,b,thr=-30,mn=.18,keep=.05):
    """split [a,b] at internal pauses"""
    d=D.setdefault(n,db(n)); i,j=int(a*100),int(b*100); lo=d[i:j]<thr; out=[];s=a;k=0
    while k<len(lo):
        if lo[k]:
            e=k
            while e<len(lo) and lo[e]: e+=1
            if (e-k)/100>=mn:
                p=a+k/100+keep; q=a+e/100-keep
                if k==0: s=max(a,q)
                elif e>=len(lo): b=min(b,p)
                else: out.append((s,p)); s=q
            k=e
        else: k+=1
    out.append((s,b)); return [(round(p,3),round(q,3)) for p,q in out if q-p>.12]
V='1826'
# id,clip,in,out,framing
A=[('h1',V,17.15,18.55,'2'),('h2',V,18.62,19.15,'F'),('h3',V,41.40,42.32,'2t'),('h4',V,42.34,43.0,'F'),
('R','1822',.2,2.6,'w'),
('i1','1825',1.88,2.62,'2'),('i1','1825',3.02,6.10,'2'),('i2','1825',7.12,9.62,'2t'),
('n1',V,.02,1.93,'2'),('n2',V,2.46,4.98,'F'),('n3',V,6.25,7.02,'2'),('n4',V,7.22,7.74,'F'),
('k1',V,12.80,14.82,'2'),('k2',V,14.96,15.68,'F'),('k3',V,20.2,21.78,'2t'),('k4',V,23.15,23.82,'F'),
('p1',V,30.0,33.92,'2'),('p2',V,34.25,35.47,'F'),('p3',V,35.84,36.80,'F'),('p4',V,37.40,38.45,'F'),
('f1',V,45.3,47.90,'2'),('f2',V,48.6,50.46,'2t'),('f3',V,50.55,51.30,'F'),('f4',V,52.40,54.24,'F'),('f4',V,54.34,55.25,'F'),
('m1',V,60.65,62.95,'2'),
('B1','1830',1.2,2.2,'b'),('B2','1833',.6,1.6,'b'),('B3','1838',2.4,3.4,'b'),('B4','1839',1.2,2.4,'b'),
('t1',V,65.55,67.22,'2'),('t2',V,69.0,69.74,'2'),('t3',V,69.74,71.0,'h'),
('w1',V,72.95,77.95,'2k'),('w2',V,78.35,79.60,'F'),('w3',V,79.95,80.76,'F'),('w4',V,81.25,82.95,'F'),
('L1','1828',1.12,2.20,'s'),('L2','1828',2.72,4.02,'g'),
('C1','1828',5.94,10.14,'s'),
('E','1848',7.6,12.1,'e')]
MUTE={'R','B1','B2','B3','B4','t3','E'}
def build():
    out=[]; f=0
    DROP=None
    for id,c,a,b,fr in A:
        if id=='R': DROP=f
        if id=='B1':
            P=60/112.35*30; k=np.ceil((f-DROP)/P); add=int(round(DROP+k*P))-f; out[-1]['n']+=add; f+=add
        if id[0]=='B' and id[1:].isdigit(): b=a+2*60/112.35
        for p,q in ([(a,b)] if id in MUTE or id=='L2' else tight(c,a,b)):
            n=round((q-p)*30); out.append(dict(id=id,c=c,a=p,n=n,f0=f,fr=fr)); f+=n
    return out,f
if __name__=='__main__':
    o,f=build()
    for s in o: print(s['id'],s['c'],s['a'],round(s['n']/30,2),'@',round(s['f0']/30,2))
    print('TOTAL',f/30)
