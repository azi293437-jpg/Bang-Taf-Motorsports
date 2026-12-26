"""Muzik original (sintesis penuh, 150 BPM, D minor), SFX, dan mix suara."""
import numpy as np, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter, sosfilt, fftconvolve
from edl import *
SR = 48000; FS = SR//FPS; L = N*FS; rng = np.random.default_rng(7)
B_ = SR*2//5; S16 = B_//4
def bp(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], 'band', fs=SR, output='sos')
    elif lo: s = butter(o, lo, 'high', fs=SR, output='sos')
    else: s = butter(o, hi, 'low', fs=SR, output='sos')
    return sosfilt(s, x)
def add(buf, x, i, g=1.):
    i = int(i)
    if i >= len(buf) or i+len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf)-i); buf[i:i+n] += x[:n]*g
tt = lambda d: np.arange(int(d*SR))/SR
nz = lambda d: rng.standard_normal(int(d*SR))
mt = lambda m: 440*2**((m-69)/12)
# --- bunyi ---
def kick(): t = tt(.32); return np.tanh(2.2*np.sin(2*np.pi*(46*t+(150/38)*(1-np.exp(-38*t))))*np.exp(-9*t))+.25*bp(nz(.32), 2500)*np.exp(-300*t)
def clap(): t = tt(.28); e = sum(np.where(t >= d, np.exp(-(t-d)*k), 0) for d, k in ((0, 160), (.011, 160), (.023, 24))); return bp(nz(.28), 900, 6500)*e*.55
def hat(d=.045): t = tt(d*2.2); return bp(nz(d*2.2), 7500)*np.exp(-t/d*2.4)*.35
def bell(m, d=.26):
    t = tt(d); f = mt(m); x = np.sign(np.sin(2*np.pi*f*t))+.75*np.sign(np.sin(2*np.pi*f*1.483*t)); return bp(np.tanh(1.5*x), 500, 5200)*np.exp(-t*13)*.4
def sub(m, d): t = tt(d); f = mt(m); ph = 2*np.pi*(f*t+(f*.5/30)*(1-np.exp(-30*t))); return np.tanh(1.9*np.sin(ph))*np.minimum(1, (d-t)/.03)*np.exp(-t*1.1)*np.minimum(1, t/.003)*.7
def pad(ch, d):
    t = tt(d); x = sum(np.sin(2*np.pi*mt(m)*k*(1+dt)*t+p)/k**1.6 for m in ch for k in (1, 2, 3, 4) for dt, p in ((.0025, 0), (-.0025, 1.3)))
    return bp(x, 160, 1800)*np.minimum(1, t/.12)*np.minimum(1, (d-t)/.15)*.07
def pluck(m, d=.4): t = tt(d); f = mt(m); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-20*t))*np.exp(-t*8)*.22
def whoosh(d=.42, up=False):
    t = tt(d); x = nz(d); e = np.sin(np.pi*(t/d)**(.8 if not up else 2.2))**2; a = bp(x, 300, 1400); b = bp(x, 1500, 7000); m = t/d; return (a*(1-m)+b*m*.8)*e*.55
def boom(d=1.3): t = tt(d); return np.tanh(2*np.sin(2*np.pi*(34*t+(70/9)*(1-np.exp(-9*t))))*np.exp(-3.2*t))+.3*bp(nz(d), 200, 3000)*np.exp(-9*t)
def riser(d): t = tt(d); m = (t/d); x = nz(d); return (bp(x, 500, 2500)*(1-m)+bp(x, 2500, 10000)*m)*m**2.2*.6+.18*np.sin(2*np.pi*np.cumsum(180*2**(m*2.6))/SR)*m**2
def glx(): t = tt(.2); return np.sign(np.sin(2*np.pi*(900+1400*np.floor(t*40) % 5*300)*t))*(np.floor(t*50) % 2)*.16+bp(nz(.2), 3000)*(np.floor(t*70) % 2)*.12
def click(f=1500): t = tt(.06); return np.sin(2*np.pi*f*t)*np.exp(-90*t)*.5
def shut(): x = np.zeros(int(.2*SR)); add(x, bp(nz(.03), 1500)*np.exp(-tt(.03)*150), 0, .9); add(x, bp(nz(.05), 900)*np.exp(-tt(.05)*110), .075*SR, .8); return x
def ding(): t = tt(1.1); return sum(np.where(t >= d, np.sin(2*np.pi*f*(t-d))*np.exp(-5*(t-d)), 0) for f, d in ((1174.7, 0), (1480, .08), (1760, .16), (2349, .24)))*.16
# --- seksyen: (frame mula, drums, hats, bass, bell, pad, pluck) ---
SEC = [(0, 0, .5, .3, 0, .8, 0), (T('h3'), .5, .8, .5, .25, .6, 0), (T('superb'), 0, .4, 0, 0, .8, 0), (T('title'), 1, 1, 1, 1, .5, 0),
 (T('show'), .6, .55, .6, 0, .7, .9), (T('otw'), .6, .6, .6, .2, .6, .8), (T('sampai'), .9, .9, .9, .7, .5, 0), (T('pit'), 1, 1, 1, 1, .4, 0),
 (T('masuk'), .5, .5, .5, 0, .7, .6), (T('masuk')+108, 1, 1, 1, .9, .4, 0), (T('potong'), .7, .7, .7, .25, .5, .4), (T('potong')+128, 1, 1, 1, 1, .4, 0), (T('tips'), .6, .6, .6, .2, .5, .5),
 (T('tut'), 0, .45, .35, 0, .9, 0), (T('ready'), 0, 0, 0, 0, .7, 0), (T('launch')+30, 1.1, 1.1, 1.15, 1, .4, 0), (T('react'), 0, .3, 0, 0, .7, .6), (T('lastlap'), .8, .8, .8, .4, .5, 0),
 (T('rev'), .6, .55, .6, 0, .7, .9), (T('dream'), 0, 0, .25, 0, 1.2, .9), (T('dream')+127, .6, .6, .6, .3, .7, .6), (T('f1'), .5, .5, .5, 0, .8, .7), (T('malam'), 1, 1, 1, .9, .5, 0), (T('second'), .6, .6, .7, .25, .6, .3),
 (T('n1'), 1.05, 1.05, 1.1, 1, .4, 0), (T('cta'), .6, .55, .6, 0, .7, .9), (T('end'), 1, 0, 0, .5, 1, 0), (T('end')+24, 0, 0, 0, 0, 1, 0)]
