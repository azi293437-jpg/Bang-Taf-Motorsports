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
cut4=round(c(4,'kenalkan')-0.08,2)
# S4: customer meets Bang Taf, then exact-MC3 poster shot (wide), then punch-in
S[4]=[('s4a',0,5.04,cut4),('s4p',0,5.04,None),('s4p',0.9,5.04,SD[4]-cut4-5.04,'punch4')]
a5=round(c(5,'nak')-0.1,2)
# S5: MC3 drive (composited exact car) then family in cabin (bonnet graded to slate blue)
S[5]=[('s5d',0,5.04,a5),('s5b',0,10.04,SD[5]-a5,'grade5')]
k6=round(c(6,'komen')-0.12,2); H6=round(c(6,'jalan')-0.1,2)
# S6: Bang Taf (cropped so old car is out), thumbs-up part of s6b (car hidden), end on exact MC3 hero
S[6]=[('s6a',0,k6,None,'crop6'),('s6b',6.6,8.0,2.0),('s6a',k6,10.04,H6-k6-2.0-2.7,'crop6'),('s6b',8.0,10.04,2.7),('s4p',0.0,5.04,SD[6]-H6,'hero6')]
for i in S:
    tot=sum((p[3] if p[3] else p[2]-p[1]) for p in S[i]); print(i,[(p[0],p[1],round(p[2],2),round(p[3] if p[3] else p[2]-p[1],2),round((p[3] or p[2]-p[1])/(p[2]-p[1]),2)) for p in S[i]],'sum',round(tot,2),'need',round(SD[i],2))
json.dump({'ST':ST,'SD':SD,'TOTAL':TOTAL,'cut4':cut4,'cut3':cut3,'a5':a5,'k6':k6,'H6':H6},open(E+'/timeline.json','w'))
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
        vf=[]; fac=od/srcd
        retime=(f'fps={FPS}' if fac<1.1 else f'framerate=fps={FPS}:interp_start=0:interp_end=255:scene=100')
        if mode=='freeze':   # freeze the tail instead of extreme slow-mo
            vf.append(f'trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},tpad=stop_mode=clone:stop_duration={od-srcd+0.1:.3f}')
        elif abs(od-srcd)>0.02:
            vf.append(f'trim={a}:{b},setpts=(PTS-STARTPTS)*{fac:.5f},{retime}')
        else:
            vf.append(f'trim={a}:{b+0.1},setpts=PTS-STARTPTS,fps={FPS}')
        if clip=='s4c': vf.append('scale=1458:2624:flags=lanczos,crop=1080:1920:20:470')
        elif mode=='punch4': vf.append('scale=1458:2592:flags=lanczos,crop=1080:1920:200:520')
        elif mode=='crop6': vf.append('scale=2160:3888:flags=lanczos,crop=1080:1920:1080:380')
        elif clip in ('s4p','s5d'): vf.append('scale=1080:1920:flags=lanczos')
        else: vf.append('scale=1080:1944:flags=lanczos,crop=1080:1920')
        vf.append('setsar=1,format=yuv420p')
        if j==0: vf.append(f"fade=in:st=0:d={FD}:color={'white' if i==4 else 'black'}")
        if j==len(ps)-1 and i<6: vf.append(f"fade=out:st={od-FD:.3f}:d={FD}:color={'white' if i==3 else 'black'}")
        out=f'{P}/p{i}_{j}.mp4'
        if mode=='grade5':
            fc=f"[0:v]{','.join(vf)},split[x][y];[y]eq=saturation=0.55:brightness=-0.09,colorbalance=rm=0.07:gm=-0.03:bm=-0.03,format=yuva420p[g];[1:v]format=gray,scale=1080:1920[m];[g][m]alphamerge[gm];[x][gm]overlay=format=auto,format=yuv420p[v]"
            subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-loop','1','-i',R+'/gen/mask5.png','-filter_complex',fc,'-map','[v]','-frames:v',str(nf),'-an','-c:v','libx264','-preset','medium','-crf','14','-r',str(FPS),out],check=True)
            lst.append(out); continue
        subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vf',','.join(vf),'-frames:v',str(nf),'-an','-c:v','libx264','-preset','medium','-crf','14','-r',str(FPS),out],check=True)
        lst.append(out)
open(E+'/concat.txt','w').write(''.join(f"file '{x}'\n" for x in lst))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',E+'/concat.txt','-c','copy',E+'/video_raw.mp4'],check=True)
print('raw',subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',E+'/video_raw.mp4']).decode().strip())
