import sys, json, glob, subprocess, math, cv2, numpy as np
sys.path.insert(0,sys.path[0])
from frames import read_frames
from blur import Plates, apply as blur_apply
from edl import timeline, FIX
from gfx import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS=30; W,H=1080,1920
OUT=sys.argv[1]; PREVIEW=len(sys.argv)>2   # preview: only sampled frames
tl,TOTAL=timeline(); NF=int(round(TOTAL*FPS))
P=Plates(glob.glob('trk/*.json'))
C={c['name']:c for c in tl}
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def back(x):
    x=min(1,max(0,x)); c1=1.70158; c3=c1+1; return 1+c3*(x-1)**3+c1*(x-1)**2

# ---------- subtitles ----------
words=json.load(open('t1297L.json'))
allw=[(w[0],w[1],w[2].strip(),si) for si,s in enumerate(words) for w in s['words']]
subs=[]  # (t0,t1,[ (ws,we,text) ])
for c in tl:
    if not c['a']: continue
    a0,a1=c['a']; ws=[]
    for s,e,tx,si in allw:
        if e<=a0+0.12 or s>=a1-0.08: continue
        if tx.lower() in ('aa','hahaha'): continue
        base=tx.strip(',.?'); 
        if base in FIX: tx=tx.replace(base,FIX[base])
        ws.append([c['start']+max(s,a0)-a0, c['start']+min(e,a1)-a0, tx, si])
    j=[]
    for w in ws:
        if j and w[2].startswith('-'): j[-1]=[j[-1][0],w[1],j[-1][2]+w[2],j[-1][3]]
        else: j.append(w)
    ws=j
    # merge "abang Taf" -> "Bang Taf"
    m=[]
    for w in ws:
        b=w[2].strip(',.').lower()
        if m and b in ('taf','bang taf') and m[-1][2].lower()=='abang':
            m[-1]=[m[-1][0],w[1],'Bang Taf'+(',' if w[2].endswith(',') else ''),w[3]]; continue
        if b=='taf': w[2]='Bang '+w[2]
        if b.startswith('mall') and m and m[-1][2]=='KIP':
            m[-1]=[m[-1][0],w[1],'KIP '+w[2],w[3]]; continue
        m.append(w)
    # chunking
    chunk=[]
    def flush():
        if chunk: subs.append(list(chunk)); chunk.clear()
    for w in m:
        if chunk and (w[3]!=chunk[-1][3] or w[0]-chunk[-1][1]>0.3): flush()
        chunk.append(w)
        txt=' '.join(x[2] for x in chunk)
        if len(chunk)>=3 or len(txt)>=15 or w[2].endswith((',','.','?')): flush()
    flush()
    # merge orphans (single short word) into previous chunk when continuous
    k=1
    while k<len(subs):
        a,b=subs[k-1],subs[k]
        if a and b and b[0][3]==a[-1][3] and b[0][0]-a[-1][1]<0.3 and len(' '.join(x[2] for x in a+b))<=24 and (len(b)==1 or len(a)==1) and b[0][0]>=c['start']:
            subs[k-1]=a+b; del subs[k]
        else: k+=1
    # timing: chunk shows from first word start to next chunk start (within clip)
for i,ch in enumerate(subs):
    t0=ch[0][0]; t1=ch[-1][1]+0.25
    if i+1<len(subs): t1=min(max(t1,ch[-1][1]),subs[i+1][0][0]) if subs[i+1][0][0]-ch[-1][1]<0.6 else t1
    ch.insert(0,(t0,t1))
for ch in subs:
    if ch[0][0]<C['HOOK']['start']+C['HOOK']['dur'] and ch[0][1]>=C['HOOK']['start']+C['HOOK']['dur']-0.5:
        ch[0]=(ch[0][0],C['HOOK']['start']+C['HOOK']['dur'])
