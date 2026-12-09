import sys,glob
from PIL import Image, ImageDraw
fs=sorted(sys.argv[2:],key=lambda f:float(f.split('_')[-1][:-4]));n=len(fs);cols=min(n,5);rows=(n+cols-1)//cols;W=270;H=480
sh=Image.new('RGB',(cols*W,rows*(H+24)),(30,30,30));d=ImageDraw.Draw(sh)
for i,f in enumerate(fs):
    im=Image.open(f).resize((W,H));x=(i%cols)*W;y=(i//cols)*(H+24);sh.paste(im,(x,y));d.text((x+6,y+H+4),f.split('_')[-1][:-4],fill=(255,255,0))
sh.save(sys.argv[1])
