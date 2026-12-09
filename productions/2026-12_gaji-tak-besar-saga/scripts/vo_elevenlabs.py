"""Generate Bang Taf VO per line with ElevenLabs (with character timestamps).
usage: python3 vo_elevenlabs.py list            -> list voices on the account
       python3 vo_elevenlabs.py gen <VOICE_ID>  -> vo/<line>.mp3 + vo/<line>.json
API key: sent as xi-api-key header. In this cloud session the proxy injects it; locally set ELEVENLABS_API_KEY."""
import json, os, sys, base64, urllib.request
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
KEY = os.environ.get('ELEVENLABS_API_KEY', 'proxy-injected')
API = 'https://api.elevenlabs.io/v1'
MODEL = os.environ.get('EL_MODEL', 'eleven_multilingual_v2')
SETTINGS = {"stability": 0.45, "similarity_boost": 0.85, "style": 0.35, "use_speaker_boost": True,
            "speed": float(os.environ.get('EL_SPEED', '1.08'))}
def req(path, body=None):
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                               headers={'xi-api-key': KEY, 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=120))
if sys.argv[1] == 'list':
    for v in req('/voices')['voices']: print(v['voice_id'], '|', v['name'], '|', v.get('category'))
    sys.exit()
voice = sys.argv[2]; S = json.load(open(P + 'script.json'))
lines = [l for s in S['scenes'] for l in s['lines']]
os.makedirs(P + 'vo', exist_ok=True)
for i, l in enumerate(lines):
    if os.path.exists(P + f"vo/{l['id']}.mp3") and '--force' not in sys.argv: continue
    body = {"text": l['text'], "model_id": MODEL, "voice_settings": SETTINGS, "language_code": "ms",
            "previous_text": lines[i - 1]['text'] if i else None, "next_text": lines[i + 1]['text'] if i + 1 < len(lines) else None}
    if MODEL != 'eleven_multilingual_v2': body.pop('language_code')
    d = req(f'/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_192', body)
    open(P + f"vo/{l['id']}.mp3", 'wb').write(base64.b64decode(d['audio_base64']))
    json.dump({'alignment': d['alignment']}, open(P + f"vo/{l['id']}.json", 'w'))
    print('ok', l['id'], l['text'][:50])
