import json,subprocess,os,sys
R='/tmp/claude-0/s/094508706314/scratchpad'; G=R+'/gen'; E=R+'/edit'; P=E+'/pieces'; os.makedirs(P,exist_ok=True)
FPS=30; LEAD=0.15; TAIL=0.20
A=json.load(open(E+'/aligned.json'))
VOD={i:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{E}/vo{i}.wav'])) for i in range(1,7)}
def wt(i,word,nth=1):
    n=0
    for w,s,e in A[str(i)]:
        if w.lower().strip('.,!?')==word.lower():
            n+=1
            if n==nth: return s
    raise KeyError(word)
SF={i:round((VOD[i]+LEAD+TAIL)*FPS) for i in range(1,7)}   # scene frames
SD={i:SF[i]/FPS for i in SF}
ST={};t=0
for i in range(1,7): ST[i]=t; t+=SD[i]
TOTAL=t
print('scene durs',SD,'total',round(TOTAL,2))
# piece = (clip, in, out, outdur)  outdur None => out-in ; speed factor = outdur/(out-in)
def L(x): return x+LEAD
c=lambda i,w,n=1: L(wt(i,w,n))
S={}
S[1]=[('s1a',0,4.7,None)]; S[1].append(('s1b',0,5.04,SD[1]-4.7))
cut2=round(c(2,'sekali')-0.1,2); S[2]=[('s2a',0,min(cut2,5.04),cut2),('s2b',0,min(10.04,SD[2]-cut2),SD[2]-cut2)]
cut3=round(c(3,'duit')-0.1,2); S[3]=[('s3a',0,cut3,None),('s3b',0,5.04,SD[3]-cut3)]
cut4=round(c(4,'kenalkan')-0.08,2); S[4]=[('s4a',0,5.04,cut4),('s4b',0,4.6,None),('s4c',0.2,5.04,SD[4]-cut4-4.6)]
a5=round(c(5,'nak')-0.1,2); b5=round(c(5,'yang',2 if False else 1)-0.1,2)
# 'yang' first occurrence is "kau yang perlukan" -> use 'penting'
b5=round(c(5,'penting')-0.35,2)-a5
S[5]=[('s5a',0,a5,None),('s5b',0,b5,None),('s5a',a5,10.04,None),('s5b',b5,b5+(SD[5]-a5-b5-(10.04-a5)),None)]
k6=round(c(6,'komen')-0.12,2)
S[6]=[('s6a',0,k6,None),('s6b',0,3.0,None),('s6a',k6,10.04,None),('s6b',3.0,10.04,None)]
used=sum((p[3] if p[3] else p[2]-p[1]) for p in S[6]); S[6][-1]=('s6b',3.0,10.04,(10.04-3.0)+(SD[6]-used),'freeze')  # rest = freeze
for i in S:
    tot=sum((p[3] if p[3] else p[2]-p[1]) for p in S[i]); print(i,[(p[0],p[1],round(p[2],2),round(p[3] if p[3] else p[2]-p[1],2)) for p in S[i]],'sum',round(tot,2),'need',round(SD[i],2))
json.dump({'ST':ST,'SD':SD,'TOTAL':TOTAL,'cut4':cut4,'cut3':cut3,'a5':a5,'k6':k6},open(E+'/timeline.json','w'))
if '--plan' in sys.argv: sys.exit()
# ---- render pieces
lst=[]; FD=0.18
for i in range(1,7):
    frames_left=SF[i]; ps=S[i]
    for j,pc in enumerate(ps):
        clip,a,b,od=pc[:4]; mode=pc[4] if len(pc)>4 else ''
        src=f'{G}/vid_{clip}.mp4'; srcd=b-a; od=od if od else srcd
        nf=frames_left if j==len(ps)-1 else round(od*FPS); frames_left-=nf
        od=nf/FPS
        vf=[]
        if mode=='freeze':   # freeze the tail instead of extreme slow-mo
            vf.append(f'trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},tpad=stop_mode=clone:stop_duration={od-srcd+0.1:.3f}')
        elif abs(od-srcd)>0.02:
            vf.append(f'trim={a}:{b},setpts=(PTS-STARTPTS)*{od/srcd:.5f},fps={FPS}')
        else:
            vf.append(f'trim={a}:{b+0.1},setpts=PTS-STARTPTS,fps={FPS}')
        if clip=='s4c': vf.append('scale=1458:2624:flags=lanczos,crop=1080:1920:20:470,setsar=1,format=yuv420p')
        else: vf.append('scale=1080:1944:flags=lanczos,crop=1080:1920,setsar=1,format=yuv420p')
        if j==0: vf.append(f"fade=in:st=0:d={FD}:color={'white' if i==4 else 'black'}")
        if j==len(ps)-1 and i<6: vf.append(f"fade=out:st={od-FD:.3f}:d={FD}:color={'white' if i==3 else 'black'}")
        out=f'{P}/p{i}_{j}.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vf',','.join(vf),'-frames:v',str(nf),'-an','-c:v','libx264','-preset','medium','-crf','14','-r',str(FPS),out],check=True)
        lst.append(out)
open(E+'/concat.txt','w').write(''.join(f"file '{x}'\n" for x in lst))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',E+'/concat.txt','-c','copy',E+'/video_raw.mp4'],check=True)
print('raw',subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',E+'/video_raw.mp4']).decode().strip())
