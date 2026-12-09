import json,re
E='/tmp/claude-0/s/094508706314/scratchpad/edit'
A=json.load(open(E+'/aligned.json')); T=json.load(open(E+'/timeline.json'))
ST={int(k):v for k,v in T['ST'].items()}; TOTAL=T['TOTAL']; LEAD=0.15
HL={'proton','saga','bang','taf','ratus-ratus','ringgit','komen'}
def chunks(ws):
    out=[];cur=[]
    for k,(w,s,e) in enumerate(ws):
        if cur and (s-cur[-1][2]>0.35 or (len(' '.join(x[0] for x in cur))+1+len(w)>24 and cur[-1][0].lower() not in ('proton','bang'))): out.append(cur);cur=[]
        cur.append((w,s,e))
        txt=' '.join(x[0] for x in cur)
        end_punct=w[-1] in '.,?!'
        nxt=ws[k+1][0] if k+1<len(ws) else ''
        if (end_punct and len(cur)>=2) or len(cur)>=4 or len(txt)>=20:
            # keep 'Proton Saga' / 'Bang Taf' together
            if w.lower()=='proton' or w.lower()=='bang': continue
            out.append(cur);cur=[]
    if cur: out.append(cur)
    return out
def ts(t):
    h=int(t//3600);m=int(t%3600//60);s=t%60
    return f"{h}:{m:02d}:{s:05.2f}"
def srt_ts(t):
    ms=int(round(t*1000));h=ms//3600000;m=ms//60000%60;s=ms//1000%60
    return f"{h:02d}:{m:02d}:{s:02d},{ms%1000:03d}"
ev=[];srt=[]
for i in range(1,7):
    cs=chunks(A[str(i)]); off=ST[i]+LEAD
    for k,c in enumerate(cs):
        st=off+c[0][1]-0.05
        en=off+c[-1][2]+0.15
        if k+1<len(cs):
            nst=off+cs[k+1][0][1]-0.05
            if nst-en<0.5: en=nst
        plain=' '.join(w for w,_,_ in c)
        styled=' '.join(('{\\c&H00D7FF&}'+w+'{\\c&HFFFFFF&}') if re.sub(r'[^a-z-]','',w.lower()) in HL else w for w,_,_ in c)
        ev.append(f"Dialogue: 1,{ts(st)},{ts(en)},Sub,,0,0,0,,{{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}}{styled}")
        srt.append((st,en,plain))
# overlays
s4=ST[4]; s6=ST[6]
kom=s6+LEAD+[s for w,s,e in A['6'] if w.lower().startswith('komen')][0]
hub=s6+LEAD+[s for w,s,e in A['6'] if w.lower().startswith('hubungi')][0]
pro=s6+LEAD+[s for w,s,e in A['6'] if w.lower().startswith('proton')][0]
ev.append(f"Dialogue: 2,{ts(s4+0.5)},{ts(s4+4.9)},Name,,0,0,0,,{{\\fad(250,200)\\move(-300,1180,60,1180,0,350)}}BANG TAF")
ev.append(f"Dialogue: 2,{ts(s4+0.6)},{ts(s4+4.9)},NameSub,,0,0,0,,{{\\fad(250,200)\\move(-300,1262,62,1262,0,380)}}PENYELESAI MASALAH KERETA ANDA")
pop='{\\fscx40\\fscy40\\t(0,180,\\fscx110\\fscy110)\\t(180,280,\\fscx100\\fscy100)}'
H=s6+T['H6']
ev.append(f"Dialogue: 3,{ts(kom-0.05)},{ts(H)},CTA1,,0,0,0,,{pop}KOMEN \"SAGA\"")
ev.append(f"Dialogue: 3,{ts(hub-0.05)},{ts(H)},CTA2,,0,0,0,,{pop}HUBUNGI BANG TAF")
# on the final MC3 hero shot the CTA moves below the car so the car stays clear
ev.append(f"Dialogue: 3,{ts(H+0.15)},{ts(TOTAL)},CTA3,,0,0,0,,{{\\fad(200,0)}}KOMEN \"SAGA\"")
ev.append(f"Dialogue: 3,{ts(H+0.3)},{ts(TOTAL)},CTA4,,0,0,0,,{{\\fad(200,0)}}HUBUNGI BANG TAF")
ev.append(f"Dialogue: 2,{ts(pro-0.3)},{ts(TOTAL)},Box,,0,0,0,,{{\\fad(300,0)\\pos(0,0)\\c&H2A1406&\\1a&H38&\\p1}}m 0 0 l 1080 0 l 1080 430 l 0 430{{\\p0}}")
ev.append(f"Dialogue: 3,{ts(pro-0.2)},{ts(TOTAL)},EndBrand,,0,0,0,,{{\\fad(300,0)}}BANG TAF")
ev.append(f"Dialogue: 3,{ts(pro-0.05)},{ts(TOTAL)},EndSub,,0,0,0,,{{\\fad(300,0)}}PENYELESAI MASALAH KERETA ANDA")
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter Black,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,6,3,2,60,60,470,1
Style: Name,Inter Black,78,&H00FFFFFF,&H00FFFFFF,&H00B5520F,&H00000000,0,0,0,0,100,100,2,0,3,16,0,7,0,0,0,1
Style: NameSub,Inter ExtraBold,36,&H00101010,&H00FFFFFF,&H0000D7FF,&H00000000,0,0,0,0,100,100,1,0,3,12,0,7,0,0,0,1
Style: CTA1,Inter Black,96,&H00101010,&H00FFFFFF,&H0000D7FF,&H00000000,0,0,0,0,100,100,2,0,3,22,0,8,0,0,1010,1
Style: CTA2,Inter Black,70,&H00FFFFFF,&H00FFFFFF,&H00D35A1E,&H00000000,0,0,0,0,100,100,2,0,3,18,0,8,0,0,1170,1
Style: CTA3,Inter Black,64,&H00101010,&H00FFFFFF,&H0000D7FF,&H00000000,0,0,0,0,100,100,2,0,3,16,0,8,0,0,1600,1
Style: CTA4,Inter Black,50,&H00FFFFFF,&H00FFFFFF,&H00D35A1E,&H00000000,0,0,0,0,100,100,2,0,3,14,0,8,0,0,1715,1
Style: EndBrand,Inter Black,110,&H00FFFFFF,&H00FFFFFF,&H00B5520F,&H80000000,0,0,0,0,100,100,4,0,1,8,4,8,0,0,190,1
Style: Box,Inter,20,&H00000000,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: EndSub,Inter ExtraBold,44,&H0000D7FF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,2,0,1,5,3,8,0,0,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(E+'/subs.ass','w').write(hdr+'\n'.join(ev)+'\n')
with open(E+'/BangTaf_ProtonSaga_subtitle_MS.srt','w') as f:
    for n,(a,b,t) in enumerate(srt,1): f.write(f"{n}\n{srt_ts(a)} --> {srt_ts(b)}\n{t}\n\n")
print(len(srt),'subs; komen',round(kom,2),'hub',round(hub,2),'proton',round(pro,2))
