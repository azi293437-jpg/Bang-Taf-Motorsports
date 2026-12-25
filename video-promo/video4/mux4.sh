#!/bin/bash
cd "$(dirname "$0")"; ls o/seg?.mp4 | sed "s/^/file '/;s/$/'/" > l4.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i l4.txt -c copy silent4.mp4
ffmpeg -y -loglevel error -i silent4.mp4 -i music4.wav -i voice4.wav -filter_complex "[2]asplit[v][k];[1]volume=0.42[m];[m][k]sidechaincompress=threshold=0.02:ratio=7:attack=20:release=320[d];[v]pan=stereo|c0=c0|c1=c0[vs];[d][vs]amix=2:normalize=0,loudnorm=I=-15:TP=-1.5[a]" -map 0:v -map "[a]" -c:v copy -ar 48000 -c:a aac -b:a 192k -movflags +faststart out4.mp4
