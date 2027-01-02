import json,subprocess,shutil,os,numpy as np
S='/tmp/claude-0/s/831568504960/scratchpad/';R=44100
def go(n,frasa):
    o=f'{S}vo/asal_{n}.mp3'
    if not os.path.exists(o): shutil.copy(f'{S}vo/{n}.mp3',o); shutil.copy(f'{S}film/w{n}.json',f'{S}vo/asal_w{n}.json')
    w=json.load(open(f'{S}vo/asal_w{n}.json'))
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',o,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'<f4').copy()
    e=np.sqrt(np.convolve(a*a,np.ones(441)/441,'same'))
    def sunyi(t0,t1): i,j=int(t0*R),int(t1*R); return i+int(np.argmin(e[i:j]))
    tw=[x['text'] for x in w]
    for f in frasa[::-1]:
        k=[i for i in range(len(tw)) if tw[i:i+len(f)]==f]; assert len(k)==1,(f,k); i=k[0];j=i+len(f)-1
        p=sunyi(w[i-1]['end']-.06,w[i]['start']+.06); q=sunyi(w[j]['end']-.03,w[j+1]['start']+.03)
        # simpan jeda koma asal: 0.18s senyap
        m=int(.012*R); L=a[:p].copy();Q=a[q:].copy(); L[-m:]*=np.linspace(1,0,m);Q[:m]*=np.linspace(0,1,m); g=np.zeros(int(.14*R),'f4'); print(n,f,'potong',round(p/R,2),round(q/R,2),'aras',round(float(e[p]),4),round(float(e[q]),4))
        a=np.concatenate([L,g,Q]); e=np.sqrt(np.convolve(a*a,np.ones(441)/441,'same')); d=(q-p)/R-.14
        for x in w[j+1:]: x['start']=round(x['start']-d,3);x['end']=round(x['end']-d,3)
        del w[i:j+1];del tw[i:j+1]
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(R),'-ac','1','-i','-','-b:a','192k',f'{S}vo/{n}.mp3'],input=a.astype('<f4').tobytes(),check=True)
    json.dump(w,open(f'{S}film/w{n}.json','w'))
    b=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{S}/vo/{n}.mp3','-ac','1','-ar','24000','-f','s16le','-'],capture_output=True).stdout,'<i2')/32768
    v=np.array([np.sqrt((b[j*800:(j+1)*800]**2).mean()) for j in range(len(b)//800)]);v=np.convolve(v,[.25,.5,.25],'same');json.dump([round(float(x),3) for x in np.clip(v/np.percentile(v,95),0,1)],open(f'{S}/film/env{n}.json','w'))
go(12,[['tahun','depan,']]); go(25,[['tahun','ni,'],['awal','tahun','depan.']])