SF=F('InterDisplay-ExtraBold',66); BF=F('InterDisplay-BlackItalic',104)
_cache={}
def sub_sprite(idx,active,big=False):
    key=(idx,active,big)
    if key in _cache: return _cache[key]
    ch=subs[idx]; ws=[w[2].upper().rstrip(',') for w in ch[1:]]
    FNT=BF if big else SF
    sp=FNT.getlength(' '); widths=[FNT.getlength(w) for w in ws]
    lines=[list(range(len(ws)))]
    if big and sum(widths)+sp*(len(ws)-1)>900 and len(ws)>1:
        best=None
        for cut in range(1,len(ws)):
            a=sum(widths[:cut])+sp*(cut-1); b=sum(widths[cut:])+sp*(len(ws)-cut-1)
            if best is None or max(a,b)<best[0]: best=(max(a,b),cut)
        lines=[list(range(best[1])),list(range(best[1],len(ws)))]
    lh=(128 if big else 110); pad=24
    lw=[sum(widths[k] for k in L)+sp*(len(L)-1) for L in lines]
    im=Image.new('RGBA',(int(max(lw))+2*pad,lh*len(lines)+40+2*pad),(0,0,0,0)); d=ImageDraw.Draw(im)
    for li,L in enumerate(lines):
        x=pad+(max(lw)-lw[li])/2
        for k in L:
            col=GOLD if (k==active or (big and k<active)) else WHITE
            d.text((x,pad+8+li*lh),ws[k],font=FNT,fill=col,stroke_width=11 if big else 8,stroke_fill=(0,0,0))
            x+=widths[k]+sp
    if im.width>990: im=im.resize((990,int(im.height*990/im.width)),Image.LANCZOS)
    sh=im.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v:v*0.6)
    base=Image.new('RGBA',im.size,(0,0,0,0)); base.putalpha(sh)
    base.alpha_composite(im); _cache[key]=base; return base

# ---------- overlays ----------
LOGO=logo_card(200)
HOOK=hook_title()
LT=lower_third('PELANGGAN','Dari Sepang')
Q1=quote_card(['Dalam sebulan','je dapat!'])
Q2=quote_card(['Second car,','hasil duit sendiri'])
Q3=quote_card(['Pengurusan senang je,','sebulan dua settle'])
FEAT=feature_card()
STAMP=stamp('CONFIRM LULUS!')
CONG=pill('TAHNIAH & SELAMAT MEMANDU!',F('InterDisplay-ExtraBold',46),fg=BLACK,bg=GOLD,padx=34,pady=20)
CONG=shadow(CONG,rad=16)[0]
def cx(sp): return (W-sp.width)//2
ctaS=C['CTA']['start']
HOOK_END=C['HOOK']['start']+C['HOOK']['dur']
_ga=(np.clip(1-np.abs(np.linspace(0,1,1100)-0.55)/0.55,0,1)**1.2*120).astype(np.uint8)
HOOK_GRAD=Image.new('RGBA',(W,1100),(0,0,0,0)); HOOK_GRAD.putalpha(Image.fromarray(np.repeat(_ga[:,None],W,1)))
HTAG=shadow(pill('PELANGGAN BANG TAF  \u2022  PROTON S70',F('Inter-ExtraBold',34)),rad=12)[0]
OV=[ # sprite, x, y, t_in, t_out, anim
 (HTAG,None,440,0.05,HOOK_END,'up'),
 (LT,40,1110,C['C']['start']+0.2,C['C']['start']+C['C']['dur'],'left'),
 (HOOK,58,430,C['S70']['start']+0.15,C['S70']['start']+C['S70']['dur']-0.1,'up'),
 (Q2,None,300,C['G2']['start']+0.4,C['H']['start']+0.6,'pop'),
 (FEAT,None,290,C['H']['start']+1.3,C['Q']['start']+2.0,'left'),
 (Q3,None,300,C['J1']['start']+0.3,C['J2']['start']+C['J2']['dur']+0.3,'pop'),
 (STAMP,None,520,C['K2']['start']+0.05,C['X']['start']+0.9,'stamp'),
 (CONG,None,380,C['X']['start']+0.5,ctaS,'up'),
]
def place(frame_im, sp, x, y, t, t_in, t_out, anim):
    if t<t_in or t>t_out: return
    p=ease((t-t_in)/0.35); q=ease((t_out-t)/0.25)
    a=min(p,q)
    if x is None: x=cx(sp)
    if anim=='pop' or anim=='stamp':
        s=back((t-t_in)/0.35)*(1.0 if anim=='pop' else 1.0)
        if anim=='stamp': s=1+ (1.8-1)*(1-ease((t-t_in)/0.22))
        s=max(0.05,s if anim=='stamp' else 0.6+0.4*s)
        if abs(s-1)>0.01:
            sp=sp.resize((max(1,int(sp.width*s)),max(1,int(sp.height*s))),Image.BILINEAR)
        x=x+(int(sp.width/s)-sp.width)//2 if False else (W-sp.width)//2 if True else x
        y=y+int((sp.height/s-sp.height)/2)
    elif anim=='up': y=int(y+60*(1-p))
    elif anim=='left': x=int(x-120*(1-p))
    if a<1:
        sp=sp.copy(); al=sp.split()[3].point(lambda v:int(v*a)); sp.putalpha(al)
    frame_im.alpha_composite(sp,(int(x),int(y)))

