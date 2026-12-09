import json, glob, os
from PIL import Image
import os; P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
T=json.load(open(P+'timing.json'))
imgs={os.path.basename(f)[:-4]:list(Image.open(f).size) for f in glob.glob(P+'cut/*.png')}
env=None
if os.path.exists(P+'work/env.json'): env=json.load(open(P+'work/env.json'))
open(P+'data.js','w').write('window.TIMING='+json.dumps(T,ensure_ascii=False)+';\nwindow.IMGS='+json.dumps(imgs)+';\nwindow.ENV='+json.dumps(env)+';\n')
print('data.js ok', T['duration'])
