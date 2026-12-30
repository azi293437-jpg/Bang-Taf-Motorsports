import json,subprocess,wave,numpy as np
from scipy.signal import butter,sosfiltfilt
S='/tmp/claude-0/s/831568504960/scratchpad'; R=48000
def rd(f,ss=0,t=None,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-ac',str(ch),'-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'<f4').reshape(-1,ch).astype(float)
OFF=[36.0,72.0,104.55,36.0,72.0]
import sys
for n in map(int,sys.argv[1].split(",")):
    m=json.load(open(f'{S}/meta{n}.json')); N=int(m['dur']*R)
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{S}/vo/{n}.mp3','-af','highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout
    v=np.frombuffer(raw,'<f4').astype(float); v=np.pad(v,(0,max(0,N-len(v))))[:N]
    env=np.sqrt(np.clip(sosfiltfilt(butter(1,4,fs=R,output='sos'),v*v),0,None)); vr=np.sqrt((v[env>env.max()*.12]**2).mean()); v*=.13/vr; env*=.13/vr
    mu=rd(f'{S}/a/music.m4a',OFF[(n-1)%5],m['dur'],2); mu=np.pad(mu,((0,max(0,N-len(mu))),(0,0)))[:N]; mu*=.13/np.sqrt((mu**2).mean())
    duck=np.clip(env/.05,0,1); gain=10**((-13-9*duck)/20); mu*=gain[:,None]
    f=np.ones(N); k=int(.8*R); f[-k:]=np.linspace(1,0,k); mu*=f[:,None]
    fx=np.zeros(N)
    for t,name,g in m['ev']:
        w=wave.open(f'{S}/film/sfx/{name}.wav'); x=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768*g*.38; i=max(0,int(t*R)); x=x[:max(0,N-i)]; fx[i:i+len(x)]+=x
    o=mu+(v+fx)[:,None]; o=o/max(1,np.abs(o).max()/.98)
    (o*32767).astype('<i2').tofile(f'{S}/mix{n}.raw')
    base=['ffmpeg','-hide_banner','-y','-f','s16le','-ar',str(R),'-ac','2','-i',f'{S}/mix{n}.raw']
    e=subprocess.run(base+['-af','loudnorm=I=-14:TP=-1.2:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(e[e.rindex('{'):e.rindex('}')+1])
    subprocess.run(base+['-v','error','-af',f"loudnorm=I=-14:TP=-1.2:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}",'-ar',str(R),f'{S}/mix{n}.wav'],check=True); print(n,j['input_i'],j['input_tp'],len(m['ev']))
