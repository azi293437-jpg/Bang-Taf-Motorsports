#!/bin/bash
# ./build.sh output.mp4  - ekstrak, matte, audio, render selari, gabung
set -e; cd "$(dirname "$0")"; export VLOG_WORK=${VLOG_WORK:-/tmp/claude-0/s/145255797271/scratchpad}; W=$VLOG_WORK/work
python3 extract.py; python3 matte.py >/dev/null; N=$(python3 -c "import edl;print(edl.N)"); C=${CHUNKS:-4}
rm -f $W/part*.mp4 $W/parts.txt; P=()
for i in $(seq 0 $((C-1))); do python3 render.py $((N*i/C)) $((N*(i+1)/C)) $W/part$i.mp4 2>$W/r$i.log & P+=($!); echo "file '$W/part$i.mp4'" >> $W/parts.txt; done
for p in "${P[@]}"; do wait $p; done
python3 audio.py $W/mix.wav
ffmpeg -v error -y -f concat -safe 0 -i $W/parts.txt -i $W/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest "$1"
echo DONE; ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$1"
