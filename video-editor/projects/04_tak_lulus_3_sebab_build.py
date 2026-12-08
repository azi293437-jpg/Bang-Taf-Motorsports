# Video #4 "Gaji besar tapi loan tak lulus - 3 sebab": edit ringkas (potong gap/senyap + logo). Rakaman iPhone HLG HDR -> tonemap SDR dulu ke work/sdr.mov.
import subprocess, sys
S='/tmp/claude-0/-home-user-Bang-Taf-Motorsports/619c0039-4ce9-50de-9a5d-c5c55d098b46/scratchpad/p4'
# speech region and energy silences (<-31dB, >=0.18s) between speech
START, END = 0.78, 14.91
GAPS = [(4.08,4.53),(5.65,5.99),(7.41,7.98),(9.08,9.78),(10.18,10.74),(13.58,14.20)]
TAIL, HEAD = 0.12, 0.08
segs=[]; s=START
for a,b in GAPS:
    segs.append((s, a+TAIL)); s=b-HEAD
segs.append((s, END))
print(segs, 'dur', sum(b-a for a,b in segs))
TM="zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
fc=[]; n=len(segs)
for i,(a,b) in enumerate(segs):
    z = 1.0 if i%2==0 else 1.08
    crop = '' if z==1.0 else f",crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*0.35,scale=1080:1920:flags=lanczos"
    fc.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS{crop},setsar=1[v{i}]")
    d=b-a
    fc.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.015:.3f}:d=0.015[a{i}]")
fc.append(''.join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[vc][ac]")
fc.append("[vc]eq=contrast=1.05:saturation=1.10,unsharp=5:5:0.3:5:5:0[vg]")
LW=230; LX=1080-42-190-20; LY=205-20
fc.append("[1:v]format=rgba,fade=t=in:st=0.45:d=0.5:alpha=1[lg]")
fc.append(f"[vg][lg]overlay=x='{LX}+70*max(0,1-max(0,(t-0.45)/0.5))^2':y={LY}:shortest=1:eval=frame,format=yuv420p[vo]")
fc.append("[ac]highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]")
cmd=['ffmpeg','-v','error','-y','-i',f'{S}/work/sdr.mov','-loop','1','-i',f'{S}/work/logo_wm.png','-filter_complex',';'.join(fc),
     '-map','[vo]','-map','[ao]','-c:v','libx264','-preset','slow','-crf','19','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
     '-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]]
subprocess.run(cmd,check=True)