# ---------- CTA ----------
def cta_bg():
    f=next(read_frames('sdr/1303.mov',1.6,1.65)); f=blur_apply(f.copy(),P.boxes('1303',1.6))
    f=cv2.GaussianBlur(f,(0,0),22); return f
CTA_BG=cta_bg()
def cta_sprites():
    els=[]
    lg=logo_card(430); els.append((shadow(lg,rad=24,alpha=180)[0],None,170,0.0,'pop'))
    t1=stroke_text('NAK MILIKI',F('InterDisplay-BlackItalic',96),stroke=0)
    t2=stroke_text('PROTON S70 SENDIRI?',F('InterDisplay-BlackItalic',84),stroke=0,fill=GOLD)
    els.append((shadow(t1,rad=12)[0],None,560,0.25,'up')); els.append((shadow(t2,rad=12)[0],None,665,0.4,'up'))
    q=pill('Nak semak kelayakan loan?',F('Inter-Bold',46),fg=WHITE,bg=(255,255,255,40),padx=34,pady=18)
    els.append((q,None,820,0.7,'up'))
    fb=F('Inter-SemiBold',42); lines=['Biar Bang Taf bantu uruskan','dari permohonan sehingga delivery!']
    im=Image.new('RGBA',(980,130),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines): d.text((490,10+i*58),l,font=fb,fill=WHITE,anchor='ma',stroke_width=2,stroke_fill=(0,0,0))
    els.append((im,None,945,1.0,'up'))
    bn=Image.new('RGBA',(900,112),(0,0,0,0)); d=ImageDraw.Draw(bn)
    d.polygon([(28,0),(900,0),(872,112),(0,112)],fill=GOLD+(255,))
    d.text((450,56),'BANG TAF – CONFIRM LULUS!',font=F('InterDisplay-BlackItalic',50),fill=BLACK,anchor='mm')
    els.append((shadow(bn,rad=16)[0],None,1110,1.35,'pop'))
    bt=pill('PM BANG TAF SEKARANG!  →',F('InterDisplay-ExtraBold',54),fg=BLACK,bg=WHITE,padx=50,pady=30)
    els.append((shadow(bt,rad=18,alpha=170)[0],None,1290,1.75,'pulse'))
    return els
