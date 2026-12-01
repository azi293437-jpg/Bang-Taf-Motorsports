import subprocess, numpy as np
W,H=1080,1920
def read_frames(path, t0, t1, w=W, h=H):
    n=int(round((t1-t0)*30))
    cmd=['ffmpeg','-v','error','-ss',f'{t0:.4f}','-i',path,'-frames:v',str(n),'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-']
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=10**8)
    for i in range(n):
        b=p.stdout.read(w*h*3)
        if len(b)<w*h*3: break
        yield np.frombuffer(b,np.uint8).reshape(h,w,3)
    p.stdout.close(); p.wait()
