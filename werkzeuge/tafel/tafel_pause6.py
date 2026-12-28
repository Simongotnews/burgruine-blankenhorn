import numpy as np,os
from PIL import Image,ImageDraw
from scipy import ndimage as N
t=np.load('t.npz');C=np.nan_to_num(t['C'].astype(np.float32),nan=1.);ink=t['ink'].astype(np.float32)/255;V=np.nan_to_num(np.load('V.npy').astype(np.float32),nan=1.)
H,W=ink.shape;h,w=H//2,W//2;lw=np.array([.3,.59,.11],np.float32);Y,X=np.mgrid[:h,:w]
up=lambda a:np.asarray(Image.fromarray(np.asarray(a,np.float32)).resize((W,H),Image.BILINEAR))
G=N.gaussian_filter
l=C@lw;gr=(C[...,1]-(C[...,0]+C[...,2])/2)/np.maximum(l,.15);rb=(C[...,0]-C[...,2])/np.maximum(l,.15)
krone=((Y<1200)|((Y<1376)&(X>215)&(X<860)))&~((X>890)&(Y>1195))&~((X<230)&(Y>1225))
dn=G(ink[::2,::2],(5,5));dv=G(ink[::2,::2],(2.5,2.5))
# Papier: hell oder leicht verschattet, aber ohne Tusche in der Nähe
leer=(dv<.05)&(l>.60)&(gr<.045)&krone;leer=N.binary_opening(leer,np.ones((3,3)));lb,nn=N.label(leer);gz=np.bincount(lb.ravel());ok=gz>1500;ok[0]=False;leer=ok[lb]
hs=(l>.62)&(l<.985)&(gr<.045)&krone;auf=lambda m,k:N.binary_opening(m,np.ones(k))
sch=auf(hs&(dn>.05)&~leer,(9,9))
sch[(Y>1040)&(X>455)&(X<735)]=0
for a,b,c,d in [(462,1064,483,1098),(497,1064,520,1098),(530,1064,566,1100),(577,1066,595,1098),(615,1064,640,1098),(647,1064,668,1098),(685,1066,702,1098),(710,1066,725,1098),(502,1150,550,1182),(573,1154,612,1180),(636,1154,672,1180),(684,1159,708,1180),(492,1226,540,1264),(579,1232,625,1261),(655,1226,702,1264),(517,1318,563,1348),(578,1318,606,1348),(624,1318,671,1348)]:sch[b:d,a:c]=1
lin=(G(N.binary_erosion(sch,iterations=1)*1.,.1)>.5)
m=up(lin)>.5;mw=m*(1-0*ink)
def nb(sy,sx):
    a=G(mw.astype(np.float32),(sy,sx))+1e-4;return np.stack([G(V[...,i]*mw,(sy,sx))/a for i in range(3)],2)
