# Voice chain via ffmpeg, then numpy mix with explicit loudness targets.
import sys, subprocess, wave, numpy as np, pyloudnorm as pyln
sys.path.insert(0,sys.path[0]); from edl import timeline
tl,T=timeline(); C={c['name']:c for c in tl}
OUT,MUS=sys.argv[1],sys.argv[2]
BED_UNDER=float(sys.argv[3]) if len(sys.argv)>3 else -31.0   # music LUFS under speech
BED_OPEN=-15.5                                                 # music LUFS in drive-off + CTA
parts=[]; fc=[]
for k,c in enumerate(tl):
    d=c['dur']
    if c['a']:
        fc.append(f"[0:a]atrim=start={c['a'][0]:.3f}:duration={d:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.015:.4f}:d=0.015[s{k}]")
    else:
        fc.append(f"anullsrc=r=48000:cl=mono,atrim=duration={d:.4f}[s{k}]")
    parts.append(f"[s{k}]")
fc.append(''.join(parts)+f"concat=n={len(tl)}:v=0:a=1[cat]")
fc.append("[cat]highpass=f=85,lowpass=f=12000,afftdn=nr=14:nf=-32:tn=1,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=2.5,"
          "acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=3,aresample=48000,aformat=channel_layouts=stereo[out]")
subprocess.run(['ffmpeg','-v','error','-y','-i','sdr/1297.mov','-filter_complex',';'.join(fc),'-map','[out]','-c:a','pcm_f32le','voice_tmp.wav'],check=True)
def load(f):
    w=wave.open(f) if not f.endswith('tmp.wav') else None
    import soundfile as sf
    a,sr=sf.read(f,dtype='float32',always_2d=True); return a,sr
import soundfile as sf
voice,sr=sf.read('voice_tmp.wav',dtype='float32',always_2d=True)
mus,sr2=sf.read(MUS,dtype='float32',always_2d=True); assert sr==sr2
n=min(len(voice),len(mus)); voice=voice[:n]; mus=mus[:n]
meter=pyln.Meter(sr)
XS=C['X']['start']; i_x=int(XS*sr)
# voice to -16 LUFS (speech part)
vl=meter.integrated_loudness(voice[:i_x]); voice*=10**((-16-vl)/20)
# music: separate gains for under-speech and open sections, smooth 0.8s ramp
ml_u=meter.integrated_loudness(mus[int(1*sr):i_x]); ml_o=meter.integrated_loudness(mus[i_x:])
gu=10**((BED_UNDER-ml_u)/20); go=10**((BED_OPEN-ml_o)/20)
t=np.arange(n)/sr; r=np.clip((t-XS+0.2)/0.8,0,1); gain=gu*(1-r)+go*r
mix=voice+mus*gain[:,None]
# final: overall loudness ~ -14 LUFS, soft limit at -1.5 dBTP
L=meter.integrated_loudness(mix); mix*=10**((-14-L)/20)
lim=10**(-1.5/20); over=np.abs(mix)>lim*0.9
mix=np.where(over,np.sign(mix)*(lim*0.9+np.tanh((np.abs(mix)-lim*0.9)/(lim*0.1))*lim*0.1),mix)
sf.write(OUT,mix,sr,subtype='PCM_16')
print('voice %.1f, bed under %.1f, open %.1f, final %.1f LUFS'%(meter.integrated_loudness(voice[:i_x]),BED_UNDER,BED_OPEN,meter.integrated_loudness(mix)))