CTA_EL=cta_sprites()
def render_cta(t, prev_last):
    z=1.0+0.06*(t/6.0)
    bg=cv2.resize(CTA_BG,None,fx=z,fy=z,interpolation=cv2.INTER_LINEAR)
    oy=(bg.shape[0]-H)//2; ox=(bg.shape[1]-W)//2; bg=bg[oy:oy+H,ox:ox+W].astype(np.float32)
    grad=np.linspace(0.55,0.80,H)[:,None,None]; bg=(bg*(1-grad)+np.array([8,8,10])*grad)
    if prev_last is not None and t<0.4:
        k=ease(t/0.4); bg=bg*k+prev_last.astype(np.float32)*(1-k)
    im=Image.fromarray(bg.clip(0,255).astype(np.uint8)).convert('RGBA')
    for sp,x,y,t_in,anim in CTA_EL:
        if t<t_in: continue
        if anim=='pulse':
            p=ease((t-t_in)/0.35); s=(0.7+0.3*p)*(1+0.035*math.sin((t-t_in)*2*math.pi*1.4) if p>=1 else 1)
            s2=sp.resize((int(sp.width*s),int(sp.height*s)),Image.BILINEAR)
            al=s2.split()[3].point(lambda v:int(v*p)); s2.putalpha(al)
            im.alpha_composite(s2,((W-s2.width)//2,int(y+(sp.height-s2.height)/2)))
        else: place(im,sp,x,y,t,t_in,99,anim if anim!='pop' else 'pop')
    return np.array(im.convert('RGB'))

# ---------- main loop ----------
def zoom(f,z,cxx,cyy):
    if z==1.0: return f
    cw,chh=W/z,H/z; x0=min(max(cxx-cw/2,0),W-cw); y0=min(max(cyy-chh/2,0),H-chh)
    M=np.float32([[z,0,-x0*z],[0,z,-y0*z]])
    return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC)
enc=None
if not PREVIEW:
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-profile:v','high','-r',str(FPS),OUT],stdin=subprocess.PIPE)
samples=[float(s) for s in sys.argv[2].split(',')] if PREVIEW else None
import os
def composite(f,t):
    if os.environ.get("NOGFX"): return f
    im=Image.fromarray(f).convert('RGBA')
    if t<HOOK_END+0.3:
        a=1.0 if t<HOOK_END else max(0,1-(t-HOOK_END)/0.3)
        g=HOOK_GRAD.copy(); g.putalpha(HOOK_GRAD.split()[3].point(lambda v:int(v*a))); im.alpha_composite(g,(0,0))
    if t<ctaS: im.alpha_composite(LOGO,(36,150))
    for sp,x,y,a,b,an in OV: place(im,sp,x,y,t,a,b,an)
    for i,ch in enumerate(subs):
        (t0,t1)=ch[0]
        if t0<=t<t1:
            act=max([k for k,w in enumerate(ch[1:]) if w[0]<=t+0.02] or [0])
            big=t0<HOOK_END
            sp=sub_sprite(i,act,big); p=ease((t-t0)/(0.16 if big else 0.12)); s=(0.75+0.25*back((t-t0)/0.2)) if big else 0.88+0.12*p
            if abs(s-1)>0.001: sp=sp.resize((max(1,int(sp.width*s)),max(1,int(sp.height*s))),Image.BILINEAR)
            if big: im.alpha_composite(sp,((W-sp.width)//2,520+int((300-sp.height)/2)))
            else: im.alpha_composite(sp,((W-sp.width)//2,1300+int((140-sp.height)/2)))
    return np.array(im.convert('RGB'))
last=None; n=0; outframes=[]
for c in tl:
    nfr=int(round(c['dur']*FPS))
    if c['name']=='CTA':
        for k in range(nfr):
            t=c['start']+k/FPS
            if PREVIEW and not any(abs(t-s)<0.5/FPS for s in samples): continue
            fr=render_cta(k/FPS,last) if not os.environ.get("NOGFX") else np.zeros((H,W,3),np.uint8)
            if PREVIEW: outframes.append((t,fr))
            else: enc.stdin.write(fr.tobytes())
        continue
    src=f"sdr/{c['vsrc']}.mov"
    need = (not PREVIEW) or any(c['start']-0.01<=s<c['start']+c['dur'] for s in samples)
    if not need: continue
    for k,f in enumerate(read_frames(src,c['vin'],c['vin']+c['dur']+0.2)):
        if k>=nfr: break
        t=c['start']+k/FPS; st=c['vin']+k/FPS
        if PREVIEW and not any(abs(t-s)<0.5/FPS for s in samples):
            continue
        assert any(tr[0]==c['vsrc'] and tr[1]-1e-6<=st<tr[2] for tr in P.tr), ('no plate track for',c['name'],st)
        f=blur_apply(f.copy(),P.boxes(c['vsrc'],st))
        z,zx,zy=c['zoom']
        if c['name']=='HOOK': z=z+0.07*k/max(1,nfr-1)
        f=zoom(f,z,zx,zy)
        if c['name']=='X': last=f.copy()
        fr=composite(f,t)
        if PREVIEW: outframes.append((t,fr))
        else: enc.stdin.write(fr.tobytes())
    if c['name']=='X' and PREVIEW and last is None:
        pass
    if c['name']=='X' and not PREVIEW: pass
if PREVIEW:
    for t,fr in outframes: Image.fromarray(fr).save(f'{OUT}_{t:05.2f}.jpg',quality=88)
else:
    enc.stdin.close(); enc.wait()
json.dump([[ch[0],[w[2] for w in ch[1:]]] for ch in subs],open('subs_used.json','w'),indent=0)
print('done',NF)
