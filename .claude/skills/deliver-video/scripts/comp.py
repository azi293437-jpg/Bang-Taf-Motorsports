import cv2,numpy as np,sys,subprocess,math,functools
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'code'); from edl import build
cv2.setNumThreads(1)
W,H=1080,1920; YEL=(250,214,38); WHT=(255,255,255); RED=(235,28,36); BLU=(24,119,255); BLK=(12,12,14)
S,T=build(); 
def at(id,k=0): return [s for s in S if s['id']==id][k]['f0']
def end(id): s=[s for s in S if s['id']==id][-1]; return s['f0']+s['n']
@functools.lru_cache(None)
def font(n,sz): return ImageFont.truetype(f'fonts/{n}.ttf',sz)
# ---------- sprites (premultiplied BGRA float) ----------
def pm(im):
    a=np.asarray(im.convert('RGBA')).astype(np.float32)/255; a=a[:,:,[2,1,0,3]].copy(); a[:,:,:3]*=a[:,:,3:]; return a
@functools.lru_cache(None)
def text(s,f='anton',sz=150,col=WHT,stroke=0,sc=BLK,shadow=14,fill=True,ital=0,track=0):
    ft=font(f,sz); p=stroke+shadow*2+10
    w=int(sum(ft.getlength(c)+track for c in s)) if track else int(ft.getlength(s)); asc,desc=ft.getmetrics()
    im=Image.new('RGBA',(w+2*p,asc+desc+2*p),(0,0,0,0)); d=ImageDraw.Draw(im)
    def put(d,fillc,sw,sfc):
        if track:
            x=p
            for c in s: d.text((x,p),c,font=ft,fill=fillc,stroke_width=sw,stroke_fill=sfc); x+=ft.getlength(c)+track
        else: d.text((p,p),s,font=ft,fill=fillc,stroke_width=sw,stroke_fill=sfc)
    put(d,col+(255,) if fill else (0,0,0,0),stroke,sc+(255,))
    if ital: im=im.transform((im.width+int(im.height*ital),im.height),Image.AFFINE,(1,ital,-im.height*ital,0,1,0),Image.BICUBIC)
    if shadow:
        sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').point(lambda v:int(v*.62)).filter(ImageFilter.GaussianBlur(shadow*.7))); sh2=Image.new('RGBA',im.size,(0,0,0,0)); sh2.paste(sh,(0,shadow//3)); im=Image.alpha_composite(sh2,im)
    return pm(im)
def blend(fr,sp,cx,cy,sc=1.,rot=0.,op=1.,mask=None):
    if op<=0 or sc<=.02: return
    h,w=sp.shape[:2]
    if rot:
        c,s=math.cos(math.radians(rot))*sc,math.sin(math.radians(rot))*sc
        nw,nh=int(abs(w*c)+abs(h*s))+2,int(abs(w*s)+abs(h*c))+2
        M=np.array([[c,s,nw/2-c*w/2-s*h/2],[-s,c,nh/2+s*w/2-c*h/2]]); sp=cv2.warpAffine(sp,M,(nw,nh),flags=cv2.INTER_LINEAR)
    elif abs(sc-1)>1e-3: sp=cv2.resize(sp,(max(1,int(w*sc)),max(1,int(h*sc))),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR)
    h,w=sp.shape[:2]; x0,y0=int(round(cx-w/2)),int(round(cy-h/2)); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+h)
    if X1<=X0 or Y1<=Y0: return
    p=sp[Y0-y0:Y1-y0,X0-x0:X1-x0]*op
    if mask is not None: p=p*(1-mask[Y0:Y1,X0:X1,None])
    r=fr[Y0:Y1,X0:X1]; r[:]=r*(1-p[:,:,3:])+p[:,:,:3]*255
def pop(t,d=7):   # overshoot 0->1
    if t<0: return 0
    if t>=d: return 1.
    x=t/d; s=1.9; x-=1; return x*x*((s+1)*x+s)+1
