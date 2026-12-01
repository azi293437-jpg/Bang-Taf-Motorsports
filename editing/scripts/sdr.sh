VF="fps=30,zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.04:saturation=1.12:gamma=1.0,colorbalance=rm=0.02:bm=-0.02,unsharp=5:5:0.4"
for n in 1302 1303 1297; do
ffmpeg -v error -y -i dl_video/IMG_$n.MOV -map 0:v:0 -map 0:a:0 -vf "$VF" -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p -c:a pcm_s16le -ar 48000 sdr/$n.mov && echo done $n
done
