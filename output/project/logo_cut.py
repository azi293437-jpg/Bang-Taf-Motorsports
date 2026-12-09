import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage
im=Image.open('ref/logo/logo_src.jpg').convert('RGB')
S=4
big=im.resize((im.width*S,im.height*S),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,80,2))
a=np.array(big).astype(float)
mx=a.max(2); mn=a.min(2); sat=(mx-mn)/(mx+1)
fg=(mx>150)|((sat>0.45)&(mx>90))      # white text + yellow/gold parts
fg=ndimage.binary_opening(fg,iterations=1)
lab,n=ndimage.label(fg); sizes=ndimage.sum(fg,lab,range(1,n+1))
keep=np.zeros_like(fg)
for k,sz in enumerate(sizes,1):
    ys,xs=np.where(lab==k)
    if sz<60*S or xs.min()<3*S: continue   # drop specks and the cut-off shape at the left edge
    keep|=lab==k
m=ndimage.binary_dilation(keep,iterations=3*S)   # include black outline
m=ndimage.binary_closing(np.pad(m,60*S),iterations=12*S)[60*S:-60*S,60*S:-60*S]
m=ndimage.binary_fill_holes(m)
alpha=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2*S/2))
out=big.convert('RGBA'); out.putalpha(alpha)
bb=out.getbbox(); out=out.crop(bb)
out.save('ref/logo/logo_cut.png'); print(out.size)
bg=Image.new('RGBA',out.size,(60,140,220,255)); bg.alpha_composite(out); bg.convert('RGB').save('gen/logo_chk.jpg')
