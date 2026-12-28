import numpy as np
from PIL import Image
from scipy import ndimage as N
V=np.load('V.npy').astype(np.float32);IH,IW=V.shape[:2];lw=np.array([.3,.59,.11],np.float32)
g=V@lw;g=g+1.1*(g-N.gaussian_filter(g,1.6))               # Strich schärfen
loc=N.gaussian_filter(N.percentile_filter(g[::4,::4],80,size=9),2);loc=np.asarray(Image.fromarray(loc.astype(np.float32)).resize((IW,IH),Image.BICUBIC))
d=loc-g;ink=np.clip((d-.13)/.20,0,1);ink=ink*ink*(3-2*ink);ink=np.maximum(ink,np.clip((.30-g)/.12,0,1))
# Farbe ohne Tusche
w=(1-ink)**3+1e-3
def nc(s):n=N.gaussian_filter(w,s);return np.stack([N.gaussian_filter(V[...,i]*w,s)/n for i in range(3)],2),n
C1,n1=nc(1.6);C2,n2=nc(6);a=np.clip(n1/.35,0,1)[...,None];C=C1*a+C2*(1-a);C=N.median_filter(C[::2,::2],size=(5,5,1))
l=C@lw;sa=(C.max(2)-C.min(2))/(C.max(2)+1e-4);gr=C[...,1]-(C[...,0]+C[...,2])/2
np.savez('t.npz',C=C.astype(np.float16),ink=(ink*255).astype('u1'))
hh,ww=l.shape
Lm=N.maximum_filter(N.minimum_filter(l,3),3)
pl=(l>.60)&(l<.945)&(gr<.04);pl[int(.775*hh):]=0
# Rechtecke: Öffnung
pl=N.binary_closing(pl,np.ones((3,3)),iterations=2);pl=N.binary_opening(pl,np.ones((12,10)));
Image.fromarray(np.dstack([(pl*255).astype('u1'),(np.clip(l,0,1)*255).astype('u1'),(np.asarray(Image.fromarray((ink*255).astype('u1')).resize((ww,hh))))])).save('mask.png')
np.save('pl.npy',pl);print(pl.mean(),N.label(pl)[1])
