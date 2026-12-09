import sys,numpy as np
from PIL import Image,ImageFilter,ImageDraw
from scipy import ndimage
bg=Image.open('gen/s5a_f0.png').convert('RGB').resize((1080,1944)).crop((0,12,1080,1932))
car=Image.open('gen/car_cut.png').convert('RGBA')
a=np.array(car)[...,3]
lab,n=ndimage.label(a>40); sizes=ndimage.sum(np.ones_like(a),lab,range(1,n+1))
keep=np.isin(lab,1+np.argmax(sizes)); a=np.where(keep,a,0)
a=np.array(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)))
arr=np.array(car).astype(float); arr[...,3]=a
# warm grade
arr[...,0]*=1.06; arr[...,1]*=1.02; arr[...,2]*=0.96
car=Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
W=int(sys.argv[1]); x,y=map(int,sys.argv[2].split(','))
h=round(car.height*W/car.width); car=car.resize((W,h),Image.LANCZOS)
sh=Image.new('L',bg.size,0); d=ImageDraw.Draw(sh)
d.ellipse([x+40,y+h-90,x+W-20,y+h+20],fill=170); d.rectangle([x+60,y+h-60,x+W-40,y+h-5],fill=235); sh=sh.filter(ImageFilter.GaussianBlur(14))
black=Image.new('RGB',bg.size,(10,10,14)); bg=Image.composite(black,bg,sh)
bg=bg.convert('RGBA'); bg.alpha_composite(car,(x,y)); bg.convert('RGB').save(sys.argv[3])
