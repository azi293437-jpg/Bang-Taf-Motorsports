"""Usage (from work folder): python3 transcribe.py 1826 1825 ...   reads wav/IMG_<n>.wav (48k mono), writes stt/<n>.json"""
import sys,json,os,subprocess,wave,numpy as np
from faster_whisper import WhisperModel
os.makedirs('stt',exist_ok=True); os.makedirs('w16',exist_ok=True)
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=4)
P='Temu bual pelanggan Bang Taf Motorsport. TikTok, FYP, loan lulus, scammer, Perodua Axia, Proton Saga, N9, tekan beg biru kat bawah.'
for n in sys.argv[1:]:
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'wav/IMG_{n}.wav','-ar','16000',f'w16/{n}.wav'],check=True)
    w=wave.open(f'w16/{n}.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    s,_=m.transcribe(x,language='ms',word_timestamps=True,condition_on_previous_text=False,initial_prompt=P)
    o=[(k.word.strip(),round(k.start,2),round(k.end,2)) for g in s for k in g.words]; json.dump(o,open(f'stt/{n}.json','w'))
    print(n,' '.join(f'{t}[{a}-{b}]' for t,a,b in o),flush=True)
