# Landschaft rechts vom Stamm (Büsche, Wiese, Zeichenstein, Wurzeln, Wappenstein) und Schrift der beiden Schilder: Pause nach dem Familienfoto, verrechnet mit der Werkbank.
# Ersetzt den überstrahlten Fleck des Museumsfotos. Aufruf: tafel_landschaft.py <werkbank/privat/tafel> <Ordner assets/tafel>
import cv2,numpy as np,sys
from PIL import Image
Q,T=sys.argv[1:3];rng=np.random.default_rng(1);x0,y0,x1,y1=1230,2700,1800,3460;v=np.asarray(Image.open(T+'/blatt_vorher.webp').convert('RGB'))[...,::-1].copy()
a=cv2.imread(Q+'/landschaft__familie_nah.png',-1)[...,:3];h,w=a.shape[:2];f=a.astype('f4');Y,X=np.mgrid[:h,:w].astype('f4');X/=w;Y/=h
# Licht: glatte Fläche zweiten Grades nur durch Papierpunkte, damit Farben der Büsche bleiben
hsv=cv2.cvtColor(cv2.GaussianBlur(a,(0,0),3),cv2.COLOR_BGR2HSV);H,Sa,V=[hsv[...,i].astype(int) for i in range(3)];g=cv2.GaussianBlur(a,(0,0),2).astype('f4');gl=cv2.GaussianBlur(cv2.absdiff(f,g).sum(2),(0,0),5)
pap=(H>3)&(H<22)&(Sa>35)&(Sa<110)&(V>130)&(gl<9);pap[:int(.13*h),:int(.32*w)]=0
A=np.stack([np.ones_like(X),X,Y,X*Y,X*X,Y*Y],2);L=np.zeros_like(f)
for i in range(3):
    m=pap.copy()
    for _ in range(4):
        k=np.linalg.lstsq(A[m][::7],np.log(f[...,i][m][::7]),rcond=None)[0];r=np.log(f[...,i]+1)-A@k;m=pap&(np.abs(r)<.10)
    L[...,i]=np.exp(A@k)
print('Papierpunkte',int(pap.sum()));PA=np.array([168,205,233],'f4');o=np.clip(f/L,0,1.08)
# Der alte Druck ist aus zwei Bögen: links der Naht ist das Blaugrün verblasst. Farbton des rechten Bogens übernehmen
lab=cv2.cvtColor(np.clip(o*PA/255,0,1).astype('f4'),cv2.COLOR_BGR2LAB);ls=cv2.GaussianBlur(lab,(0,0),2.5);naht=(1640-x0)*2+(np.arange(h)-0)*.0
kuhl=np.clip((11-ls[...,2])/5,0,1)*np.clip((5-ls[...,1])/4,0,1)*(ls[...,0]<82)*(ls[...,0]>42);re=(X*w>naht[:,None]+14)
if (re&(kuhl>.8)).sum()>300:
    z=np.median(lab[re&(kuhl>.8)],0);q=np.median(lab[~re&(kuhl>.8)&(Y>.1)],0);print('Blaugrün rechts',z.round(),'links',q.round());d=(z-q)*[.35,1,1];t=cv2.GaussianBlur((kuhl*(~re)).astype('f4'),(0,0),1.5)[...,None];lab+=(d*t).astype('f4')
