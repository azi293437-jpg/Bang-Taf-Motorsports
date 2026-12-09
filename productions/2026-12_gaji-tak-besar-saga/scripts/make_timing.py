"""Build timing.json from script.json.
Mode A (no VO): estimate durations from character count.
Mode B (VO): uses vo/<line>.mp3 + vo/<line>.json (ElevenLabs with-timestamps alignment)."""
import json, os, re, subprocess
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
S=json.load(open(P+'script.json'))
CPS=float(os.environ.get('CPS','18.3'))
GAP_LINE, GAP_SCENE, START = 0.22, 0.45, 0.3
def clean(s): return re.sub(r'[\[\]]','',s)
def dur(path):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',path]).decode())
t=START; out={'scenes':[], 'lines':{}, 'captions':[], 'vo':[]}
for si,sc in enumerate(S['scenes']):
    s0=t
    for li,ln in enumerate(sc['lines']):
        text=ln['text']; mp3=P+f"vo/{ln['id']}.mp3"; al=P+f"vo/{ln['id']}.json"
        if os.path.exists(mp3) and os.path.exists(al):
            d=dur(mp3); A=json.load(open(al))['alignment']
            chars=A['characters']; cst=A['character_start_times_seconds']; cen=A['character_end_times_seconds']
            # speech end = last non-space char end
            d_speech=max(cen) if cen else d
            out['vo'].append({'id':ln['id'],'file':f"vo/{ln['id']}.mp3",'start':round(t,3)})
            def char_time(idx): return cst[min(idx,len(cst)-1)]
            full=''.join(chars)
        else:
            d_speech=len(text)/CPS+0.15; d=d_speech; full=None
        # captions: pair fragments into 2-line pages
        subs=ln['subs']; pages=[subs[i:i+2] for i in range(0,len(subs),2)]
        # page timing proportional to chars (or alignment)
        frag_txt=[clean(x) for x in subs]; total=sum(len(x) for x in frag_txt)
        pos=0; cum=0
        for pg in pages:
            n=sum(len(clean(x)) for x in pg)
            if full:
                # locate by char offset in full text
                a=char_time(int(cum/total*len(full))); b=char_time(int((cum+n)/total*len(full))-1) if cum+n<total else d_speech
            else:
                a=cum/total*d_speech; b=(cum+n)/total*d_speech
            out['captions'].append({'line':ln['id'],'start':round(t+a,3),'end':round(t+b+0.12,3),'lines':pg})
            cum+=n
        out['lines'][ln['id']]={'start':round(t,3),'end':round(t+d_speech,3),'text':text,'scene':sc['id']}
        if full: out['lines'][ln['id']]['ct']=[round(x,3) for x in cst]
        t+=d_speech+(GAP_LINE if li<len(sc['lines'])-1 else 0)
    t+=GAP_SCENE
    out['scenes'].append({'id':sc['id'],'name':sc['name'],'start':round(s0,3),'end':round(t,3)})
# outro tail for logo
out['scenes'][-1]['end']=round(t+2.4,3)
out['duration']=round(t+2.4,3)
# fix caption overlaps
c=out['captions']
for i in range(len(c)-1): c[i]['end']=min(c[i]['end'],c[i+1]['start'])
json.dump(out,open(P+'timing.json','w'),indent=1,ensure_ascii=False)
print('duration',out['duration'],'vo' if out['vo'] else 'estimated')
for s in out['scenes']: print(s)
