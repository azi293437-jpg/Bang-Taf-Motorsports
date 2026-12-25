#!/bin/bash
# finB.sh a|b : render in two halves, then mix
v=$1; o=$([ $v = a ] && echo 0 || echo 2); mid=$2
for v2 in $v; do STAGE="stageB.html?v=$v" SEG=0,99,$((5+o)) EV=sfx_$v.json EVONLY=1 node render.js; done
python3 musicB.py $v
(STAGE="stageB.html?v=$v" SEG=0,$mid,$((5+o)) node render.js & STAGE="stageB.html?v=$v" SEG=$mid,999,$((6+o)) node render.js & wait)
printf "file silent$((5+o)).mp4\nfile silent$((6+o)).mp4\n" > l$v.txt; ffmpeg -y -loglevel error -f concat -i l$v.txt -c copy silent_$v.mp4
sed "s/silent.mp4/silent_$v.mp4/;s/music.wav/music_$v.wav/;s/voice.wav/voice_$v.wav/;s/out.mp4/out_$v.mp4/" mux.sh | bash