# Efeu am Stammfuß liegt im Foto im Schatten und wirkt blau: an das Dunkelgrün der übrigen Tafel angleichen
e=cv2.GaussianBlur((np.clip((.24-X)/.14,0,1)*np.clip((Y-.42)/.12,0,1)*np.clip((8-ls[...,2])/8,0,1)).astype('f4'),(0,0),3);lab[...,2]+=11*e;lab[...,1]-=3*e;lab[...,0]-=13*e
o=np.clip(cv2.cvtColor(lab,cv2.COLOR_LAB2BGR),0,1)*255;o=cv2.fastNlMeansDenoisingColored(o.astype('u1'),None,3,8,5,15);o=cv2.addWeighted(o,1.6,cv2.GaussianBlur(o,(0,0),2.4),-.6,0)
o=np.clip(255*np.clip((o/255-.05)/.95,0,1),0,255);o=cv2.resize(o.astype('u1'),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
m=np.zeros((y1-y0,x1-x0),'u1');P=np.array([(1262,2960),(1300,2955),(1430,2790),(1530,2735),(1600,2725),(1668,2760),(1690,2830),(1712,2905),(1722,3000),(1700,3060),(1690,3130),(1712,3200),(1700,3300),(1712,3390),(1640,3428),(1262,3428)])-[x0,y0];cv2.fillPoly(m,[P],255);m=cv2.GaussianBlur(m,(0,0),5)[...,None]/255.
# Himmel: reines Papier wie auf dem übrigen Blatt
b=o.astype('f4');gg=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype('f4');d=np.abs(b-PA).max(2);k=((d<34)&(np.abs(gg-cv2.GaussianBlur(gg,(0,0),2))<5)).astype('u1');k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((5,5)));n_,lb,st,_=cv2.connectedComponentsWithStats(k);ob=np.zeros(n_,bool)
for i in range(1,n_):ob[i]=st[i,4]>60 and st[i,1]+st[i,3]<330
k=cv2.GaussianBlur(cv2.dilate(ob[lb].astype('f4'),np.ones((3,3))),(0,0),1.1)[...,None];o=(b*(1-k)+(PA+rng.normal(0,1.2,b.shape[:2])[...,None])*k).clip(0,255)
v[y0:y1,x0:x1]=v[y0:y1,x0:x1]*(1-m)+o*m;# Beide Textschilder: Tusche aus den überlagerten Fotos auf glattes Papier. Nichts wird verwischt (Wunsch vom 28.12.2026: Ahnenforschung)
def tusche(n,bx,innen,weg=()):
    q=cv2.imread(f'{Q}/{n}_gemischt.png');q=cv2.fastNlMeansDenoising(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY),None,6,5,15);W_,H_=bx[2]-bx[0],bx[3]-bx[1];q=cv2.resize(q,(W_*2,H_*2),interpolation=cv2.INTER_AREA).astype('f4')/255
    d=np.clip(cv2.GaussianBlur(cv2.dilate(q,np.ones((13,13))),(0,0),8)-q,0,1);e=np.sqrt(cv2.GaussianBlur(d*d,(0,0),26))+.03;t=np.clip((d/e-.35)/1.7,0,1);t=cv2.resize(t,(W_,H_),interpolation=cv2.INTER_AREA);t=np.clip(t*1.25+.5*(t-cv2.GaussianBlur(t,(0,0),1.1)),0,1)
    for (p,r,u,w) in weg:
        z=t[r-bx[1]:w-bx[1],p-bx[0]:u-bx[0]];z[:]=cv2.GaussianBlur(z,(0,0),sigmaX=26,sigmaY=.8)
    a,b_,c,d_=innen;K=cv2.GaussianBlur(np.pad(np.ones((d_-b_-4,c-a-4),'f4'),2),(0,0),1.2)[...,None];tt=t[b_-bx[1]:d_-bx[1],a-bx[0]:c-bx[0]][...,None];g=np.array([158,206,232],'f4')+rng.normal(0,2,(d_-b_,c-a,1));v[b_:d_,a:c]=(v[b_:d_,a:c]*(1-K)+(g*(1-tt)+np.array([26,32,42])*tt)*K).clip(0,255)
tusche('schild',(1740,2880,2392,3452),(1764,2904,2360,3434),[])
tusche('titel',(95,3245,715,3445),(112,3260,692,3432))
Image.fromarray(v[...,::-1]).save(T+'/blatt.webp',quality=84,method=6);Image.fromarray(v[2600:,:,::-1]).save(Q+'/probe_blatt.png')
