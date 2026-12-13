# second-pass tightening on the v1 cut timeline -> new source EDL + remapped transcript
import json, numpy as np, subprocess
R='/tmp/claude-0/s/876099857218/scratchpad'
old=json.load(open(f'{R}/work/edl_v1.json'))
tr=json.load(open(f'{R}/work/cut_transcript_v1.json'))
words=[w for s in tr for w in s['words']]
raw=subprocess.run(['ffmpeg','-v','error','-i',f'{R}/audio/voice16k_v1.wav','-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.int16).astype(np.float32)/32768
n=len(x)//160; db=20*np.log10(np.sqrt(np.mean(x[:n*160].reshape(n,160)**2,1))+1e-9)
thr=np.percentile(db,10)+0.30*(np.percentile(db,95)-np.percentile(db,10))
sil=[];s=None
for i,v in enumerate(db<=thr):
    if v and s is None: s=i
    if not v and s is not None: sil.append([s/100,i/100]); s=None
# merge runs split by tiny blips
m=[]
for a,b in sil:
    if m and a-m[-1][1]<0.07: m[-1][1]=b
    else: m.append([a,b])
DUR=old[-1]['out_e']
def prev_word(t):
    p=[w for w in words if w['e']<=t+0.15]
    return p[-1]['w'] if p else '.'
cuts=[]
for a,b in m:
    d=b-a
    if a<0.05 or b>DUR-0.05: continue
    end_sent=prev_word(a).strip()[-1:] in '.?!'
    keep=0.20 if end_sent else 0.12
    if d-keep<0.08: continue
    cuts.append((a+keep*0.4, b-keep*0.6))
# manual content cuts (hanging fragment + filler)
cuts.append((131.12,135.64))   # "10 km, 30 km dah ada tempat petrol pump,"
cuts.append((164.32,165.06))   # "So,"
cuts.sort()
mc=[]
for a,b in cuts:
    if mc and a<=mc[-1][1]: mc[-1][1]=max(mc[-1][1],b)
    else: mc.append([a,b])
keeps=[];cur=0.0
for a,b in mc:
    keeps.append((cur,a)); cur=b
keeps.append((cur,DUR))
# map old-cut-time intervals to source segments
def to_src(a,b):
    out=[]
    for g in old:
        s=max(a,g['out_s']); e=min(b,g['out_e'])
        if e-s>1e-4:
            out.append(dict(s=g['s']+(s-g['out_s']), e=g['s']+(e-g['out_s']), range=g['range'], cs=s, ce=e))
    return out
segs=[]
for a,b in keeps:
    segs+=to_src(a,b)
# merge contiguous source pieces
mg=[]
for g in segs:
    if mg and abs(g['s']-mg[-1]['e'])<1e-3: mg[-1]['e']=g['e']; mg[-1]['ce']=g['ce']
    else: mg.append(g)
# frame snap & output times
t=0; new=[]
for i,g in enumerate(mg):
    s=round(g['s']*30)/30; e=round(g['e']*30)/30
    if e-s<2/30: continue
    gap=(mg[i+1]['cs']-g['ce']) if i+1<len(mg) else None
    shift=s-g['s']
    new.append(dict(s=round(s,4),e=round(e,4),range=g['range'],next_gap=round(gap,3) if gap else None,
                    cs=g['cs']+shift,ce=g['cs']+shift+(e-s),out_s=round(t,4),out_e=round(t+e-s,4)))
    t+=e-s
json.dump(new,open(f'{R}/work/edl.json','w'),indent=1)
# remap words
def mapt(ct):
    for g in new:
        if g['cs']-0.02<=ct<=g['ce']+0.02: return g['out_s']+min(max(ct-g['cs'],0),g['ce']-g['cs'])
    return None
nw=[]
for w in words:
    if 130.9<=w['s']<=135.5 and w['w'].strip() in ('10','-30km','dah','ada','tempat','petrol','pump,'): continue
    if 164.2<=w['s']<=164.6 and w['w'].strip()=='So,': continue
    s=mapt(w['s']); e=mapt(w['e'])
    if s is None:  # start fell inside a trimmed silence -> snap to next kept start
        s=min((g['out_s'] for g in new if g['cs']>=w['s']), default=None)
    if e is None:
        e=max((g['out_e'] for g in new if g['ce']<=w['e']), default=s)
    if s is None: continue
    nw.append(dict(word=w['word'] if 'word' in w else w['w'],w=w['w'],s=s,e=max(e,s+0.05),p=w.get('p',1)))
json.dump([dict(start=nw[0]['s'],end=nw[-1]['e'],text='',words=nw)],open(f'{R}/work/cut_transcript.json','w'),ensure_ascii=False,indent=1)
print('cuts',len(mc),'segments',len(new),'old',round(DUR,2),'new',round(t,2))
print(' '.join(f"{w['w']}@{w['s']:.2f}" for w in nw))
