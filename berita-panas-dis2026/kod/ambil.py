# ambil.py <status.json> : muat turun suara + words, padankan dengan skrip
import json,sys,re,subprocess,difflib,os,urllib.request,numpy as np
S='/tmp/claude-0/s/831568504960/scratchpad'; P=json.load(open(S+'/prompt.json')); D=json.load(open(sys.argv[1]))
print(D['status_counts'])
nz=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
def sim(a,b):
    a,b=nz(a),nz(b)
    return 1 if a==b else difflib.SequenceMatcher(None,a,b).ratio()
def align(sw,hw):
    n,m=len(sw),len(hw);C=np.zeros((n+1,m+1));B=np.zeros((n+1,m+1),int);C[1:,0]=np.arange(1,n+1)*.75;C[0,1:]=np.arange(1,m+1)*.75;B[1:,0]=1;B[0,1:]=2
    for i in range(1,n+1):
        for j in range(1,m+1):
            o=[C[i-1,j-1]+1.3*(1-sim(sw[i-1],hw[j-1]['text'])),C[i-1,j]+.75,C[i,j-1]+.75];k=int(np.argmin(o));C[i,j]=o[k];B[i,j]=k
    i,j=n,m;R=[None]*n
    while i or j:
        k=B[i,j]
        if k==0:R[i-1]=j-1;i-=1;j-=1
        elif k==1:i-=1
        else:j-=1
    return R,C[n,m]
def simpan(n,hw):
    sw=P[str(n)]['words'];R,c=align(sw,hw);out=[None]*len(sw)
    for i,r in enumerate(R):
        if r is not None:out[i]=[hw[r]['start'],hw[r]['end']]
    i=0
    while i<len(sw):
        if out[i] is None:
            k=i
            while k<len(sw) and out[k] is None:k+=1
            a=out[i-1][1] if i else max(0,(out[k][0] if k<len(sw) else 1)-.3*(k-i)); b=out[k][0] if k<len(sw) else a+.3*(k-i)
            if b-a<.08*(k-i) and i: a=(out[i-1][0]+out[i-1][1])/2; out[i-1][1]=a
            for q in range(i,k):out[q]=[a+(b-a)*(q-i)/(k-i),a+(b-a)*(q-i+1)/(k-i)]
            i=k
        else:i+=1
    json.dump([{'text':w,'type':'word','start':round(a,3),'end':round(b,3)} for w,(a,b) in zip(sw,out)],open(f'{S}/film/w{n}.json','w'))
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{S}/vo/{n}.mp3','-ac','1','-ar','24000','-f','s16le','-'],capture_output=True).stdout,'<i2')/32768
    e=np.array([np.sqrt((a[j*800:(j+1)*800]**2).mean()) for j in range(len(a)//800)]);e=np.convolve(e,[.25,.5,.25],'same');json.dump([round(float(x),3) for x in np.clip(e/np.percentile(e,95),0,1)],open(f'{S}/film/env{n}.json','w'))
    bad=[(sw[i],hw[r]['text'] if r is not None else '-') for i,r in enumerate(R) if r is None or sim(sw[i],hw[r]['text'])<.99]
    print(n,'dur',round(len(a)/24000,1),'akhir',round(out[-1][1],2),'kos',round(c,1),'beza',bad)
if __name__=='__main__':
    pr={P[n]['prompt'][:200]:n for n in P};L={x['generation_id']:x for x in D['generation_links']};H={}
    for g in D['generations']:
        if g.get('prompt') and g['prompt'][:200] in pr and g['id'] in L:
            n=pr[g['prompt'][:200]];f=f'{S}/vo/{n}.mp3'
            if not os.path.exists(f):open(f,'wb').write(urllib.request.urlopen(L[g['id']]['download_url'],timeout=40).read())
            H[n]=1
    print('ada',sorted(H,key=int))
    for m in D['media']:
        if m['kind']!='audio' or not m.get('words'): continue
        n=pr.get(m['prompt'][:200])
        if n: simpan(int(n),[x for x in m['words'] if x.get('type','word')=='word' and not re.match(r'^[\[(].*[\])]$',x['text'].strip())])
