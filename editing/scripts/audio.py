import sys, subprocess; sys.path.insert(0,sys.path[0]); from edl import timeline
tl,T=timeline()
parts=[]; fc=[]; k=0
for c in tl:
    d=c['dur']
    if c['a']:
        a0=c['a'][0]
        fc.append(f"[0:a]atrim=start={a0:.3f}:duration={d:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.015:.4f}:d=0.015[s{k}]")
    else:
        fc.append(f"anullsrc=r=48000:cl=mono,atrim=duration={d:.4f}[s{k}]")
    parts.append(f"[s{k}]"); k+=1
fc.append(''.join(parts)+f"concat=n={k}:v=0:a=1[cat]")
# voice chain: rumble cut, FFT denoise, presence, gentle compression, loudness
fc.append("[cat]highpass=f=85,lowpass=f=12000,afftdn=nr=14:nf=-32:tn=1,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=2.5,"
          "acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=3,aformat=channel_layouts=stereo,asplit=2[voice][sc]")
XS=[c for c in tl if c["name"]=="X"][0]["start"]
fc.append(f"[1:a]atrim=duration={T:.3f},volume='if(lt(t,{XS:.2f}),0.30,0.30+0.55*min(1,(t-{XS:.2f})/0.8))':eval=frame[mus]")
fc.append("[mus][sc]sidechaincompress=threshold=0.03:ratio=8:attack=40:release=450[duck]")
fc.append("[voice][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
cmd=['ffmpeg','-v','error','-y','-i','sdr/1297.mov','-i','music.wav','-filter_complex',';'.join(fc),'-map','[out]','-c:a','pcm_s16le',sys.argv[1]]
subprocess.run(cmd,check=True); print('audio ok',T)
