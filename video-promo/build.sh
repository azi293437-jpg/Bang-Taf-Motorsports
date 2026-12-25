#!/bin/bash
# Usage: build.sh demo.html   (demo.html = export of the "Demo Kalkulator Proton untuk SA" page; not stored here)
# Scene lengths: LEN in stage.html (music.py reads it from there). Voice-over: optional voice.wav next to this script.
set -e
demo=$(realpath "$1"); cd "$(dirname "$0")"
npm i --no-save --prefix .build @fontsource/poppins car-brand-logos >/dev/null
cp .build/node_modules/@fontsource/poppins/files/poppins-latin-{400,600,700,800}-normal.woff2 .
python3 mkbrands.py .build/node_modules/car-brand-logos
python3 - "$demo" <<'P'
import re,sys
s=re.sub(r'<link[^>]*fonts\.g[^>]*>','',open(sys.argv[1]).read())
s=s.replace('<head>','<head><link rel="stylesheet" href="fonts.css"><style>html{scrollbar-width:none}</style><script>navigator.canShare=()=>true;Element.prototype.scrollIntoView=function(){}</script>',1)
i=s.rfind('</body>');s=s[:i]+'<script src="designs.js"></script>'+s[i:]
open('app.html','w').write(s)
P
python3 music.py & node render.js; wait
if [ -f voice.wav ]; then
  ffmpeg -y -loglevel error -i silent.mp4 -i music.wav -i voice.wav -filter_complex "[2]aresample=48000,asplit[v][k];[1]aresample=48000,volume=0.38[m];[m][k]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=350[d];[d][v]amix=2:normalize=0,loudnorm=I=-15:TP=-1.5[a]" -map 0:v -map "[a]" -c:v copy -ar 48000 -c:a aac -b:a 192k -movflags +faststart out.mp4
else
  ffmpeg -y -loglevel error -i silent.mp4 -i music.wav -c:v copy -af loudnorm=I=-16:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -movflags +faststart out.mp4
fi