def out(t,d=8): x=min(1,max(0,t/d)); return 1-(1-x)**3
# ---------- framing ----------
FR={'2':(1.16,.5,.555),'2t':(1.27,.5,.545),'2k':(1.10,.56,.56),'F':(1.62,.86,.52),'s':(1.10,.52,.56),'g':(1.10,.5,.60),'b':(1.08,.5,.55),'h':(1.32,.56,.52),'w':(1.0,.5,.5),'e':(1.02,.5,.6)}
OV={'k3':(1.08,.8,.55),'f1':(1.08,.75,.56),'t1':(1.10,.66,.56),'t2':(1.10,.62,.56),'w1':(1.09,.75,.56),'i1':(1.07,.9,.56),'i2':(1.10,.9,.56),'h3':(1.30,.36,.55),'f2':(1.12,.62,.56),'m1':(1.10,.62,.56),'L1':(1.12,.62,.56),'B2':(1.15,.4,.6),'B3':(1.1,.5,.62),'B4':(1.35,.6,.62),'B1':(1.15,.5,.6)}
# cutaways: (start frame, n, clip, src in, framing)
CUT=[(at('p1',1),25,'1799',.7,(1.12,.5,.45)),(at('p1',1)+25,end('p1')-at('p1',1)-25,'1805',1.2,(1.08,.5,.45)),
     (at('i2')+30,32,'1824',.1,(1.12,.35,.62)),(at('k1')+12,34,'1823',9.6,(1.55,.52,.45))]
WHIP=[at('R'),at('i1'),at('n1'),at('k1'),at('p1'),at('f1'),at('t1'),at('w1'),at('C1')]
def grab(sp,cache={}):
    pass
class Src:
    def __init__(s): s.v={}; s.p={}
    def get(s,c,k):
        if c not in s.v: s.v[c]=cv2.VideoCapture(f'sdr/{c}.mp4'); s.p[c]=-10**6
        d=k-s.p[c]
        if d==0: return s.last[c]
        if not 0<d<25: s.v[c].set(1,k); ok,f=s.v[c].read()
        else:
            for _ in range(d): ok,f=s.v[c].read()
        s.p[c]=k; s.last=getattr(s,'last',{}); 
        if ok: s.last[c]=f
        return s.last[c]
SRC=Src()
def frame_src(f):
    for a,n,c,t,fr in CUT:
        if a<=f<a+n: return c,int(round(t*30))+f-a,fr,f-a,n,'cut'
    for s in S:
        if s['f0']<=f<s['f0']+s['n']:
            return s['c'],int(round(s['a']*30))+f-s['f0'],OV.get(s['id'],FR[s['fr']]),f-s['f0'],s['n'],s['id']
def crop(img,z,cx,cy,interp=cv2.INTER_LANCZOS4):
    w,h=W/z,H/z; x=min(max(cx*W-w/2,0),W-w); y=min(max(cy*H-h/2,0),H-h)
    M=np.array([[z,0,-x*z],[0,z,-y*z]],np.float32); return cv2.warpAffine(img,M,(W,H),flags=interp,borderMode=cv2.BORDER_REPLICATE)
def carmask(img):
    s=cv2.resize(img,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); m=np.full(s.shape[:2],cv2.GC_BGD,np.uint8); m[480:765,108:432]=cv2.GC_PR_FGD; m[540:700,205:375]=cv2.GC_FGD
    m[480:560,108:160]=cv2.GC_BGD
    b=np.zeros((1,65));g=np.zeros((1,65)); cv2.setRNGSeed(1); cv2.grabCut(s,m,None,b,g,4,cv2.GC_INIT_WITH_MASK)
    k=np.isin(m,(1,3)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(k); k=(l==1+np.argmax(st[1:,4])).astype(np.float32); k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((9,9))); k=cv2.erode(k,np.ones((3,3)))
    return cv2.GaussianBlur(cv2.resize(k,(W,H)),(0,0),1.6)
