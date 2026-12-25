import sys
from faster_whisper import WhisperModel
m=WhisperModel('Systran/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=4)
for f in sys.argv[1:]:
    s,i=m.transcribe(f,language='ms',beam_size=5);print(f,'|',' '.join(x.text.strip() for x in s),flush=True)
