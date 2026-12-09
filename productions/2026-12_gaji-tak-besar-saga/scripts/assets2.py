import os
import sys; sys.argv=['x','__none__']
exec(open(os.path.dirname(os.path.abspath(__file__))+'/cutouts.py').read().split("src=Image.open")[0])
from PIL import Image, ImageFilter
import numpy as np
import os; P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
which=sys.orig_argv[-1]
if which=='saga':
    im=Image.open(P+'assets/saga_front.jpg').convert('RGB')
    big=upscale(im); big.save(P+'cut/saga_front_x4.jpg',quality=95)
    m=matte(big).filter(ImageFilter.GaussianBlur(1))
    r=big.convert('RGBA'); r.putalpha(m); r=r.crop(m.point(lambda v:255 if v>20 else 0).getbbox()); r.save(P+'cut/saga_car.png'); print('saga',r.size)
if which=='logo':
    im=Image.open(P+'assets/logo.jpg').convert('RGB')
    big=upscale(im); big.save(P+'cut/logo_x4.png')
    m=matte(big)
    r=big.convert('RGBA'); r.putalpha(m); r=r.crop(m.point(lambda v:255 if v>20 else 0).getbbox()); r.save(P+'cut/logo_cut.png'); print('logo',r.size)