# ---------- captions: (t_src, word); '|' = new page ----------
C={}
def cap(id,who,s,k=None): C[id]=(who,s)
cap('h1','B','17.2 Boleh 17.6 percaya 17.86 ke | 18.0 Abang 18.18 Taf 18.4 ni?')
cap('h2','C','18.65 Haa, 18.8 boleh.')
cap('h3','B','41.6 Bukan 41.86 scammer 42.1 eh?')
cap('h4','C','42.4 Tak.')
cap('i1','B','1.9 Assalamualaikum 2.36 guys! | 3.04 Hari 3.24 ni 3.5 bersama 3.98 dengan | 4.14 Abang 4.44 Taf | 5.0 dengan 5.24 Encik 5.54 Firdaus')
cap('i2','B','7.12 Kita 7.3 nak 7.48 deliver | 7.95 Axia, 9.0 gang!')
cap('n1','B','0 Abang 0.5 boleh 0.72 kenalkan | 1.28 diri 1.6 abang?')
cap('n2','C','2.46 Saya 2.8 nama 3.4 Firdaus | 4.2 dari 4.45 N9')
cap('n3','B','6.25 N9 6.6 di 6.75 mana?')
cap('n4','C','7.26 Bahau')
cap('k1','B','12.8 Kenal 13.64 Bang 13.98 Taf 14.26 ni | 14.34 daripada 14.64 mana?')
cap('k2','C','14.96 Daripada 15.34 TikTok')
cap('k3','B','20.2 Macam 20.5 mana 20.66 abang 20.86 nampak | 21.12 daripada 21.32 TikTok 21.54 tu?')
cap('k4','C','23.2 FYP!')
cap('p1','B','30.3 Macam 30.5 mana 30.7 abang 31.1 rasa | 31.35 proses 32.02 daripada | 32.9 A 33.3 sampai 33.62 Z?')
cap('p2','C','34.26 Memang 34.78 lancar'); cap('p3','C','35.88 Okey 36.35 semua'); cap('p4','C','37.42 Memang 37.94 baik')
cap('f1','B','45.32 Apa 45.92 perasaan | 47.0 abang 47.26 hari 47.46 ni?')
cap('f2','B','48.6 Kereta 49.18 baru 49.4 ni | 49.7 First 50.0 car, 50.2 bang 50.32 eh?')
cap('f3','C','50.58 First 50.9 car')
cap('f4','C','52.44 Happy 52.96 lah | 53.3 dapat 53.62 kereta 53.9 baru | 54.45 Kereta 54.86 first')
cap('m1','B','60.7 Merah 61.16 buat 61.3 abang | 61.5 marah 61.8 ke 61.95 apa 62.1 ni?')
cap('t1','B','65.6 Saya 66.0 ucapkan 66.4 abang | 66.6 tahniah 67.0 bang!')
cap('t2','B','69.0 Kita 69.26 salam 69.5 bang')
cap('w1','B','72.95 Kata-kata 73.7 untuk 73.94 viewer | 74.48 dekat 74.86 TikTok 75.08 sana | 75.95 yang 76.1 mungkin 76.4 nak 76.55 beli | 76.88 kereta 77.3 dengan 77.44 Abang 77.65 Taf')
cap('w2','C','78.38 Belilah 78.82 dengan | 79.04 Abang 79.28 Taf')
cap('w3','C','79.98 Baik, 80.42 okey'); cap('w4','C','81.27 Cepat | 82.14 dan 82.25 lancar')
cap('L1','B','1.16 Lulus 1.52 ke 1.74 lulus?')
cap('C1','B','5.96 Mana 6.28 nak 6.58 dapatkan | 7.1 kereta 7.62 dengan 7.74 Bang 7.96 Taf? | 8.4 Kasi 8.72 tekan 9.12 beg 9.25 biru | 9.62 kat 9.75 bawah')
def s2f(id,t):
    L=[s for s in S if s['id']==id]
    for s in L:
        if t<s['a']+s['n']/30: return s['f0']+max(0,round((t-s['a'])*30))
    return L[-1]['f0']+L[-1]['n']-3
PAGES=[]
for id,(who,s) in C.items():
    pg=[]
    for p in s.split('|'):
        k=p.split(); pg.append([(s2f(id,float(k[i])),k[i+1]) for i in range(0,len(k),2)])
    for i,p in enumerate(pg): PAGES.append((who,p,pg[i+1][0][0] if i+1<len(pg) else end(id)))
def captions(fr,f):
    for who,p,e in PAGES:
        if p[0][0]<=f<e:
            sz,col=(78,WHT) if who=='B' else (100,YEL); sp=[text(w,'pjs',sz,col,7,BLK,14) for _,w in p]; gap=sz*.25; pad=2*(7+28+10)
            ws=[a.shape[1]-pad for a in sp]; tot=sum(ws)+gap*(len(ws)-1); k=min(1,880/tot); x=W/2-20-tot*k/2
            for (t,w),a,ww in zip(p,sp,ws):
                if f>=t: blend(fr,a,x+ww*k/2,1335-(1-out(f-t,5))*-22,k*(.8+.2*pop(f-t+1,6)))
                x+=(ww+gap)*k