rng=np.random.default_rng(3);wel=G(rng.standard_normal((H,W)).astype(np.float32),(1.0,2.4));wel/=wel.std()
grob=up(np.clip((Y-1035)/20,0,1))[...,None];mitte=up(np.clip((Y-560)/120,0,1))[...,None]
mild=nb(.7,2.6)*(1-mitte)+nb(.7,4.2)*mitte;fein=nb(.9,5.5);weit=nb(1.0,16);flae=nb(9,14)
s=fein*(1-grob)+weit*grob;d=(flae-s)@lw+wel*.018
z=np.clip((d-.004)/.05,0,1)[...,None]*(.34+.12*grob)
grund=np.clip(flae*1.10,0,.93);neu=grund*(1-z)+np.array([.17,.14,.11])*z;neu=neu*grob+mild*(1-grob)
mk=G(m.astype(np.float32),.8)[...,None];V=V*(1-mk)+neu*mk
# Texttafeln
T=np.zeros((h,w),bool);T[1661:1717,57:347]=1;T[1454:1717,883:1179]=1;Tf=G(up(T),.8)[...,None]
mw=up(T)>.5;b=nb(1.1,17);f=nb(9,14);zt=np.clip(((f-b)@lw+wel*.02)/.07,0,1)[...,None]*.6;V=V*(1-Tf)+(np.array([.90,.83,.67])*(1-zt)+np.array([.16,.12,.08])*zt)*Tf
v=V@lw;v=np.clip(v+.75*(v-G(v,1.4)),.04,1.03);TON=np.array([.955,.845,.70],np.float32);PA=np.array([.915,.805,.660],np.float32)
K=V*(v/np.maximum(V@lw,.05))[...,None]
# Holz: orangefarbenes Sonnenlicht stufenlos entfärben
sm=np.stack([G(V[...,i],2) for i in range(3)],2);sl=np.maximum(sm@lw,.08);srb=(sm[...,0]-sm[...,2])/sl;sgr=(sm[...,1]-(sm[...,0]+sm[...,2])/2)/sl
baum=krone|((X>515)&(X<700)&(Y>=1340)&(Y<1690));bm=G(up(baum),6)
q=np.clip((srb-.12)/.12,0,1)*np.clip((.07-sgr)/.03,0,1)*np.clip((.86-sl)/.1,0,1)*bm;dk=1-.22*np.clip((srb-.3)/.3,0,1)
K=K*(1-q[...,None])+(v*dk)[...,None]*np.array([1.03,.985,.95])*q[...,None]
# von der Sonne vergilbte Blätter wieder grün
ql=np.clip((sgr-.05)/.04,0,1)*np.clip((srb-.30)/.15,0,1)*bm*(1-mk[...,0]);K=K*(1-ql[...,None])+(v*.86)[...,None]*np.array([.93,1.10,.66])*ql[...,None]
# Wiese rechts neben dem Stamm
xk=w*(.556-.024*np.clip((Y-1182)/(h-1182),0,1));rs=np.clip((X-xk+6)/14,0,1)*np.clip((876-X)/30,0,1)*np.clip((Y-1395)/40,0,1)*((Y<1690)|((Y<1714)&(l<.78)));rs=G(up(rs),2);SP=Image.new('L',(w,h),0);ImageDraw.Draw(SP).polygon([(701,1597),(781,1597),(783,1608),(795,1606),(812,1640),(852,1635),(850,1665),(815,1712),(780,1695),(790,1665),(755,1655),(703,1650)],fill=255);stein=up(np.asarray(SP)>0)>.5;rs=rs*(1-G(stein*1.,2))
wg=np.clip((srb-.07)/.16,0,1)*np.clip((sl-.35)/.2,0,1)*rs;K=K*(1-wg[...,None])+(v*.80)[...,None]*np.array([.93,1.05,.64])*wg[...,None]
B=Image.new('L',(w,h),0);ImageDraw.Draw(B).polygon([(648,1520),(652,1500),(662,1492),(680,1494),(687,1508),(688,1525),(700,1532),(708,1545),(706,1562),(712,1580),(648,1580)],fill=255)
B2=Image.new('L',(w,h),0);ImageDraw.Draw(B2).polygon([(690,1530),(735,1538),(765,1560),(765,1582),(690,1582)],fill=255)
bu=np.maximum(G(up(np.asarray(B)>0),2),G(up(np.asarray(B2)>0),14)*np.clip((.97-sl)/.05,0,1))*np.clip((sl-.6)/.2,0,1);K=K*(1-bu[...,None])+(v*.80)[...,None]*np.array([.72,.92,.86])*bu[...,None]
le=G(up((Y>1690)&(X>656)&(X<880)),4)[...,None];K=K*(1-le*np.array([.07,.08,.02]))
bq=np.clip((.13-srb)/.08,0,1)*np.clip((sl-.5)/.15,0,1)*np.clip((.06-sgr)/.03,0,1)*G(up(krone),2);K=K*(1-bq[...,None])+(v*1.05)[...,None]*np.array([1.03,1.0,.96])*bq[...,None]
K=np.clip(K*TON,0,1)
unt=G(up(~baum&(Y>1195)),1)*ink*.45*(1-Tf[...,0]);K=K*(1-unt[...,None])+np.array([.10,.085,.065])*unt[...,None]
# Papier einfarbig
pk=(leer&~N.binary_dilation(sch,iterations=2))|((~krone)&(l>.86)&(srb[::2,::2]<.16)&(Y>1195)&((Y<1470)|((X>640)&(X<832)&(Y<1560)&~(np.asarray(B)>0)))&(dv<.12))
putz=((X<10)|(Y<10)|(X>1204))&(Y<1192)|((Y<108)&(X>1000))|((X>1075)&(Y<195))|((X>1150)&(Y>1120)&(Y<1200));pk|=putz
pp=np.clip(G(up(pk),1.2)*1.15,0,1);pp=np.maximum(pp*np.where(up(putz)>.5,1,np.clip(1-ink*1.5,0,1)),0)[...,None];K=K*(1-pp)+PA*pp
# helles Papier ohne Kontur ebenfalls angleichen (Rand um Blätter)
hp=np.clip((v-.86)/.07,0,1)*np.clip(1-ink*2,0,1)*up(krone)*(1-mk[...,0]);K=K*(1-hp[...,None])+PA*hp[...,None]
Image.fromarray((np.clip(K,0,1)*255).astype('u1')).save('ganz.png')
P=Image.new('L',(w,h),0);ImageDraw.Draw(P).polygon([(0,0),(w,0),(w,1200),(880,1200),(872,1230),(760,1376),(705,1380),(690,1400),(655,1440),(655,1470),(535,1470),(520,1440),(470,1380),(232,1376),(232,1228),(0,1200)],fill=255)
R=G(up(np.asarray(P)>0),.8);al=np.clip((np.abs(K-PA).max(2)-.02)/.10,0,1);al=np.maximum(al,mk[...,0])
rgb=np.clip((K-PA*(1-al[...,None]))/np.maximum(al[...,None],.06),0,1);al=al*R
Image.fromarray((np.dstack([rgb,al])*255).astype('u1'),'RGBA').save('baum.png');R2=R*(1-G(up((X>490)&(X<715)&(Y>1452)),1.5));Bl=K*(1-R2[...,None])+PA*R2[...,None];Image.fromarray((np.clip(Bl,0,1)*255).astype('u1')).save('blatt.png')
