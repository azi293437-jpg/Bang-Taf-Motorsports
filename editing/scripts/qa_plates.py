import sys; sys.path.insert(0,sys.path[0]); from frames import read_frames; from platedet import detect
from collections import defaultdict
hits=[]
for i,f in enumerate(read_frames(sys.argv[1],0,999)):
    for d in detect(f): hits.append((i,i/30,*[int(v) for v in d]))
for h in hits: print('%d %.2f x=%d y=%d w=%d h=%d n=%d'%h)
print('frames with detections:',len(set(h[0] for h in hits)))