def env(k):
    e = np.zeros(L, np.float32)
    for i, s in enumerate(SEC): e[s[0]*FS:(SEC[i+1][0] if i+1 < len(SEC) else N)*FS] = s[k]
    n = int(.03*SR); return np.convolve(e, np.ones(n)/n, 'same').astype(np.float32)
def music():
    st = [np.zeros(L, np.float32) for _ in range(6)]; CH = [(50, 57, 62, 65), (46, 58, 62, 65), (43, 55, 58, 62), (45, 57, 61, 64)]
    RT = [38, 34, 31, 33]; K, C_, H1, H2 = kick(), clap(), hat(), hat(.16)
    MEL = [74, 0, 74, 77, 0, 74, 0, 72, 74, 0, 81, 0, 79, 77, 0, 72, 74, 0, 74, 77, 0, 74, 0, 72, 70, 0, 69, 0, 70, 0, 72, 0]
    PL = [62, 69, 65, 74, 69, 65, 72, 69]
    for b in range(L//(4*B_)+1):
        o = b*4*B_; c = (b//2) % 4
        for s in (0, 6, 10) if b % 2 == 0 else (0, 3, 10, 13): add(st[0], K, o+s*S16, .95)
        add(st[0], C_, o+8*S16, 1.0)
        if b % 4 == 3: add(st[0], C_, o+14*S16, .5)
        for s in range(16):
            add(st[1], H1, o+s*S16+(rng.integers(0, 90)), .95 if s % 4 == 2 else .5 if s % 2 == 0 else .28)
            if b % 2 and s in (13, 15): add(st[1], H1, o+s*S16+S16//2, .5)
        add(st[1], H2, o+6*S16, .5)
        for s, d in ((0, .55), (6, .36), (10, .55)): add(st[2], sub(RT[c]+(12 if s == 6 else 0), d), o+s*S16)
        for s in range(16):
            m = MEL[(b % 2)*16+s]
            if m: add(st[3], bell(m-(1 if c == 3 and m == 72 else 0)), o+s*S16, .8)
        if b % 2 == 0: add(st[4], pad(CH[c], 3.35), o)
        for s in range(8): add(st[5], pluck(PL[(s+b) % 8]+(0 if c != 3 else -1 if PL[(s+b) % 8] in (65, 62, 74) else 0)), o+s*2*S16, .8)
    lr = [np.zeros(L), np.zeros(L)]; ir = nz(.9)*np.exp(-tt(.9)*6); ir = bp(ir, 400, 7000); ir /= np.sqrt((ir**2).sum())
    for k, (x, g, pn, wet) in enumerate(zip(st, (.62, .42, .52, .34, .95, .75), (0, .25, 0, -.18, 0, .3), (0, .05, 0, .28, .3, .4))):
        x = x*env(k+1)*g; w = fftconvolve(x, ir)[:L]*wet if wet else 0
        for c in (0, 1): lr[c] += (x+(np.roll(w, 700*c) if wet else 0))*(1+pn*(1 if c else -1))
    return np.stack(lr)
def ex(src, a, d, af):
    r = subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(d),'-i',f'{RAW}/IMG_{src}.MOV','-vn','-af',af,'-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True).stdout
    return np.frombuffer(r, np.float32).copy()
SPF = 'highpass=f=95,afftdn=nr=12:nf=-32,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3400:t=q:w=1.1:g=3,acompressor=threshold=-24dB:ratio=3:attack=6:release=120'
def fade(x, n=360): n = min(n, len(x)//3); w = np.linspace(0, 1, n); x[:n] *= w; x[-n:] *= w[::-1]; return x
def piece(p):
    d = p['n']/FPS; sp = p.get('kind') == 'sp'
    if p.get('freeze') or not p.get('gain'): return None
    x = ex(p['src'], p['a'], d+.01, SPF if sp else 'highpass=f=55')[:p['n']*FS]
    if len(x) < 2000: return None
    y = bp(x, 150, 5000) if sp else x; fr = y[:len(y)//960*960].reshape(-1, 960); e = np.sqrt((fr**2).mean(1)); ref = np.percentile(e, 80 if sp else 60)+1e-5
    x *= min(14 if sp else 6, (.155 if sp else .060*p['gain'])/ref); return p['t'], np.tanh(fade(x)*1.05), sp
def main(out):
    with ThreadPoolExecutor(4) as exr: ps = [q for q in exr.map(piece, V+COV) if q]
    sp, nt = np.zeros(L), np.zeros(L)
    for t, x, s in ps: add(sp if s else nt, x, t*FS)
    M = music(); M /= np.abs(M).max(); M = np.tanh(M*1.5)*.62
    act = np.zeros(N)
    for p in V:
        if p['kind'] == 'sp': act[p['t']:p['t']+p['n']] = 1
    k = np.ones(9)/9; act = np.convolve(act, k, 'same'); duck = 1-.70*np.repeat(act, FS)
    fx = np.zeros(L); TR = [(p['t'], p['tr']) for p in V+COV]
    for f, tr in TR:
        s = f*FS
        if tr in ('whipL', 'whipR'): add(fx, whoosh(.40), s-.20*SR, .62)
        elif tr == 'zoom': add(fx, whoosh(.45, True), s-.33*SR, .62); add(fx, kick(), s, .30)
        elif tr == 'spin': add(fx, whoosh(.6), s-.28*SR, .65)
        elif tr == 'glitch': add(fx, glx(), s-.08*SR, .8)
        elif tr == 'flash': add(fx, boom(.9), s, .38)
        elif tr == 'shutter': add(fx, shut(), s-.02*SR, 1.0); add(fx, boom(.8), s, .4)
        elif tr == 'checker': add(fx, whoosh(.7, True), s-.48*SR, .75); add(fx, boom(1.0), s, .42)
    for n, d in (('title', 1.5), ('pit', 1.2), ('n1', .7)): add(fx, riser(d), T(n)*FS-d*SR, .45)
    add(fx, boom(1.6), T('title')*FS, .7); add(fx, riser(2.2), (T('launch')+30)*FS-2.2*SR, .6); add(fx, boom(1.8), (T('launch')+30)*FS, .95)
    for f in (T('tut', 58), T('st2')+1, T('st3', 28), T('st3', 52), T('launch', 18)): add(fx, click(), f*FS, .7)
    for o in (34, 74, 90): add(fx, click(2100), (T('follow')+o)*FS, .7)
    add(fx, ding(), (T('dream')+22)*FS, .9); add(fx, ding(), (T('launch')+257)*FS, .5); add(fx, boom(2), T('end')*FS, .6)
    quiet = np.ones(L)          # senyap sekejap sebelum launch
    a, b = (T('launch')+20)*FS, (T('launch')+30)*FS; quiet[a:b] = .15
    M = M*duck*quiet; nt = nt*np.repeat(1-.35*act, FS)
    mix = np.stack([M[c]*.72+sp*1.0+nt+fx*.34 for c in (0, 1)]); fo = int(.6*SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
    mix = np.tanh(mix*.95); mix.T.astype(np.float32).tofile(out+'.f32')
    r = subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2','-i',out+'.f32','-af','loudnorm=I=-14:TP=-1.3:LRA=9:print_format=json','-f','null','-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}')+1]); print({k: j[k] for k in ('input_i', 'input_tp', 'input_lra')})
    ln = f"loudnorm=I=-14:TP=-1.3:LRA=9:linear=true:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']},aresample=48000"
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',out+'.f32','-af',ln,out], check=True)
    # nisbah suara:muzik semasa bercakap
    m = np.repeat(act > .9, FS); db = lambda x: 20*np.log10(np.sqrt((x[m]**2).mean())+1e-9); print('speech', round(db(sp), 1), 'music', round(db(M[0]*.72), 1), 'nat', round(db(nt), 1), 'fx', round(db(fx*.34), 1))
if __name__ == '__main__': main(sys.argv[1])
