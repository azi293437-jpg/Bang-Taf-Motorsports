"""Edit decision list: Vlog Rakan Litar Sepang (9:16, 30fps). Beat grid 150 BPM = 12 frames/beat, 48/bar."""
import json, os, wave, numpy as np
W, H, FPS, BEAT, BAR = 1080, 1920, 30, 12, 48
WORK = os.environ.get('VLOG_WORK', '/tmp/claude-0/s/145255797271/scratchpad')
RAW, WAV, TR = f'{WORK}/raw', f'{WORK}/work/wav', f'{WORK}/work/tr_turbo'

FIX = {'lunch':'launch','Gitar':'Litar','FF5':'FL5','mencekam.':'mencengkam','mencekam':'mencengkam','model':'modal',
       'keretik':'kereta','bag':'beg','bantaf':'Bang Taf','Bantaf':'Bang Taf','tas':'track','S70RS':'S70 RS','S70RS.':'S70 RS',
       'S70NA':'S70','-lagi':'lagi','-puluh':'puluh','Tinggallah':'Tinggal lah'}

def load(src):
    w = wave.open(f'{WAV}/IMG_{src}.wav'); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768

def split(src, a, b, drop=15, gap=.22, pre=.06, post=.10):
    """Buang senyap/pause > gap saat dalam [a,b]."""
    x = load(src)[int(a*16000):int(b*16000)]
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/16000); X[(f < 150) | (f > 4500)] = 0; x = np.fft.irfft(X, len(x))
    n = 320; e = 20*np.log10(np.sqrt((x[:len(x)//n*n].reshape(-1, n)**2).mean(1))+1e-6)
    on = e > np.percentile(e, 95)-drop; idx = np.flatnonzero(on)
    if not len(idx): return [(a, b)]
    runs = [[idx[0], idx[0]]]
    for i in idx[1:]:
        if (i-runs[-1][1])*.02 > gap: runs.append([i, i])
        else: runs[-1][1] = i
    runs = [r for r in runs if (r[1]-r[0])*.02 > .06]
    out = [(max(a, a+r[0]*.02-pre), min(b, a+(r[1]+1)*.02+post)) for r in runs]
    m = [out[0]]
    for s, t in out[1:]:
        if s-m[-1][1] < .12: m[-1] = (m[-1][0], t)
        else: m.append((s, t))
    return m

def words(src, a, b):
    r = []
    for s in json.load(open(f'{TR}/IMG_{src}.json')):
        if 'menonton' in s['t']: continue
        brk = True
        for w0, w1, w, p in s['w']:
            if a <= (w0+w1)/2 <= b: r.append([w0, w1, w.strip(), brk])
            brk = w.strip()[-1] in ',.?'
    return r

V, COV, NAME = [], [], {}      # main video pieces, covers, name->index
def P(src, a, b, speed=1., kind='nat', gain=1., tr=None, z=(1., 1.), name=None, frames=None, freeze=False, **k):
    n = frames or max(1, round((b-a)/speed*FPS))
    if name: NAME[name] = len(V)
    V.append(dict(src=src, a=a, b=b, speed=speed, kind=kind, gain=gain, tr=tr, z=z, n=n, freeze=freeze, name=name, **k))
GRP = []
def SP(src, a, b, tr=None, name=None, cut=True, z0=1.0, drop=15, **k):
    GRP.append((a, b)); k['grp'] = len(GRP)-1
    for i, (s, t) in enumerate(split(src, a, b, drop) if cut else [(a, b)]):
        zz = z0 if i % 2 == 0 else z0+.13       # punch-in setiap jump cut
        P(src, s, t, kind='sp', tr=tr if i == 0 else None, name=name if i == 0 else None, z=(zz, zz+.035), **k)
def total(): return sum(p['n'] for p in V)
def E(src, a, b, n, name, tr, **k): P(src, a, b, kind='sp', tr=tr, frames=n, name=name, cap=[], **k)     # momen emosi atas track (suara asal, tiada caption)
def fill(src, a, speed=1., q=BEAT, tr=None, lo=16, **k):
    """Isi dengan b-roll supaya bab seterusnya jatuh tepat atas beat."""
    r = -total() % q
    while r < lo: r += q
    P(src, a, a+r/FPS*speed, speed, tr=tr, frames=r, **k)
def C(name, off, frames, src, ss, speed=1., tr=None, z=(1., 1.06), gain=.25, **k): COV.append(dict(k, name=name, off=off, n=frames, src=src, a=ss, speed=speed, tr=tr, z=z, gain=gain))

# ---------- HOOK ----------
P(1874, 16.3, 18.7, 2, tr=None, frames=36, name='hook', gain=.6)
P(1892, 4.35, 5.15, tr='whipL', frames=24, name='h2', z=(1.15, 1.3), gain=1.2)
P(1905, 13.4, 14.6, tr='zoom', frames=36, z=(1.25, 1.5), cy=.62, name='h3', gain=1.3)
P(1926, 97.3, 98.1, tr='whipR', frames=24, name='h4', gain=1.2)
P(1923, 3.3, 4.1, tr='glitch', frames=24, gain=1.2)
P(1907, 40.95, 42.55, kind='sp', tr='zoom', frames=48, z=(1.1, 1.2), name='superb')
P(1887, 5.0, 8.2, tr='flash', frames=96, z=(1.0, 1.12), name='title')
# ---------- 1 SHOWROOM ----------
SP(1869, 0.0, 7.28, tr='checker', name='show')
SP(1869, 7.55, 11.86, name='show2')
SP(1869, 13.15, 14.55, name='rs')
SP(1869, 14.88, 17.66, name='stay', z0=1.08); fill(1870, 5.6, 1.1, tr='whipL', gain=.1)
C('rs', -30, 72, 1870, 3.3, 1.1, 'whipL', gain=.1)
# ---------- 2 JALAN ----------
SP(1871, 0.84, 5.3, tr='whipL', name='otw', cut=False)
SP(1871, 6.1, 7.52, cut=False, z0=1.1, name='kawan')
fill(1872, 3.3, 1, tr='whipR', gain=.5)
P(1874, 8.2, 10.6, 1.5, tr='zoom', frames=48, name='sampai', gain=.4)
P(1874, 15.8, 18.4, 1.3, frames=60, gain=.4)
P(1877, 4.2, 6.2, 1.2, tr='flash', frames=48, gain=.3)
fill(1876, 1.0, 1.2, BAR, tr='spin', lo=40, gain=.4)
# ---------- 3 PIT LANE ----------
P(1883, .15, 2.55, tr='checker', frames=72, name='pit')
P(1883, 2.6, 4.4, 1.2, tr='whipL', frames=48, gain=.5, name='pan1')
P(1887, 11.8, 13.5, 1.2, tr='whipR', frames=42, gain=.8, name='fl5')
P(1887, 15.6, 17.3, 1.2, tr='zoom', frames=42, gain=.8, name='fl5r')
P(1885, 4.0, 5.6, 1.1, tr='spin', frames=42, gain=.6, name='mx5')
P(1882, 12.6, 14.4, 1.2, tr='glitch', frames=42, gain=.6)
# ---------- 4 MASUK TRACK ----------
SP(1888, 0.98, 4.0, tr='checker', name='masuk', cut=False)
fill(1891, 3.6, 1.2, tr='zoom', gain=.5, lo=30)
P(1891, 57.6, 59.6, 1, tr='whipL', frames=54, gain=1.2)
E(1893, 9.05, 10.85, 54, 'wooo', 'whipR', z=(1.0, 1.12))
SP(1893, 13.8, 18.05, name='potong', cut=False, tr='zoom')
E(1892, 2.9, 6.3, 102, 'emo1', 'spin', z=(1.0, 1.2), cy=.55)
P(1894, 6.6, 8.6, 1, tr='zoom', frames=48, gain=.9)
E(1901, 19.4, 21.2, 54, 'woohoo', 'glitch', z=(1.05, 1.25), cx=.6)
E(1903, 97.75, 100.15, 72, 'pala', 'flash', z=(1.2, 1.45), cx=.95, cy=.3)
SP(1903, 30.65, 34.95, name='tips', cut=False)
C('tips', 0, 50, 1893, 5.6, 1, 'whipL', z=(1.2, 1.3), gain=0, cy=.38)
fill(1901, .2, 1, BAR, tr='zoom', gain=.6, lo=36, z=(1.1, 1.25), cx=.95, cy=.35)
# ---------- 5 LAUNCH MODE ----------
SP(1905, 1.8, 5.02, tr='checker', name='tut', cut=False)
SP(1905, 5.12, 6.15, name='st2', cut=False, z0=1.12)
SP(1905, 6.98, 9.55, name='st3', cut=False)
P(1905, 9.55, 10.95, name='ready', z=(1.0, 1.35), cy=.6, kind='sp')
P(1905, 10.95, 15.0, name='launch', z=(1.35, 1.5), cy=.62, gain=1.7, tr='flash')
P(1905, 15.0, 18.0, 1, name='l2', z=(1.5, 1.6), cy=.62, gain=1.5)
P(1905, 18.0, 19.95, name='l3', z=(1.6, 1.9), cy=.62, gain=1.6)
P(1905, 25.2, 26.9, name='v139', z=(1.25, 1.4), cy=.6, gain=1.5, tr='zoom')
E(1905, 33.45, 36.95, 105, 'react', 'whipL', z=(1.05, 1.25), cx=.9, cy=.4)
E(1905, 38.35, 40.0, 50, 'grin', 'zoom', z=(1.35, 1.65), cx=.95, cy=.3)
P(1905, 40.55, 42.65, kind='sp', name='baik', z=(1.1, 1.2), tr=None, cx=.8, cy=.45)
P(1905, 46.2, 48.8, kind='sp', name='baki', z=(1.0, 1.1), tr='whipR')
E(1899, 3.9, 5.7, 54, 'gelak', 'glitch', z=(1.25, 1.5), cx=.95, cy=.35)
P(1904, 1.05, 3.1, kind='sp', name='lastlap', z=(1.05, 1.15), tr='flash', cx=.8)
fill(1902, 28.4, 1, BAR, tr='whipL', gain=1, lo=30)
# ---------- 6 REVIEW ----------
SP(1907, 35.45, 38.6, tr='checker', name='rev')
SP(1907, 49.62, 55.86, name='puas')
SP(1907, 55.86, 57.7, name='corner', z0=1.1)
SP(1907, 60.2, 66.75, name='shoot')
SP(1907, 69.42, 74.1, name='cruise', z0=1.08)
SP(1906, 10.58, 14.92, tr='flash', name='dream')
fill(1908, 28.6, 1.2, tr='whipL', gain=.1, lo=30)
C('puas', 40, 54, 1908, 1.2, 1.1, 'whipL', gain=0)
# b-roll corner sebenar ikut ayat: masuk corner / keluar corner / shoot corner
C('corner', 0, 55, 1891, 43.9, 1, 'whipR', z=(1.15, 1.25), gain=.3, cy=.42)
C('shoot', 0, 70, 1891, 55.3, 1, 'whipL', gain=0)
C('shoot', 70, 67, 1900, 54.2, 1, 'zoom', z=(1.4, 1.5), gain=.3, cx=.45, cy=.38)
C('cruise', 14, 60, 1908, 22.2, 1.3, 'whipL', gain=0)
C('cruise', 74, 42, 1908, 27.0, 1.3, None, gain=0)
# ---------- 7 F1 + MALAM ----------
SP(1910, 1.7, 9.2, tr='checker', name='f1')
fill(1910, 14.2, 1, tr='whipR', gain=.4, lo=30)
P(1915, .1, 1.7, tr='flash', frames=48, name='malam')
SP(1916, 0.78, 4.32, name='second', tr='whipL')
SP(1916, 7.72, 9.52, name='fl5n', z0=1.08)
fill(1925, .7, 1, tr='flash', gain=.8, lo=24)
P(1920, .1, 1.7, tr='whipR', frames=36, gain=.8, name='n1')
P(1925, 7.2, 9.0, 1.1, tr='zoom', frames=48, gain=.8)
P(1927, .1, 1.7, tr='spin', frames=48, gain=.7, name='sim')
fill(1926, 96.4, 1, BAR, tr='zoom', gain=1.3, lo=40)
# ---------- OUTRO ----------
SP(1907, 78.75, 86.55, tr='checker', name='cta')
SP(1907, 86.55, 92.08, name='deal', z0=1.1)
SP(1907, 30.72, 34.7, name='follow', tr='zoom')

P(1928, .05, 1.95, .45, tr='flash', frames=120, name='end', gain=.3)

t = 0
for p in V: p['t'] = t; t += p['n']
N = t
T = lambda name, off=0: V[NAME[name]]['t']+off
for c in COV: c['t'] = T(c['name'], c['off'])

DROP = {'eh','isi','ok','okay','betul','haa'}
def captions():
    """[(f0,f1,[(f0,f1,word)...])] - masa perkataan dipetakan melalui jump cut."""
    groups = {}
    for i, p in enumerate(V):
        if p['kind'] == 'sp' and p.get('cap') != []: groups.setdefault(p.get('grp', f'p{i}'), []).append(p)
    out = []
    for g, ps in groups.items():
        a, b = GRP[g] if isinstance(g, int) else (ps[0]['a'], ps[0]['b'])
        def f(t):
            for p in ps:
                if t <= p['b']: return p['t']+max(0, t-p['a'])*FPS
            return ps[-1]['t']+ps[-1]['n']
        ws = []
        for w0, w1, w, bk in words(ps[0]['src'], a, b):
            w = w.strip(',.?'); w = FIX.get(w, w)
            if w.lower() in DROP or (ps[0]['src'] == 1903 and w in ('Dia', 'Di')) or (ps[0]['src'] == 1907 and w == 'di'): continue
            if w == 'ring' and ws: ws[-1][2] = 'cornering'; ws[-1][1] = f(w1); continue
            if w in ('lagi', 'puluh') and ws and ws[-1][2].lower() == w and '-' not in ws[-1][2]: ws[-1][2] += '-'+w; ws[-1][1] = f(w1); continue
            ws.append([f(w0), f(w1), w[0].upper()+w[1:] if w == 'sepang' else w, bk])
        end = ps[-1]['t']+ps[-1]['n']
        for i in range(len(ws)-1, -1, -1):      # min 5 frame setiap perkataan
            nxt = ws[i+1][0] if i+1 < len(ws) else end
            ws[i][1] = min(ws[i][1], nxt); ws[i][0] = min(ws[i][0], ws[i][1]-5)
        c = []
        for w in ws:
            if c and (len(' '.join(q[2] for q in c)+' '+w[2]) > 17 or len(c) >= 4 or w[3] or w[0]-c[-1][1] > 14): out.append(c); c = []
            c.append(w)
        if c: c[-1][1] = min(end, c[-1][1]+6); out.append(c)
    r = sorted([[c[0][0], c[-1][1], c] for c in out], key=lambda q: q[0])
    for x, y in zip(r, r[1:]):
        if 0 < y[0]-x[1] < 10: x[1] = y[0]
        x[1] = min(x[1], y[0])
    return r

if __name__ == '__main__':
    print('total', N, N/FPS)
    for p in V: print(f"{p['t']:5d} {p['t']/30:6.1f}s n={p['n']:3d} {p['src']} {p['a']:.2f}-{p['b']:.2f} x{p['speed']} {p['kind']} {p['tr'] or ''} {p['name'] or ''}")
    print(' | '.join(f'{a/30:.1f} '+' '.join(w[2] for w in g) for a, b, g in captions()))
