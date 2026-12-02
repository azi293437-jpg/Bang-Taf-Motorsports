# Build music bed from the Bang Taf song: instrumental stem under the interview,
# vocals gated in only for the "Lulus ke lulus, konfomer lulus" tagline at the CTA.
import sys, wave, numpy as np
sys.path.insert(0,sys.path[0]); from edl import timeline
tl,T=timeline(); C={c['name']:c for c in tl}
def load(f):
    w=wave.open(f); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32).reshape(-1,w.getnchannels())/32768; return a,sr
inst,sr=load('sep/inst.wav'); voc,_=load('sep/voc.wav')
LULUS=65.85                      # sung "Lulus ke lulus" onset in the song
OFF=LULUS-(C['CTA']['start']+0.15)  # song time = out time + OFF
n=int(T*sr); i0=int(OFF*sr)
bed=inst[i0:i0+n].copy(); v=voc[i0:i0+n].copy()
t=np.arange(n)/sr+OFF
g=np.clip((t-65.78)/0.04,0,1)*np.clip((69.50-t)/0.30,0,1)
mix=bed+v*g[:,None]
fi=int(0.4*sr); fo=int(1.8*sr)
mix[:fi]*=np.linspace(0,1,fi)[:,None]; mix[-fo:]*=np.linspace(1,0,fo)[:,None]
mix=np.clip(mix,-1,1)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
print('song offset %.2f s, vocals in at out %.2f'%(OFF,65.70-OFF))
