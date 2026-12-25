import numpy as np
N=33
g=np.linspace(0,1,N)
B,G,R=np.meshgrid(g,g,g,indexing='ij')   # R fastest
E=np.stack([R,G,B],-1).reshape(-1,3)
a,b,c=0.17883277,0.28466892,0.55991073
L=np.where(E<=.5,E**2/3,(np.exp((E-c)/a)+b)/12)
Y=L@np.array([.2627,.6780,.0593])
D=L*np.maximum(Y,1e-6)[:,None]**0.2*1000/203      # 1.0 = diffuse white
M=np.array([[1.6605,-.5876,-.0728],[-.1246,1.1329,-.0083],[-.0182,-.1006,1.1187]])
X=D@M.T
import sys
X=X*float(sys.argv[1])
# luminance-preserving shoulder: scale by max channel
m=np.maximum(X.max(1),1e-6); k=.45; W=3.0
def sh(x):
    t=np.clip((x-k)/(W-k),0,1); s=(W-k)/(1-k)
    return np.where(x<k,x,k+(1-k)*(1-(1-t)**s))
X=X*(sh(m)/m)[:,None]
X=np.clip(X,0,1)**(1/2.3)
l=(X@np.array([.2126,.7152,.0722]))[:,None]
X=l+(X-l)*1.12                                    # vibrance
s=np.clip(X,0,1); s=s+0.10*(s-.5)*4*s*(1-s)       # gentle S
s=s*np.array([1.008,1.0,.988])
s=np.clip(s,0,1)
with open('work/'+sys.argv[2]+'.cube','w') as f:
    f.write(f'LUT_3D_SIZE {N}\n'); np.savetxt(f,s,fmt='%.5f')
