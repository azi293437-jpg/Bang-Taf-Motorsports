# Builds caption words + event timeline from the edited-audio transcript
import json, re
ROOT = '/tmp/claude-0/s/876099857218/scratchpad'
_d = json.load(open(f'{ROOT}/work/cut_transcript.json'))
RAW = [dict(w=w['w'].strip(), s=w['s'], e=w['e']) for s in _d for w in s['words']]

# ---- corrections / merges so subtitles match the actual speech with proper spelling
def build_words():
    out = []
    i = 0
    while i < len(RAW):
        w = dict(RAW[i])
        nxt = RAW[i + 1] if i + 1 < len(RAW) else None
        if nxt and nxt['w'].startswith(',') and w['w'].isdigit():
            w['w'] = w['w'] + nxt['w']; w['e'] = nxt['e']; i += 1
        elif nxt and nxt['w'].startswith('-distance'):
            w['w'] = 'long-distance' + nxt['w'][len('-distance'):]; w['e'] = nxt['e']; i += 1
        elif w['w'] == '10' and nxt and nxt['w'].startswith('-30'):
            mid = (w['s'] + nxt['e']) / 2
            out.append(dict(w='10 km,', s=w['s'], e=mid))
            w = dict(w='30 km', s=mid, e=nxt['e']); i += 1
        out.append(w)
        i += 1
    fix = {'Okay,': 'OK,', 'Okey,': 'OK,', 'Okey': 'OK', 'Okay': 'OK', 'pasar': 'pasaran', 'charge': 'cas', 'dibeli': 'diberi', 'Bantaf': 'Bang Taf', 'Sampai': 'sampai', 'session': 'stesen', 'distance': 'distance', 'follow': 'follow,'}
    for w in out:
        w['w'] = fix.get(w['w'], w['w'])
    # tighten word ends (whisper ends can run into next word)
    for a, b in zip(out, out[1:]):
        a['e'] = min(a['e'], b['s'])
    return out

WORDS = build_words()

def _refine():
    import numpy as np, subprocess
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/audio/voice16k.wav', '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    n = len(x) // 160
    db = 20 * np.log10(np.sqrt(np.mean(x[:n * 160].reshape(n, 160) ** 2, 1)) + 1e-9)
    thr = np.percentile(db, 10) + 0.3 * (np.percentile(db, 95) - np.percentile(db, 10))
    for w in WORDS:
        i = int(w['s'] * 100); lim = int((w['e'] - 0.08) * 100)
        while i < lim and i < n and db[i] < thr:
            i += 1
        w['s'] = max(w['s'], i / 100 - 0.04)

_refine()


def T(word, after=0.0, which='s'):
    """time of first word whose text (lowercase, punctuation stripped) startswith `word` at/after `after`"""
    key = word.lower()
    for w in WORDS:
        if w['s'] + 1e-6 >= after and re.sub(r'[^\w,\-]', '', w['w'].lower()).startswith(key):
            return w[which]
    raise KeyError(word)


END_SPEECH = WORDS[-1]['e']

KEYWORDS_EV = {'ev', 'elektrik', 'charging', 'station', 'pengecas', 'cas'}
KEYWORDS_PET = {'petrol', 'minyak', 'stesen', 'pump'}
KEYWORDS_Y = {'long', 'distance', 'berbaloi', 'jimat', 'murah', 'betul', 'fakta', 'menarik', 'november', '2026', '3,798', '61,000', 'berkembang',
              'utama', 'rumah', 'apartmen', 'awam', 'berbeza', 'parking', 'sendiri', 'bandar', 'pertimbangkan', 'jauh',
              'fleksibiliti', 'trend', 'kemampuan', 'kehidupan', 'komen', 'follow', 'like', 'share', 'kesimpulannya',
              'long-distance', '10', '30', 'semula', 'berubah', 'betul'}


def word_color(txt):
    k = re.sub(r'[^\w,\-]', '', txt.lower()).strip(',')
    if k in KEYWORDS_EV: return 'ev'
    if k in KEYWORDS_PET: return 'pet'
    if k in KEYWORDS_Y or k.split(' ')[0] in KEYWORDS_Y: return 'y'
    return None


def chunks(max_words=3, max_chars=18):
    out = []; cur = []
    for w in WORDS:
        brk = False
        if cur:
            prev = cur[-1]
            if prev['w'][-1] in ',.?!': brk = True
            elif w['s'] - prev['e'] > 0.35: brk = True
            elif len(cur) >= max_words: brk = True
            elif len(' '.join(x['w'] for x in cur + [w])) > max_chars: brk = True
        if brk:
            out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        s = c[0]['s']; e = c[-1]['e'] + 0.25
        if i + 1 < len(out): e = min(e, out[i + 1][0]['s'])
        res.append(dict(s=s, e=e, words=c))
    return res


CHUNKS = chunks()

if __name__ == '__main__':
    for c in CHUNKS:
        print(f"{c['s']:6.2f}-{c['e']:6.2f}  " + ' '.join(w['w'] for w in c['words']))
