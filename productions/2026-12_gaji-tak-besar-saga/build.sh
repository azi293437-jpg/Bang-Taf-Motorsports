#!/usr/bin/env bash
# Full rebuild. Uses the ElevenLabs VO already in vo/ (Altaf ai voice, word timestamps in vo/batch*.json).
# Optional: ./build.sh <ELEVENLABS_VOICE_ID> regenerates VO via the direct API (needs a valid API key).
set -e; cd "$(dirname "$0")"; mkdir -p work out vo; [ -d node_modules ] || npm install --silent
if [ -n "$1" ]; then python3 scripts/vo_elevenlabs.py gen "$1"; fi
if [ -z "$1" ] && ls vo/batch*.json >/dev/null 2>&1; then python3 scripts/vo_words_to_alignment.py; fi
rm -f work/env.json
python3 scripts/make_timing.py
if ls vo/l*.mp3 >/dev/null 2>&1; then python3 scripts/vo_env.py; fi
python3 scripts/make_data.py
(python3 -m http.server 8765 --bind 127.0.0.1 >/dev/null 2>&1 &) ; sleep 1
node scripts/render.js work/video_noaudio.mp4 3 30
python3 scripts/mix.py
python3 scripts/finalize.py && node scripts/cover.js
