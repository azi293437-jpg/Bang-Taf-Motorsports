# Lines -> voice.wav, one per scene, placed at the scene starts in stage.html
import re,json,subprocess,numpy as np,wave,sys
V=sys.argv[1];L=json.loads(re.search(r'const LEN=(\[[^\]]+\])',open('stage.html').read())[1]);T=[0]
for l in L:T.append(T[-1]+l)
F=[('v_0_1',.92),('v_1_1',.97),('vox_lelaki_2',1),('v_3_21',1),('v_4_21',1),('v_5_22',.97),('v_6_21',1),('v_7_1',.92),('v_8_1',.97)]
R=48000;o=np.zeros(int(R*T[-1]))
for i,(f,k) in enumerate(F):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'{V}/{f}.wav','-af',f'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,atempo={k},highpass=f=70,loudnorm=I=-17:TP=-2,afade=t=in:d=0.01','-ar',str(R),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(b,'<f4');a=T[i]+(.3 if i in(0,8) else .15);e=a+len(x)/R;print(i,f,f'{a:.2f}-{e:.2f}','babak tamat',T[i+1],'OK' if e<=T[i+1]+.01 else 'LEBIH')
    p=int(a*R);n=min(len(x),len(o)-p);o[p:p+n]+=x[:n]
w=wave.open('voice.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes())
