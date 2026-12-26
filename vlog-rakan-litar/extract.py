"""Potong klip, HLG->SDR, 30fps CFR, 1080x1920 ke klip perantaraan."""
import subprocess, hashlib, os, sys
from concurrent.futures import ThreadPoolExecutor
from edl import *
OUT = f'{WORK}/work/clips'; os.makedirs(OUT, exist_ok=True)
F60 = {1885,1888,1889,1897,1907,1908,1910,1916,1923,1924,1925,1926}
TM = ('zscale=t=linear:npl=400,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.5:desat=0,'
      'zscale=t=bt709:m=bt709:r=tv,eq=contrast=1.05:saturation=0.94:gamma=1.02,format=yuv420p')
def path(c): return f"{OUT}/{hashlib.md5(repr((c['src'],round(c['a'],3),c['speed'],c['n'],c.get('freeze'),TM)).encode()).hexdigest()[:12]}.mp4"
def one(c):
    o = path(c)
    if os.path.exists(o): return
    fr = 60 if c['src'] in F60 else 30; k = min(12, round(fr*c['speed']/30))
    vf = f"setpts=(PTS-STARTPTS)/{c['speed']}," + (f'format=yuv420p10le,tmix=frames={k},format=yuv420p10le,setparams=range=tv:color_primaries=bt2020:color_trc=arib-std-b67:colorspace=bt2020nc,' if k > 1 and c['speed'] > 1 else '') + f"fps=30,{TM},tpad=stop_mode=clone:stop=-1"
    n = 1 if c.get('freeze') else c['n']+1
    r = subprocess.run(['ffmpeg','-v','error','-y','-ss',str(c['a']),'-t',str(c['n']/30*c['speed']+.3),'-i',f"{RAW}/IMG_{c['src']}.MOV",'-an','-vf',vf,
        '-frames:v',str(n),'-c:v','libx264','-crf','13','-preset','veryfast','-g','15','-threads','2',o+'.tmp.mp4'], capture_output=True, text=True)
    if r.returncode: print(c['src'], c['a'], r.stderr[:200]); return
    os.rename(o+'.tmp.mp4', o)
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, V+COV))
    print('ok', sum(os.path.exists(path(c)) for c in V+COV), '/', len(V+COV))
