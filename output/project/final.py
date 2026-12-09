import subprocess,sys,json
R='/tmp/claude-0/s/094508706314/scratchpad'; E=R+'/edit'
out=sys.argv[1]
T=json.load(open(E+'/timeline.json')); A=json.load(open(E+'/aligned.json'))
TOT=T['TOTAL']; pro=T['ST']['6']+0.15+[s for w,s,e in A['6'] if w.lower().startswith('proton')][0]
LOGO=R+'/ref/logo/logo_cut.png'
WM_W=230; END_W=540; e0=pro-0.3
fc=(f"[0:v]ass={E}/subs.ass:fontsdir=/usr/share/fonts[v0];"
    f"[2:v]format=rgba,scale={WM_W}:-1:flags=lanczos,colorchannelmixer=aa=0.92,fade=in:st=0.4:d=0.5:alpha=1,fade=out:st={e0-0.3:.3f}:d=0.3:alpha=1[wm];"
    f"[3:v]format=rgba,scale={END_W}:-1:flags=lanczos,unsharp=5:5:0.6,fade=in:st={e0:.3f}:d=0.35:alpha=1[lg];"
    f"[v0][wm]overlay=W-w-36:132:enable='lt(t,{e0:.3f})'[v1];"
    f"[v1][lg]overlay=(W-w)/2:48:enable='gte(t,{e0:.3f})',format=yuv420p[v]")
subprocess.run(['ffmpeg','-v','error','-y','-i',E+'/video_raw.mp4','-i',E+'/mix.wav',
 '-loop','1','-framerate','30','-t',f'{TOT:.3f}','-i',LOGO,'-loop','1','-framerate','30','-t',f'{TOT:.3f}','-i',LOGO,
 '-filter_complex',fc,'-map','[v]','-map','1:a',
 '-c:v','libx264','-preset','slow','-crf','20','-maxrate','9M','-bufsize','18M','-profile:v','high','-level','4.1','-pix_fmt','yuv420p','-r','30',
 '-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-shortest',out],check=True)
print(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size','-of','compact',out]).decode())
