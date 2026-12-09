import subprocess,sys
E='/tmp/claude-0/s/094508706314/scratchpad/edit'
out=sys.argv[1]
subprocess.run(['ffmpeg','-v','error','-y','-i',E+'/video_raw.mp4','-i',E+'/mix.wav',
 '-vf',f"ass={E}/subs.ass:fontsdir=/usr/share/fonts",'-map','0:v','-map','1:a',
 '-c:v','libx264','-preset','slow','-crf','20','-maxrate','9M','-bufsize','18M','-profile:v','high','-level','4.1','-pix_fmt','yuv420p','-r','30',
 '-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-shortest',out],check=True)
print(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size,bit_rate:stream=width,height,codec_name','-of','compact',out]).decode())
