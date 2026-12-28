# Abpausen: Foto entzerren, Licht ausgleichen, Tusche und Druckfarben trennen, Namensschilder leeren
import numpy as np,sys
from PIL import Image
from scipy import ndimage as N
F=1.0;IW,IH=2432,3502   # Innenfläche doppelt so groß wie auf dem Blatt (1216 x 1751)
m=Image.open('Blankenhorn_Stammbaum_Museum_Müllheim.jpg').convert('RGB')
q=[(32,37),(1585,45),(1642,2276),(45,2342)];z=[(0,0),(IW,0),(IW,IH),(0,IH)]
A=[];b=[]
for (x,y),(u,v) in zip(z,q):A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];b+=[u,v]
h=np.linalg.solve(np.array(A,float),np.array(b,float))
P=np.asarray(m.transform((IW,IH),Image.PERSPECTIVE,tuple(h),Image.BICUBIC,fillcolor=(214,196,170))).astype(np.float32)/255
P=P**2.2
L=P@np.array([.3,.59,.11],np.float32)
# Papierpixel: hell in ihrer Umgebung, glatt
k=4;s=P[::k,::k];l=L[::k,::k];mx=N.percentile_filter(l,92,size=33);gl=N.gaussian_filter(np.abs(l-N.gaussian_filter(l,2)),2)
sat=(s.max(2)-s.min(2))/(s.max(2)+1e-4)
pap=(l>mx*.86)&(gl<.02);yy,xx=np.mgrid[:l.shape[0],:l.shape[1]]
pap[int(.69*l.shape[0]):]&=False
# Licht: im Baumbereich örtlich, unten je Seite der Schattenkante fortgeschrieben
def weich(sg):
    w=N.gaussian_filter(pap.astype(np.float32),sg)+1e-6;return np.stack([N.gaussian_filter(s[...,i]*pap,sg)/w for i in range(3)],2),w
a1,w1=weich(4.5);a2,w2=weich(12);a3,_=weich(45);t=np.clip(w1/.10,0,1)[...,None];u=np.clip(w2/.05,0,1)[...,None]
Li=a1*t+(1-t)*(a2*u+(1-u)*a3)
np.save('P.npy',P.astype(np.float16));np.save('Li.npy',Li);np.save('pap.npy',pap)
v=np.clip(s/Li,0,1.15)**(1/2.2);Image.fromarray((np.clip(v*np.array([.95,.86,.72]),0,1)*255).astype('u1')).save('licht.png')
Image.fromarray((np.clip(s,0,1)**(1/2.2)*255).astype('u1')).save('gerade.png')
