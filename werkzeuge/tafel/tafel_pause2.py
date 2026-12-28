import numpy as np
from PIL import Image
from scipy import ndimage as N
P=np.load('P.npy').astype(np.float32);Li=np.load('Li.npy').astype(np.float32);IH,IW=P.shape[:2];h,w=Li.shape[:2]
Li[~np.isfinite(Li)]=0
# unten: Lichtprofil des untersten sicheren Streifens nach unten schieben, der Schattenkante folgend
y0=int(.675*h);prof=np.median(Li[y0-30:y0],0);prof=N.gaussian_filter1d(prof,3,axis=0,mode='nearest');X=np.arange(w)
# Schattenseite und Lichtseite je einfarbig, Kante bei .553 -> .537
Ls=np.median(prof[int(.15*w):int(.42*w)],0);Rs=np.median(prof[int(.62*w):int(.70*w)],0)
for y in range(y0-30,h):
    f=(y-y0)/(h-y0);xk=w*(.556-.024*max(0,f));t=1/(1+np.exp(-(X-xk)/(4.2)));z=Ls+(Rs-Ls)*t[:,None];a=np.clip((y-y0+30)/30,0,1);Li[y]=Li[y]*(1-a)+z*a
Lg=np.stack([np.asarray(Image.fromarray(Li[...,i]).resize((IW,IH),Image.BICUBIC)) for i in range(3)],2)
V=np.clip(P/np.maximum(Lg,.02),0,1.25)**(1/2.2);V=np.clip(V,0,1.05)
# Kontrast oben links und in der Schattenseite angleichen: örtlich dunkelste Tusche auf gleichen Wert
g=V@np.array([.3,.59,.11],np.float32);sm=g[::8,::8];dk=N.percentile_filter(sm,4,size=45);dk=N.gaussian_filter(dk,14);dk=np.clip(dk,.10,.62)
D=np.asarray(Image.fromarray(dk.astype(np.float32)).resize((IW,IH),Image.BICUBIC));k=(1-.17)/(1-np.maximum(D,.17))
V=np.clip(1-(1-V)*k[...,None],0,1.05);np.save('V.npy',V.astype(np.float16))
Image.fromarray((np.clip(V*np.array([.95,.86,.72]),0,1)*255).astype('u1')).resize((IW//2,IH//2)).save('v2.png')
