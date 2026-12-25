#!/bin/bash
# Usage: build.sh demo.html   (demo.html = export of the "Demo Kalkulator Proton untuk SA" page; not stored here)
# Scene lengths: LEN in stage.html and L in music.py must match.
set -e
demo=$(realpath "$1"); cd "$(dirname "$0")"
npm i --no-save --prefix .build @fontsource/poppins >/dev/null
cp .build/node_modules/@fontsource/poppins/files/poppins-latin-{400,600,700,800}-normal.woff2 .
python3 - "$demo" <<'P'
import re,sys
s=re.sub(r'<link[^>]*fonts\.g[^>]*>','',open(sys.argv[1]).read())
s=s.replace('<head>','<head><link rel="stylesheet" href="fonts.css"><style>html{scrollbar-width:none}</style><script>navigator.canShare=()=>true;Element.prototype.scrollIntoView=function(){}</script>',1)
open('app.html','w').write(s)
P
python3 music.py & node render.js; wait
ffmpeg -y -loglevel error -i silent.mp4 -i music.wav -c:v copy -af loudnorm=I=-16:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -movflags +faststart out.mp4
