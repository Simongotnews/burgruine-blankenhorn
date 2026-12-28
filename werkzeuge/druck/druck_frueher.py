# Aufsatz "frueher" fuer die Burgruine 200 mm: ergaenzt alles, was heute fehlt, und laesst sich senkrecht abheben.
# Gemeinsame Geometrie fuer druck_aufsatz.py (ein Stueck) und druck_stecksatz.py (einfarbige Einzelteile). Aufruf dort: <Ordner mit f/W,G,S.ply aus druck_burg.py> <Ausgabeordner>. Masse in Metern (Burgkoordinaten, wie zeitreise/bake.py und main.js), am Ende Druck-mm.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from druck_teile import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import open3d as o3d
Q,Z=sys.argv[1]+'/',sys.argv[2]+'/';K=25/6.;TX=np.array([55/6.,17.5/6.,5+9.0909135*K]);LUFT,LZ,FIN=.5,.3,1.0   # Spiel seitlich, nach unten, kleinste halbe Wanddicke in mm
mm=lambda m:m.scale([K]*3).translate(TX)
I=lambda *t:(lambda x:np.interp(x,*t))
Ei,Eo=I([-22,-18,-10,2,17.5],[-5.7,-6.8,-8.9,-10.9,-14.8]),I([-21.4,-18,-14,-8,1.5,17.5],[-8.1,-9.4,-10.7,-11.6,-12.8,-17.0])
Wo,Wi=I([-22,-18,-10,-8,-7,0,3,20.5],[15.2,15.55,16.15,16.1,15.7,15.2,14.6,9.4]),I([-19.6,-10,-6,-4.5,3,18.4],[12.8,13.5,13.6,12.4,11.6,7.2])
No=I([-17,9.4],[17.6,20.6]);Ni=lambda y:No(y)-2.2
def box(x0,x1,y0,y1,z0,z1):return MM.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def band(f,g,a,b,achse=0,n=60):
    u=np.linspace(a,b,n);p,q=np.c_[u,f(u)],np.c_[u,g(u)][::-1];P=np.vstack([p,q]);return poly(P if achse==0 else P[:,::-1])
def quer(P,y0,y1):return poly(P).extrude(y1-y0).rotate([90,0,0]).translate([0,y1,0])   # Profil in x/z, entlang y gezogen
RT=7.6;UN=-8.5
# --- Ringmauer mit Bruestung und Zinnen
ost,west,nord=band(Eo,Ei,-21.2,17.6),band(Wo,Wi,-21.5,20.6),band(No,Ni,-17,9.4,1);ring=ost+west+nord
grau=[ring.extrude(RT-UN).translate([0,0,UN])]
for f,s,a,b,ax in((Eo,1,-9.2,17.6,0),(Wo,-1,-9.2,20.6,0),(No,-1,-17.,9.4,1)):
    st=band(f,lambda u,f=f,s=s:f(u)+s*.62,a,b,ax);grau.append(st.extrude(1.0).translate([0,0,RT-.05]))
    for u in np.arange(np.ceil(a/3)*3,b-.5,3.):
        e=min(u+1.75,b);grau.append(band(f,lambda q,f=f,s=s:f(q)+s*.62,u,e,ax,6).extrude(1.95).translate([0,0,RT-.05]))
# --- Palas: Hofwand, Giebel, Pultdach an der Schildmauer
TR,ZT,FI,ZF=-9.0,8.0,-18.6,15.16;stg=(ZF-ZT)/(TR-FI);dz=lambda x:ZT+(TR-x)*stg
pal=band(lambda x:Eo(x),lambda x:Wo(x),-19.4,-9.45)
hofw=box(-11.35,-9.45,-9.2,13.9,UN,12)
klotz=quer([(-9.45,UN),(-9.45,dz(-9.45)-.42),(-19.4,dz(-19.4)-.42),(-19.4,UN)],-13,18)^pal.extrude(40).translate([0,0,-15])
innen=quer([(-11.35,-15),(-11.35,5.0),(-19.6,13.0),(-19.6,-15)],-13,18)^band(Ei,Wi,-19.6,-11.35).offset(-.0).extrude(40).translate([0,0,-15])
aussen=(band(Eo,Wo,-19.4,-9.45)-band(Ei,Wi,-19.6,-9.45)).extrude(RT-.5-UN).translate([0,0,UN])
grau+=[klotz-innen]
# Dach: Ziegelreihen als Saegezahn, Laengsfugen versetzt
L_=np.hypot(TR-FI,ZF-ZT);n=24;d=np.array([FI-TR,ZF-ZT])/L_;nn=np.array([-d[1],d[0]]);nn=nn if nn[1]>0 else -nn;p0=np.array([TR,ZT]);pr=[]
for i in range(n):a,b=i*L_/n,(i+1)*L_/n;pr+=[p0+d*a+nn*.10,p0+d*b+nn*.0]
unten=[(FI,ZF-.45),(TR,ZT-.45)];dach=quer(pr+unten,-14,19);fu=[]
rot=np.array([[d[0],0,nn[0]],[0,1,0],[d[1],0,nn[1]]])
for i in range(n):
    for y in np.arange(-19.22,19,.62)+(i%2)*.31:
        c=box(i*L_/n+.02,(i+1)*L_/n,y-.05,y+.05,-.05,.3);fu.append(c.transform(np.c_[rot,[TR,0,ZT]] if np.linalg.det(rot)>0 else np.c_[rot@np.diag([1,-1,1]),[TR,0,ZT]]))
