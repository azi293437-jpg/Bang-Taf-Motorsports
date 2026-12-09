#!/usr/bin/env bash
# Full rebuild. With VO:  ./build.sh <ELEVENLABS_VOICE_ID>     Without VO: ./build.sh
set -e; cd "$(dirname "$0")"; mkdir -p work out vo; [ -d node_modules ] || npm install --silent
if [ -n "$1" ]; then python3 scripts/vo_elevenlabs.py gen "$1"; fi
rm -f work/env.json
python3 scripts/make_timing.py && python3 scripts/make_data.py
(python3 -m http.server 8765 --bind 127.0.0.1 >/dev/null 2>&1 &) ; sleep 1
node scripts/render.js work/video_noaudio.mp4 3 30
python3 scripts/mix.py
if [ -f work/env.json ]; then python3 scripts/make_data.py && node scripts/render.js work/video_noaudio.mp4 3 30; fi
python3 scripts/finalize.py && node scripts/cover.js
