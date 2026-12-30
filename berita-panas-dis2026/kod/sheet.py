import glob
from PIL import Image
S='/tmp/claude-0/s/831568504960/scratchpad'
import sys
for n in map(int,sys.argv[1].split(",")):
    fs=sorted(glob.glob(f'{S}/chk/{n}_*.jpg')); c=7; r=-(-len(fs)//c); W=Image.new('RGB',(c*290,r*515))
    for i,f in enumerate(fs): W.paste(Image.open(f).resize((286,508)),(i%c*290,i//c*515))
    W.save(f'{S}/chk/sheet{n}.png')