dach=dach-ver(fu);dach=dach^band(lambda x:Eo(x)-.4,lambda x:Wo(x)+.4,-19.4,-8.0).extrude(40).translate([0,0,-10])
schwarz=[dach]
# Fenster der Hofwand mit dunklem Grund, Eingang, Aussentreppe
def bogen(cy,b,z0,h,x0,x1):
    r=b/2;a=np.linspace(0,np.pi,15);P=np.r_[[(cy-r,z0),(cy+r,z0)],np.c_[cy+r*np.cos(a),z0+h-r+r*np.sin(a)]];c=poly(P).extrude(x1-x0);return c.transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
weg=[]
for y in(-5.0,-1.6,3.6,8.8):
    for z,hh in((2.7,1.5),(6.0,1.35)):
        for s in(-.5,.5):weg.append(bogen(y+s,.72,z,hh,-10.0,-9.3));schwarz.append(bogen(y+s,.72,z,hh,-10.25,-9.95))
weg.append(bogen(12.02,1.45,1.70,2.3,-10.0,-9.3));schwarz.append(bogen(12.02,1.45,1.70,2.3,-10.25,-9.95))
tr=[(5.9,UN)];m=17
for i in range(m):zz=-2.4+4.1*(i+1)/m;tr+=[(5.9+5.2*i/m,zz),(5.9+5.2*(i+1)/m,zz)]
tr+=[(12.95,1.70),(12.95,UN)];treppe=poly(tr).extrude(1.35).transform(np.array([[0,0,1,-9.75],[1,0,0,0],[0,1,0,0]],float));schwarz.append(treppe)
schwarz.append(box(-8.72,-8.40,11.1,12.95,1.5,2.6))
# --- Wehrgang auf der Schildmauer
x0,x1,y0,y1,z=-22.1,-18.25,-8.4,15.3,15.5;xm=(x0+x1)/2
g=box(x0,x1,y0,y1,z,z+2.5);nut=[]
for i,y in enumerate(np.arange(y0+.45,y1-.2,.45)):nut+=[box(x0-.1,x0+.07,y-.05,y+.05,z-1,z+3),box(x1-.07,x1+.1,y-.05,y+.05,z-1,z+1.05)]
for y in np.arange(y0+1.2,y1-.5,2.37):nut+=[box(x0-.1,x0+.35,y-.16,y+.16,z+.95,z+1.75),box(x1-.35,x1+.1,y-.9,y+.9,z+1.1,z+2.05)]
for x in np.arange(x0+.45,x1-.2,.45):nut+=[box(x-.05,x+.05,y0-.1,y0+.07,z-1,z+3),box(x-.05,x+.05,y1-.07,y1+.1,z-1,z+3)]
g=g-ver(nut);k=8;zt,zf=z+2.1,z+4.35;e0,e1=x0-.5,x1+.5;P=[(e0,zt-.15)]
for i in range(k):a,b=i/k,(i+1)/k;P+=[(e0+(xm-e0)*a,zt+(zf-zt)*a+.12),(e0+(xm-e0)*b,zt+(zf-zt)*b)]
R=[(e1,zt-.15)]
for i in range(k):a,b=i/k,(i+1)/k;R+=[(e1+(xm-e1)*a,zt+(zf-zt)*a+.12),(e1+(xm-e1)*b,zt+(zf-zt)*b)]
schwarz+=[g,quer(P+R[::-1],y0-.35,y1+.35),box(-19.4,x1,y0+.4,y1-.4,14.2,z+.2)]
# --- Stall an der Nordmauer
sx,sy0,sy1,sz=12.,-12.6,-3.2,-2.5;tief=16.9
st=quer([(sx,UN),(sx,sz+3),(tief,sz+5.2),(tief,UN)],sy0,sy1);nut=[box(sx-.1,sx+.07,y-.05,y+.05,-9,9) for y in np.arange(sy0+.45,sy1-.2,.45)]+[box(x-.05,x+.05,a,b,-9,9) for x in np.arange(sx+.45,16,.45) for a,b in((sy0-.1,sy0+.07),(sy1-.07,sy1+.1))]+[box(sx-.1,sx+.4,-8.8,-7.0,-9,sz+2.3)]
sl=(5.2-3)/(tief-sx);P=[];k=9;e0=sx-.6
for i in range(k):a,b=e0+(tief-e0)*i/k,e0+(tief-e0)*(i+1)/k;P+=[(a,sz+3+(a-sx)*sl+.42),(b,sz+3+(b-sx)*sl+.30)]
sd=quer(P+[(tief,sz+5.15),(e0,sz+2.95-.6*sl)],sy0-.4,sy1+.4);schwarz+=[(st-ver(nut)),sd]
# --- Negativ der Ruine: Hoehenfeld von oben, damit nichts beim Aufsetzen haengt
sc=o3d.t.geometry.RaycastingScene()
for n_ in'WGS':t=trimesh.load(Q+'f/'+n_+'.ply');sc.add_triangles(o3d.core.Tensor(np.asarray(t.vertices,'f4')),o3d.core.Tensor(np.asarray(t.faces,'u4')))
h=.125;gx,gy=np.arange(-102,102.01,h),np.arange(-88,88.01,h);GX,GY=np.meshgrid(gx,gy,indexing='ij');t=sc.cast_rays(o3d.core.Tensor(np.stack([GX,GY,GX*0+200,GX*0,GX*0,GX*0-1],-1).astype('f4')))['t_hit'].numpy();H=np.where(np.isfinite(t),200-t,0)
disk=lambda r:np.hypot(*np.mgrid[-int(r/h):int(r/h)+1,-int(r/h):int(r/h)+1])*h<=r+1e-6
H=nd.grey_dilation(H,footprint=disk(LUFT))+LZ
fuss=CS.batch_boolean([ring,pal,CS([[(sx,sy0),(tief,sy0),(tief,sy1),(sx,sy1)]]),CS([[(-9.75,5.9),(-8.4,5.9),(-8.4,12.95),(-9.75,12.95)]]),CS([[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]])],U).scale([K,K]).translate(TX[:2])
from matplotlib.path import Path
fm=np.zeros(H.shape,bool)
for c in fuss.to_polygons():c=np.asarray(c);q=Path(c).contains_points(np.c_[GX.ravel(),GY.ravel()]).reshape(H.shape);fm^=q
Hi=np.where(fm,H,400.);cl=nd.grey_erosion(nd.grey_dilation(Hi,footprint=disk(FIN)),footprint=disk(FIN));cl=cl[tuple(nd.distance_transform_edt(cl>399,return_indices=True)[1])];H=np.where(fm,np.maximum(H,np.minimum(cl,150)),H)
# Rand: knapp neben dem Grundriss gilt derselbe Wert wie innen, sonst entstehen Zacken
ab,ix=nd.distance_transform_edt(~fm,return_indices=True);H=np.where((~fm)&(ab*h<1.2),np.maximum(H,H[ix[0],ix[1]]),H)
H=np.maximum(H,nd.gaussian_filter(H,.35/h))
H=H[::2,::2];gx,gy=gx[::2],gy[::2];a,b=H.shape;GX,GY=np.meshgrid(gx,gy,indexing='ij');v=np.vstack([np.c_[GX.ravel(),GY.ravel(),H.ravel()],np.c_[GX.ravel(),GY.ravel(),np.full(a*b,-30.)]]);i=np.arange(a*b).reshape(a,b)
q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);F=[q[:,[0,1,2]],q[:,[0,2,3]],q[:,[0,2,1]]+a*b,q[:,[0,3,2]]+a*b]
rd=np.r_[i[:,0],i[-1,1:],i[-2::-1,-1],i[0,-2:0:-1]];r2=np.roll(rd,-1);F+=[np.c_[rd,rd+a*b,r2+a*b],np.c_[rd,r2+a*b,r2]]
N=MM(mf.Mesh64(v,np.vstack(F).astype('u8')));print('Negativ',N.status().name,round(N.volume()/1000));N=N if N.volume()>0 else None
# --- Quaderfugen wie an der Ruine; S: Koerper, an deren Beruehrflaechen keine Fugen liegen
def h1(a,b):return np.modf(np.abs(np.sin(a*127.1+b*311.7)*43758.5453))[0]
def fugen(W,S):
    W=W.simplify(.01).refine_to_length(.42);t=X(W);v,n=np.asarray(t.vertices).copy(),np.asarray(t.vertex_normals);p=(v-TX)/K;z=p[:,2];sg=np.where(np.abs(n[:,0])>np.abs(n[:,1]),p[:,1],p[:,0])
    zz=z/.86;pr=np.floor(zz);sp=.5+.14*(h1(pr,3.)-.5);fz=zz-pr;o_=(fz>sp)*1.;re=pr*2+o_;hr=.86*np.where(o_>0,1-sp,sp);ry=np.where(o_>0,fz-sp,fz)*.86;w=.62+.42*h1(re,7.);ux=sg/w+h1(re,1.)*9;i_=np.floor(ux);fx=(ux-i_)*w
    d=np.minimum(np.minimum(fx,w-fx),np.minimum(ry,hr-ry));fuge=1-np.clip((d-.022)/.05,0,1);bos=-h1(i_,re+5.)*.03
    nah=cKDTree(X(S.refine_to_length(.6)).vertices).query(v,distance_upper_bound=.7,workers=6)[0]<.7
    v+=n*((-.062*fuge+bos)*np.clip((.75-np.abs(n[:,2]))/.2,0,1)*(~nah)*K)[:,None];W=MM(mf.Mesh64(v,np.asarray(t.faces,'u8')));print('Fugen',W.status().name,W.num_tri());return W
