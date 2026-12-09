# composite original MC3 car pixels from poster onto AI-cleaned background, output 1080x1920
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
poster=Image.open('ref/poster_mc3.png').convert('RGB')   # 941x1672
clean=Image.open(sys.argv[1]).convert('RGB')
W,H=1080,1920
s=W/poster.width
P=poster.resize((W,round(poster.height*s)),Image.LANCZOS)
P2=Image.new('RGB',(W,H));P2.paste(P,(0,0))
C=clean.resize((W,H),Image.LANCZOS)
# alignment search: compare man region (left) at low res
dx,dy=0,0
if len(sys.argv)>3:
    dx,dy=map(int,sys.argv[3].split(','))
poly=[(400,765),(520,755),(680,760),(760,790),(840,840),(905,880),(925,950),(922,1070),(890,1095),(660,1145),(380,1120),(170,1115),(150,1030),(160,950),(190,920),(330,850),(400,800)]
m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon([(x*s,y*s) for x,y in poly],fill=255)
ImageDraw.Draw(m).rectangle([0,0,W,905],fill=0)
m=m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(7))
Pshift=Image.new('RGB',(W,H));Pshift.paste(P2,(dx,dy))
mshift=Image.new('L',(W,H),0);mshift.paste(m,(dx,dy))
out=Image.composite(Pshift,C,mshift)
out.save(sys.argv[2])
