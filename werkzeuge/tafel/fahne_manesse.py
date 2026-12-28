# Banner der Herren von Neuffen: Hörner, Schnüre und Blau unverändert aus Codex Manesse, Cod. Pal. germ. 848, Bl. 32v (gemeinfrei).
# Ergänzt ist nur blauer Grund rund um den Schild, damit aus dem Schild ein hochrechteckiges Tuch wird. Aufruf: fahne_manesse.py <manesse.jpg> <ziel.webp>
import cv2,numpy as np,sys
from PIL import Image
a=cv2.imread(sys.argv[1]);x0,y0,x1,y1=132,181,364,529;c=a[y0:y1,x0:x1];h,w=c.shape[:2];B,G,R=[c[...,i].astype(int) for i in range(3)]
blau=((B-R)>45).astype('u1')
P=np.array([(16,16),(60,20),(110,23),(160,21),(211,17),(212,70),(208,130),(200,170),(196,192),(160,232),(110,240),(64,214),(40,170),(18,95)],int)  # Innenkante des Schilds
P=P+[6,47];m=np.zeros((h,w),'u1');cv2.fillPoly(m,[P],1);m=cv2.erode(m,np.ones((5,5)))
g=np.zeros_like(c,float);bg=np.median(c[(blau>0)&(m>0)],0);rng=np.random.default_rng(2);n=cv2.GaussianBlur(rng.normal(size=(h,w)),(0,0),1.3);n2=cv2.GaussianBlur(rng.normal(size=(h,w)),(0,0),9);g=bg*(1+(n/n.std()*.05+n2/n2.std()*.05))[...,None]
f=cv2.GaussianBlur(m.astype('f4'),(0,0),2)[...,None];o=np.clip(c*f+g*(1-f),0,255).astype('u1')
Image.fromarray(o[...,::-1]).resize((256,384),3).save(sys.argv[2],quality=84);Image.fromarray(o[...,::-1]).resize((456,576),3).save('/tmp/claude-501/fahne.png') if len(sys.argv)>3 else 0
