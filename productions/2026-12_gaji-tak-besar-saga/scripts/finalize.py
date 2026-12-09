import json, subprocess, os, re
import os; P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; O=P+'out/'; os.makedirs(O,exist_ok=True)
T=json.load(open(P+'timing.json'))
NAME='BangTaf_GajiTakBesar_ProtonSaga'
# SRT
def ts(x): h=int(x//3600);m=int(x%3600//60);s=x%60;return f"{h:02}:{m:02}:{int(s):02},{int(round((s-int(s))*1000)):03}"
with open(O+NAME+'.srt','w') as f:
    for i,c in enumerate(T['captions'],1):
        f.write(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n"+"\n".join(re.sub(r'[\[\]]','',l) for l in c['lines'])+"\n\n")
# mux + loudness normalise to -14 LUFS (TikTok/Reels)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',P+'work/video_noaudio.mp4','-i',P+'work/mix.wav','-map','0:v','-map','1:a',
  '-af','loudnorm=I=-14:TP=-1.5:LRA=11','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-shortest','-movflags','+faststart',O+NAME+'.mp4'],check=True)
print('final',O+NAME+'.mp4')