# ---------- doodles ----------
@functools.lru_cache(None)
def stroke(kind,col,w=16):
    im=Image.new('RGBA',(1400,700),(0,0,0,0)); 
    return im
def poly(fr,pts,p,col,w):
    n=max(2,int(len(pts)*p)); P=np.array(pts[:n],np.float32)*8
    if p<=0: return
    cv2.polylines(fr8:=np.zeros(1),[],False,0) if 0 else None
    ov=fr.clip(0,255).astype(np.uint8); cv2.polylines(ov,[P.astype(np.int32)+np.array([0,40])],False,(0,0,0),w+8,cv2.LINE_AA,3) if 0 else None
    cv2.polylines(ov,[P.astype(np.int32)],False,col[::-1],w,cv2.LINE_AA,3); fr[:]=ov
def under(x0,x1,y,amp=10):
    t=np.linspace(0,1,40); return [(x0+(x1-x0)*u,y+amp*math.sin(u*5)-14*u) for u in t]
def arrow(x0,y0,x1,y1,b=60):
    P=[]; 
    for u in np.linspace(0,1,24): P.append((x0+(x1-x0)*u+b*math.sin(math.pi*u),y0+(y1-y0)*u))
    a=math.atan2(P[-1][1]-P[-4][1],P[-1][0]-P[-4][0]); e=P[-1]
    P+= [(e[0]-46*math.cos(a-.6),e[1]-46*math.sin(a-.6)),e,(e[0]-46*math.cos(a+.6),e[1]-46*math.sin(a+.6))]; return P
rng=np.random.default_rng(7); CONF=[(rng.uniform(.1,.9),rng.uniform(-1,1),rng.uniform(.6,1.3),rng.integers(0,5),rng.uniform(0,6)) for _ in range(70)]
def confetti(fr,t,oy=520):
    if not 0<=t<55: return
    ov=fr.clip(0,255).astype(np.uint8); cols=[YEL,WHT,RED,BLU,(40,200,110)]
    for u,v,s,c,r in CONF:
        x=W*(.5+(u-.5)*out(t,14)*2.0)+v*30*math.sin(t*.15+r); y=oy-420*s*out(t,16)*(.4+.6*abs(v))+ (t**1.75)*1.1*s; a=r+t*.25*v
        dx,dy=11*s*math.cos(a),11*s*math.sin(a); ex,ey=-dy*.6*abs(math.cos(t*.2+r)),dx*.6*abs(math.cos(t*.2+r))
        cv2.fillConvexPoly(ov,np.int32([(x-dx-ex,y-dy-ey),(x+dx-ex,y+dy-ey),(x+dx+ex,y+dy+ey),(x-dx+ex,y-dy+ey)]),cols[c][::-1],cv2.LINE_AA)
    fr[:]=ov
def load(p,w): im=Image.open(p).convert('RGBA'); im=im.crop(im.getbbox()); return im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
LOGO=pm(load('logo/lucid.png',210)); BIG=pm(load('logo/lucid.png',800))
@functools.lru_cache(None)
def bag(sz=170):
    k=4; im=Image.new('RGBA',(sz*k,sz*k),(0,0,0,0)); d=ImageDraw.Draw(im); q=sz*k
    d.rounded_rectangle((0,0,q-1,q-1),q*.24,fill=BLU+(255,)); d.rounded_rectangle((q*.24,q*.38,q*.76,q*.78),q*.07,fill=(255,255,255,255)); d.arc((q*.36,q*.2,q*.64,q*.56),180,360,fill=(255,255,255,255),width=int(q*.055)); d.arc((q*.38,q*.4,q*.62,q*.62),0,180,fill=BLU+(255,),width=int(q*.05))
    return pm(im.resize((sz,sz),Image.LANCZOS))
