# Rollwerk-Rahmen um „Blankenhornscher Stammbaum" in Einzelteile schneiden: tafel/rahmen/*.webp
# Aufruf: tafel_rollwerk.py <tafel/blatt_vorher.webp> <Ordner tafel>
import sys,os;from PIL import Image,ImageDraw,ImageFilter;import numpy as np
A,T=sys.argv[1:];a=Image.open(A).convert('RGB');Y=2300
# ---- Rahmen
X0,Y0,S=0,3150,3;U=[(36,62),(45,50),(60,43),(78,44),(91,55),(96,70),(108,73),(118,83),(150,83),(262,80),(280,80),(293,75),(299,65),(298,50),(288,42),(300,35),(320,23),(345,20),(362,27),(375,35),(395,37),(398,28),(407,25),(414,33),(430,35),(443,31),(455,22),(475,19),(495,24),(508,34),(500,45),(503,60),(512,70),(525,76),(700,76),(700,334),(545,334),(500,334),(462,342),(400,346),(345,344),(300,334),(98,331),(95,334),(80,345),(60,349),(40,343),(20,326),(9,300),(11,275),(21,258),(44,246),(54,245),(48,251),(39,258),(38,272),(48,285),(63,281),(63,262),(79,260),(79,187),(66,184),(60,199),(44,205),(55,190),(54,170),(49,160),(51,148),(44,130),(35,110),(33,85)]
c=a.crop((0,Y0,820,3502));w,h=c.size;al=Image.new('L',(w*S,h*S),0);d=ImageDraw.Draw(al);d.polygon([(x*S,y*S) for x,y in U],fill=255);d.rectangle((113*S,112*S,691*S,284*S),fill=0);al=al.resize((w,h),1)
R=c.convert('RGBA');R.putalpha(al);O=T+'/rahmen';os.makedirs(O,exist_ok=True)
def aus(n,box,sp=0):
    q=R.crop(box);q=q.transpose(Image.FLIP_LEFT_RIGHT) if sp else q;q.save(f'{O}/{n}.webp',quality=86,method=6,exact=False);print(n,q.size,os.path.getsize(f'{O}/{n}.webp'))
aus('ol',(5,18,150,206));aus('ul',(5,206,130,350));aus('or',(5,18,150,206),1);aus('ur',(5,206,130,350),1);aus('v',(5,240,102,350));aus('w',(5,240,102,350),1)
aus('om',(262,18,522,112));aus('um',(200,284,604,350))
# Leisten als ein Bild fuer border-image: Ecken leer, Kanten aus dem Mittelwert einer sauberen Stelle
N=np.asarray(R).astype(float);k=np.zeros((94+8+66,108+8+108,4));k[:94,108:116]=np.median(N[18:112,123:136],1)[:,None];k[102:,108:116]=np.median(N[284:350,118:130],1)[:,None];l=np.median(N[206:240,5:113],0);k[94:102,:108]=l;k[94:102,116:]=l[::-1]
Image.fromarray(k.round().astype('u1'),'RGBA').save(O+'/kante.webp',lossless=True);print('kante',k.shape,os.path.getsize(O+'/kante.webp'))
