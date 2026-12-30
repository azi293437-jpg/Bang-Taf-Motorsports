#!/bin/bash
# jadi.sh n... : cantum segmen + audio
S=/tmp/claude-0/s/831568504960/scratchpad; cd $S
for n in "$@"; do f=$(python3 -c "import json;print(json.load(open('$S/prompt.json'))['$n']['fail'])"); ls seg/${n}_*.mp4 | sed "s#^#file '$S/#;s#\$#'#" > seg/l$n.txt
ffmpeg -y -v error -f concat -safe 0 -i seg/l$n.txt -i mix$n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest siap/$(printf %02d $n)_$f.mp4 && ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of csv=p=0 siap/$(printf %02d $n)_$f.mp4 | tr '\n' ' '; echo; done
