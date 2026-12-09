import json,subprocess
R='/tmp/claude-0/s/094508706314/scratchpad'; G=R+'/gen'; E=R+'/edit'
T=json.load(open(E+'/timeline.json')); ST={int(k):v for k,v in T['ST'].items()}; TOT=T['TOTAL']; LEAD=0.15
ms=lambda t:int(round(t*1000))
inp=[]; f=[]
def add(p): inp.extend(['-i',p]); return len(inp)//2-1
vo=[add(f'{E}/vo{i}.wav') for i in range(1,7)]
mA=add(G+'/music_a.mp3'); mB=add(G+'/music_b.mp3')
eng=add(G+'/sfx_engine.mp3'); wsh=add(G+'/sfx_workshop.mp3'); rain=add(G+'/sfx_rain.mp3'); who=add(G+'/sfx_whoosh.mp3'); drv=add(G+'/sfx_driveby.mp3'); who2=add(G+'/sfx_whoosh.mp3')
fmt='aformat=sample_rates=48000:channel_layouts=stereo'
for k,i in enumerate(vo,1):
    f.append(f'[{i}:a]{fmt},adelay={ms(ST[k]+LEAD)}:all=1[v{k}]')
f.append(''.join(f'[v{k}]' for k in range(1,7))+f'amix=inputs=6:normalize=0:duration=longest,apad=whole_dur={TOT:.3f},atrim=0:{TOT:.3f}[vo]')
f.append('[vo]asplit=2[vomix][vokey]')
s4=ST[4]; bstart=max(s4+2.0,TOT-50.04+0.0)
f.append(f'[{mA}:a]{fmt},volume=0.9,afade=t=in:d=0.8,afade=t=out:st={s4-0.3:.3f}:d=3.0,atrim=0:{s4+2.8:.3f}[ma]')
f.append(f'[{mB}:a]{fmt},volume=0.55,afade=t=in:d=0.6,afade=t=out:st={TOT-bstart-1.2:.3f}:d=1.2,adelay={ms(bstart)}:all=1[mb]')
f.append(f'[ma][mb]amix=inputs=2:normalize=0:duration=longest,apad=whole_dur={TOT:.3f},atrim=0:{TOT:.3f}[mus]')
f.append('[mus][vokey]sidechaincompress=threshold=0.05:ratio=3.5:attack=25:release=450:makeup=1[musd]')
f.append(f'[{eng}:a]{fmt},volume=0.9,afade=t=out:st=3.8:d=1.2,adelay={ms(0.25)}:all=1[s_eng]')
f.append(f'[{wsh}:a]{fmt},atrim=0:{T["SD"]["2"]:.3f},volume=0.35,afade=t=in:d=0.4,afade=t=out:st={T["SD"]["2"]-0.8:.3f}:d=0.8,adelay={ms(ST[2])}:all=1[s_wsh]')
c3=T['cut3']; d3=T['SD']['3']
f.append(f"[{rain}:a]{fmt},atrim=0:{d3:.3f},volume='if(lt(t,{c3:.3f}),0.75,0.28)':eval=frame,afade=t=in:d=0.3,afade=t=out:st={d3-0.6:.3f}:d=0.6,adelay={ms(ST[3])}:all=1[s_rain]")
f.append(f'[{who}:a]{fmt},volume=0.9,adelay={ms(ST[4]+T["cut4"]-0.9)}:all=1[s_who]')
f.append(f'[{who2}:a]{fmt},volume=0.55,adelay={ms(ST[6]+T["H6"]-0.85)}:all=1[s_who2]')
a5=T['a5']
f.append(f'[{drv}:a]{fmt},atrim=0:{a5+0.3:.3f},volume=0.4,afade=t=in:d=0.6,afade=t=out:st={a5-0.6:.3f}:d=0.9,adelay={ms(ST[5])}:all=1[s_drv]')
f.append('[s_eng][s_wsh][s_rain][s_who][s_drv][s_who2]amix=inputs=6:normalize=0:duration=longest[sfx]')
f.append(f'[vomix][musd][sfx]amix=inputs=3:normalize=0:duration=first,atrim=0:{TOT:.3f},loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.89,aresample=48000[out]')
cmd=['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(f),'-map','[out]','-c:a','pcm_s16le',E+'/mix.wav']
subprocess.run(cmd,check=True)
print(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',E+'/mix.wav']).decode())
