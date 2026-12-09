"""Convert ElevenLabs MCP word timestamps (vo/batch*.json, vo/l1.words.json) into
ElevenLabs-style character alignment files vo/<id>.json used by make_timing.py.
Characters inside a word are interpolated linearly; spaces/punctuation between
words take the previous word's end time."""
import json, glob, re, os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
S=json.load(open(P+'script.json'))
text={l['id']:l['text'] for sc in S['scenes'] for l in sc['lines']}
W={}
for f in sorted(glob.glob(P+'vo/batch*.json')):
    for k,v in json.load(open(f)).items(): W[k]=v['w']
W['l1']=[[w['text'],w['start'],w['end']] for w in json.load(open(P+'vo/l1.words.json'))]
for lid,t in text.items():
    words=W[lid]; cst=[0.0]*len(t); cen=[0.0]*len(t)
    pos=0; prev_end=0.0
    for wt,a,b in words:
        i=t.find(wt,pos)
        assert i>=0, (lid,wt,pos)
        for j in range(pos,i): cst[j]=cen[j]=prev_end      # gap chars
        n=len(wt)
        for j in range(n):
            cst[i+j]=a+(b-a)*j/n; cen[i+j]=a+(b-a)*(j+1)/n
        pos=i+n; prev_end=b
    for j in range(pos,len(t)): cst[j]=cen[j]=prev_end
    json.dump({'alignment':{'characters':list(t),'character_start_times_seconds':[round(x,4) for x in cst],
               'character_end_times_seconds':[round(x,4) for x in cen]},'words':words},
              open(P+f'vo/{lid}.json','w'),ensure_ascii=False)
print('wrote',len(text))
