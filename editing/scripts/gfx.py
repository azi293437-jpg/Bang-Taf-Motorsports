from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os
FD='/usr/share/fonts/opentype/inter/'
def F(name,size): return ImageFont.truetype(FD+name+'.otf',size)
GOLD=(247,198,0); WHITE=(255,255,255); BLACK=(10,10,10); DARK=(14,14,16)
LOGO_SRC=os.path.join(os.path.dirname(__file__),'..','dl_logo','logo.png')

def shadow(im,rad=18,off=(0,8),alpha=150):
    W,H=im.size; pad=rad*3
    sh=Image.new('RGBA',(W+pad*2,H+pad*2),(0,0,0,0))
    a=im.split()[3].point(lambda v:v*alpha//255)
    blk=Image.new('RGBA',im.size,(0,0,0,255)); blk.putalpha(a)
    sh.paste(blk,(pad+off[0],pad+off[1]),blk); sh=sh.filter(ImageFilter.GaussianBlur(rad))
    sh.alpha_composite(im,(pad,pad)); return sh,pad

def logo_card(width=250, border=4):
    lg=Image.open(LOGO_SRC).convert('RGB').crop((20,6,362,256))
    h=int(width*lg.height/lg.width); lg=lg.resize((width,h),Image.LANCZOS)
    card=Image.new('RGBA',(width+2*border,h+2*border),(0,0,0,0))
    d=ImageDraw.Draw(card); d.rounded_rectangle([0,0,card.width-1,card.height-1],radius=22,fill=GOLD+(255,))
    m=Image.new('L',lg.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,width-1,h-1],radius=18,fill=255)
    card.paste(lg,(border,border),m)
    return card

def text_size(font,txt):
    b=font.getbbox(txt); return b[2]-b[0], b[3]-b[1], b

def pill(txt, font, fg=BLACK, bg=GOLD, padx=26, pady=12, radius=None):
    w,h,b=text_size(font,txt)
    im=Image.new('RGBA',(w+2*padx,h+2*pady),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,im.width-1,im.height-1],radius=radius if radius is not None else im.height//2,fill=bg+(255,) if len(bg)==3 else bg)
    d.text((padx-b[0],pady-b[1]),txt,font=font,fill=fg); return im

def stroke_text(txt,font,fill=WHITE,stroke=6,stroke_fill=(0,0,0)):
    w,h,b=text_size(font,txt); p=stroke+4
    im=Image.new('RGBA',(w+2*p,h+2*p),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((p-b[0],p-b[1]),txt,font=font,fill=fill,stroke_width=stroke,stroke_fill=stroke_fill); return im

def hook_title():
    W=1000; im=Image.new('RGBA',(W,440),(0,0,0,0)); d=ImageDraw.Draw(im)
    p=pill('CUSTOMER DELIVERY',F('Inter-ExtraBold',34)); im.alpha_composite(p,(0,0))
    t=stroke_text('PROTON S70',F('InterDisplay-BlackItalic',136),stroke=0); 
    s,pad=shadow(t,rad=14,off=(0,6),alpha=170); im.alpha_composite(s,(-pad-8,p.height+6-pad))
    y=p.height+6+t.height+20
    d.rectangle([4,y,170,y+8],fill=GOLD+(255,)); d.rectangle([180,y,230,y+8],fill=WHITE+(255,))
    sub=F('Inter-Bold',40); d.text((4,y+26),'Delivery bersama Bang Taf Motorsport',font=sub,fill=WHITE,stroke_width=3,stroke_fill=(0,0,0))
    return im

def lower_third(top,bottom):
    f1=F('Inter-ExtraBold',40); f2=F('Inter-SemiBold',32)
    w1,h1,_=text_size(f1,top); w2,h2,_=text_size(f2,bottom)
    W=max(w1,w2)+70; H=h1+h2+58
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,W-1,H-1],radius=18,fill=(12,12,14,225))
    d.rounded_rectangle([0,0,10,H-1],radius=5,fill=GOLD+(255,))
    d.text((34,18),top,font=f1,fill=GOLD,anchor='lt'); d.text((34,18+h1+16),bottom,font=f2,fill=WHITE,anchor='lt')
    return shadow(im,rad=14)[0]

def quote_card(lines, label='KATA PELANGGAN'):
    fq=F('InterDisplay-ExtraBold',64); fl=F('Inter-Bold',28); fm=F('InterDisplay-Black',150)
    ws=[text_size(fq,l)[0] for l in lines]; lh=78
    W=max(max(ws)+120,560); H=110+lh*len(lines)+40
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,W-1,H-1],radius=28,fill=(255,255,255,240))
    d.rounded_rectangle([0,0,W-1,H-1],radius=28,outline=GOLD+(255,),width=5)
    d.text((40,-12),'“',font=fm,fill=GOLD)
    d.text((W-40,34),label,font=fl,fill=(110,110,110),anchor='ra')
    for i,l in enumerate(lines): d.text((W//2,110+i*lh),l,font=fq,fill=BLACK,anchor='ma')
    return shadow(im,rad=20,alpha=140)[0]

def feature_card():
    rows=[('ENJIN','1.5L TGDi TURBO'),('KUASA','150 PS  |  226 Nm'),('TRANSMISI','7-SPEED DCT')]
    fh=F('InterDisplay-BlackItalic',46); fk=F('Inter-Bold',24); fv=F('InterDisplay-ExtraBold',44)
    W=640; rh=104; H=96+rh*len(rows)+20
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,W-1,H-1],radius=26,fill=(12,12,14,232))
    d.rounded_rectangle([0,0,W-1,H-1],radius=26,outline=(255,255,255,40),width=2)
    d.rounded_rectangle([0,0,W-1,84],radius=26,fill=GOLD+(255,)); d.rectangle([0,50,W-1,84],fill=GOLD+(255,))
    d.text((32,42),'PROTON S70',font=fh,fill=BLACK,anchor='lm')
    d.text((W-32,42),'SPESIFIKASI',font=fk,fill=BLACK,anchor='rm')
    for i,(k,v) in enumerate(rows):
        y=96+i*rh
        d.text((32,y+14),k,font=fk,fill=GOLD)
        d.text((32,y+44),v,font=fv,fill=WHITE)
        if i<len(rows)-1: d.line([(32,y+rh-4),(W-32,y+rh-4)],fill=(255,255,255,45),width=2)
    return shadow(im,rad=20,alpha=160)[0]

def stamp(txt='CONFIRM LULUS!'):
    f=F('InterDisplay-BlackItalic',112); w,h,b=text_size(f,txt)
    W=w+90; H=h+70
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,W-1,H-1],radius=24,fill=GOLD+(255,))
    d.rounded_rectangle([10,10,W-11,H-11],radius=18,outline=BLACK+(255,),width=5)
    d.text((W//2,H//2),txt,font=f,fill=BLACK,anchor='mm')
    return shadow(im,rad=22,alpha=180)[0].rotate(-4,resample=Image.BICUBIC,expand=True)