@functools.lru_cache(None)
def pill(s,sz=58,bg=WHT,fg=BLK,icon=None):
    ft=font('pjs',sz); w=int(ft.getlength(s)); ic=int(sz*1.0) if icon else 0; k=1; P=int(sz*.55); hh=int(sz*1.75)
    im=Image.new('RGBA',(w+2*P+ic+60,hh+60),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((30,36,im.width-30,36+hh),hh*.3,fill=(0,0,0,130)); im=sh.filter(ImageFilter.GaussianBlur(10)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((30,30,im.width-30,30+hh),hh*.3,fill=bg+(255,)); y=30+hh/2
    if icon=='pin':
        x=30+P+ic*.3; r=sz*.3; d.ellipse((x-r,y-r*1.4,x+r,y+r*.6),fill=RED+(255,)); d.polygon([(x-r*.86,y+r*.1),(x+r*.86,y+r*.1),(x,y+r*1.6)],fill=RED+(255,)); d.ellipse((x-r*.4,y-r*.8,x+r*.4,y),fill=(255,255,255,255))
    if icon=='tick':
        x=30+P+ic*.3; r=sz*.42; d.ellipse((x-r,y-r,x+r,y+r),fill=(30,180,95,255)); d.line([(x-r*.45,y),(x-r*.1,y+r*.38),(x+r*.5,y-r*.35)],fill=(255,255,255,255),width=int(sz*.13),joint='curve')
    d.text((30+P+ic,y),s,font=ft,fill=fg+(255,),anchor='lm'); return pm(im)
def head(fr,f,a,b,lines,y,sz=170,cols=None,gap=None,rot=0,wig=0):
    if not a<=f<b: return
    gap=gap or sz*1.12; e=1 if b-f>4 else (b-f)/5
    for i,l in enumerate(lines):
        t=f-a-i*4
        if a==0: t+=20
        if t<0: continue
        sp=text(l,'anton',sz,(cols or [WHT]*9)[i],0,BLK,22); k=min(1,960/(sp.shape[1]-100)); r=rot+(wig*math.sin(f*1.7) if wig else 0)
        blend(fr,sp,W/2,y+i*gap,k*(.55+.45*pop(t,7))*(1+.0009*(f-a)),r,e*min(1,(t+1)/3))
def graphics(fr,f,mask):
    A=at
    # hook
    head(fr,f,0,at('h3'),['BOLEH PERCAYA','KE BANG TAF?'],330,165,[WHT,YEL])
    head(fr,f,at('h3'),at('R'),['SCAMMER?'],400,250,[WHT])
    if at('h4')<=f<at('R'):
        t=f-at('h4'); poly(fr,under(120,960,415,16),out(t,6),RED,26); blend(fr,text('TAK!','marker',150,YEL,0,BLK,18),800,585,pop(t-3,7),8)
    # reveal
    a=at('R'); b=at('i1')
    if a<=f<b:
        t=f-a; 
        sp=text('AXIA','anton',560,WHT,0,BLK,30,True,0,14)
        blend(fr,sp,W/2,830-(1-out(t,9))*-260,1.0+.0011*t,0,min(1,(t+1)/3),mask)
        blend(fr,text('PERODUA','anton',92,YEL,0,BLK,16,True,0,34),W/2+14,455,1,0,out(t-5,6))
        blend(fr,text('delivery day!','brush',170,WHT,0,BLK,18),W/2,1585,.6+.4*pop(t-12,8),-5,min(1,max(0,(t-11)/3)))
        poly(fr,under(270,830,1690),out(t-18,10),YEL,14)
    # names
    a=s2f('i1',5.0)
    if a<=f<at('i2'):
        t=f-a; blend(fr,text('Encik Firdaus','brush',130,YEL,0,BLK,18),650,395,.6+.4*pop(t,7),-4); poly(fr,arrow(700,470,850,610,50),out(t-4,8),YEL,11)
    a=s2f('n2',3.4); b=at('k1')
    if a<=f<b:
        t=f-a; blend(fr,text('FIRDAUS','anton',190,WHT,0,BLK,22),W/2,350,.55+.45*pop(t,7)); 
        t2=f-s2f('n2',4.4); 
        lab='Bahau, N9' if f>=at('n4') else 'N9'
        if t2>=0: blend(fr,pill(lab,60,WHT,BLK,'pin'),W/2,520,.6+.4*pop(min(t2,f-at('n4')) if f>=at('n4') else t2,6))
    # tiktok / fyp
    head(fr,f,s2f('k2',15.3),at('k3'),['TIKTOK'],400,230)
    a=at('k4')
    if a<=f<at('p1'):
        t=f-a
        for i,(dx,c) in enumerate(((-14,(40,220,230)),(14,(255,45,95)),(0,WHT))): blend(fr,text('#FYP','anton',330,c,0,BLK,0 if i<2 else 0),W/2+dx*(1+.5*math.sin(f*1.3)),410+dx*.3,.5+.5*pop(t,7))
    # A -> Z
    a=s2f('p1',32.9); b=at('f1')
    if a<=f<at('p2'):
        t=f-a; p=out(t-3,16); x0,x1=230,850; poly(fr,[(x0+90+(x1-x0-180)*u,400) for u in np.linspace(0,1,30)],p,YEL,14); blend(fr,text('A','anton',250,WHT,0,BLK,22),x0,400,.5+.5*pop(t,6)); blend(fr,text('Z','anton',250,WHT,0,BLK,22),x1,400,pop(t-15,6))
    if at('p2')<=f<b:
        for i,(id,l) in enumerate((('p2','Lancar'),('p3','Semua okey'),('p4','Memang baik'))):
            t=f-at(id)-6
            if t>=0: sp=pill(l,58,WHT,BLK,'tick'); blend(fr,sp,60+sp.shape[1]/2-(1-out(t,6))*300,265+i*118,1,0,min(1,(t+1)/4))
    # first car
    a=at('f3'); b=at('m1'); head(fr,f,a,b,['KERETA','PERTAMA!'],310,190,[WHT,YEL]); confetti(fr,f-a)
    # merah
    a=at('m1'); b=at('B1')
    head(fr,f,a,b,['MERAH','= MARAH?'],310,190,[RED,WHT],wig=.8)
    for id,l in (('B1','check luar'),('B2','terang satu-satu'),('B3','tengok but'),('B4','gelak dulu')):
        a=at(id)
        if a<=f<end(id): t=f-a; blend(fr,text(l,'brush',150,WHT,0,BLK,20),W/2,1380,.7+.3*pop(t+2,6),-4); poly(fr,under(320,760,1475),out(t-2,8),YEL,13)
    # tahniah
    a=s2f('t1',66.6); b=at('w1')
    if a<=f<b: t=f-a; e=min(1,(b-f)/5); blend(fr,text('Tahniah!','brush',300,YEL,0,BLK,26),W/2,420,(.5+.5*pop(t,8))*(1+.001*t),-6,e); poly(fr,under(240,840,560),out(t-6,10),WHT,14) if e==1 else None; confetti(fr,f-at('t3')+4)
    # viewer
    a=at('w3'); b=at('L1')
    for id,l,i in (('w3','BAIK.',0),('w4','CEPAT.',1),('w4b','LANCAR.',2)):
        fa=at('w3') if id=='w3' else (at('w4') if id=='w4' else s2f('w4',82.25))
        if fa<=f<b: blend(fr,text(l,'anton',165,[WHT,WHT,YEL][i],0,BLK,22),W/2,275+i*165,.5+.5*pop(f-fa,6))
    head(fr,f,at('L1'),at('L2'),['LULUS KE','LULUS?'],295,165)
    head(fr,f,at('L2')+4,at('C1'),['CONFIRM','LULUS!'],352,212,[WHT,YEL],222); confetti(fr,f-at('L2')-6 if f<at('C1') else -1,560)
    # CTA
    a=s2f('C1',8.4); b=at('E')
    if a<=f<b:
        t=f-a; head(fr,f,a,b,['TEKAN','BEG BIRU'],285,148,[WHT,YEL]); blend(fr,bag(180),200,1520,pop(t-6,7)*(1+.05*math.sin(t*.45)),-6); y=8*math.sin(t*.45); poly(fr,arrow(380,1470+y,250,1690+y,70),out(t-9,8),RED,17)
    # end
    a=at('E')
    if f>=a:
        t=f-a; d=51
        if t>=d-3:
            k=min(1,(t-d+4)/4); g=np.linspace(0,1,H)[:,None,None]; dk=.50+.30*np.exp(-((g-.33)/.22)**2); fr*=1-(dk*k)
            u=t-d; blend(fr,BIG,W/2,560,(1.5-.5*out(u+2,6))*(1+.0008*max(0,u)),0,min(1,max(0,(u+3)/3)))
            if u>=8: blend(fr,text('Nak kereta baru?','pjs',78,WHT,0,BLK,14),W/2,935,.8+.2*pop(u-8,6),0,min(1,(u-7)/4))
            if u>=16: 
                blend(fr,bag(150),245,1120,pop(u-16,7)*(1+.04*math.sin(u*.4))); blend(fr,text('TEKAN BEG BIRU','anton',122,YEL,0,BLK,18),640,1120,min(1,.72)*1.18*(.7+.3*pop(u-16,7)),0,1)
        else: blend(fr,text('Selamat memandu,','brush',130,WHT,0,BLK,18),W/2,330,.7+.3*pop(t,7),-4); blend(fr,text('Encik Firdaus!','brush',150,YEL,0,BLK,18),W/2,470,.7+.3*pop(t-5,7) if t>=5 else 0,-4)
    if not(at('R')<=f<at('i1')) and f<at('E'): blend(fr,LOGO,940,150,.95)
VIG=None
def base(f):
    c,k,(z,cx,cy),t,n,id=frame_src(f); img=SRC.get(c,k); mask=None
    p=t/max(1,n); zz=z*(1+.045*p); 
    if id not in('R','E'): zz*=1+.05*(1-out(t,6))
    if id=='R': zz=1.0+.10*p; cy=.62; mask=crop(carmask(img),zz,.5,cy,cv2.INTER_LINEAR)
    o=crop(img,zz,cx,cy)
    if z>1.4: b=cv2.GaussianBlur(o,(0,0),1.6); o=cv2.addWeighted(o,1.45,b,-.45,0)
    if c in('1799','1805'):      # privacy: blur customer paperwork
        q=cv2.resize(cv2.GaussianBlur(cv2.resize(o,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),4),(W,H)); m2=np.zeros((H,W),np.float32); cv2.fillPoly(m2,[np.int32([(0,1210),(250,1395),(700,1410),(700,H),(0,H)] if c=='1799' else [(0,1400),(W,1400),(W,H),(0,H)])],1); m2=cv2.GaussianBlur(m2,(0,0),14)[...,None]; o=(o*(1-m2)+q*m2).astype(np.uint8)
    # whip
    for w in WHIP:
        d=f-w
        if -4<=d<5:
            m=abs(d+.5)/5; L=int(260*(1-m)**1.3)|1
            if L>5: sh=int((1 if d<0 else -1)*-240*(1-m)**2); o=np.roll(o,sh,1); s=cv2.resize(o,(W//2,H//2)); kx=max(3,L//2|1); s=cv2.blur(s,(kx,1)); s=cv2.blur(s,(kx,1)); o=cv2.resize(s,(W,H)); mask=None if mask is None else mask
    o=o.astype(np.float32)
    for id2 in ('B1','B2','B3','B4','L2','E','R'):
        d=f-at(id2)
        if 0<=d<5: o+= (255-o)*(.75 if id2 in('R','L2','B1') else .45)*(1-d/5)**1.5
    d=f-at('E')-51
    if 0<=d<5: o+=(255-o)*.7*(1-d/5)
    return o,mask
def render(f):
    o,m=base(f)
    g=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; o*=1-.38*np.clip((.36-g)/.36,0,1)**.9*(0 if at('R')<=f<at('i1') else 1)
    graphics(o,f,m)
    if f<at('E') : captions(o,f)
    return o.clip(0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[int(x) for x in sys.argv[3:]]; T=[cv2.resize(render(f),(405,720),interpolation=cv2.INTER_AREA) for f in L]
        for t,f in zip(T,L): cv2.putText(t,f'{f}',(4,714),0,.6,(0,255,255),2)
        while len(T)%5: T.append(T[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(T[i:i+5]) for i in range(0,len(T),5)]),[1,88])
    else:
        a,b,o=int(sys.argv[2]),min(T,int(sys.argv[3])),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 14 -threads 1 -bf 0 -g 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {o}'.split(),stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(render(f).tobytes())
        p.stdin.close(); p.wait()
