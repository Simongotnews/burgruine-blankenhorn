# v2 -> v3: Fensterkammern, Burgtor, Kellerbogen nach Burgwerk-Massen als saubere Koerper, Quader- und Bruchsteinfugen auf den Innenseiten.
# Aufruf: v3_druckmodell.py <Zielordner>. Masse in Metern (Burgkoordinaten), Druck 1:200.
import os,trimesh,numpy as np,manifold3d as mf,sys,time
from scipy.spatial import cKDTree
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','modelle','');lo=-9.0909135;T=sys.argv[1]+'/';K=5.;t0=time.time()
MM=mf.Manifold;U=mf.OpType.Add
def L(t):return MM(mf.Mesh64(np.asarray(t.vertices,'f8'),np.asarray(t.faces,'u8')))
def X(m):q=m.to_mesh64();return trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
def P(p):p=np.asarray(p,float).reshape(-1,3);return np.c_[p[:,:2]*K,(p[:,2]-lo)*K]
hull=lambda p:MM.hull_points(P(p));ver=lambda l:MM.batch_boolean([m for m in l if not m.is_empty()],U)
g=trimesh.load(O+'Scanmodell_1zu200.3mf').geometry;W,G,S=[L(g[k]) for k in sorted(g)];print('geladen',[m.status().name for m in(W,G,S)],[len(m.decompose()) for m in(W,G,S)],W.num_tri())
# --- 1. Fugen auf den Innenseiten
def h1(a,b):return np.modf(np.abs(np.sin(a*127.1+b*311.7)*43758.5453))[0]
W=W.refine_to_length(.34);t=X(W);v,n=np.asarray(t.vertices).copy(),np.asarray(t.vertex_normals);m=np.c_[v[:,:2]/K,v[:,2]/K+lo];print('verfeinert',len(v),round(time.time()-t0))
x,y,z=m.T
Eo=np.interp(x,[-21.4,-18,-14,-8,1.5,17.5],[-8.1,-9.4,-10.7,-11.6,-12.8,-17.0]);Ei=np.interp(x,[-22,-18,-10,2,17.5],[-5.7,-6.8,-8.9,-10.9,-14.8]);Wo=np.interp(x,[-22,-18,-10,-8,-7,0,3,20.5],[15.2,15.55,16.15,16.1,15.7,15.2,14.6,9.4])
aus=(np.abs(y-Eo)<.5)|(np.abs(y-Wo)<.5)|(x<-21.0)|(x>16.9)
kt=cKDTree(v[::6]);gl=np.linalg.norm(n[::6][kt.query(v,20,distance_upper_bound=99,workers=6)[1]].mean(1),axis=1)
hw=(x>-12.6)&(x<-8.)&(y>-9)&(y<12.8);ob=(y<Ei+.9)&(y>Eo+.5)&(x>-13.5)&(x<-9)&(z>-1.5);br=np.where(hw|ob,1.,np.clip((.90-gl)/.12,0,1))
q=np.where(np.abs(n[:,0])>np.abs(n[:,1]),y,x)
zz=z/.86;pr=np.floor(zz);sp=.5+.14*(h1(pr,3.)-.5);fz=zz-pr;o_=(fz>sp)*1.;re=pr*2+o_;hr=.86*np.where(o_>0,1-sp,sp);ry=np.where(o_>0,fz-sp,fz)*.86;w=.62+.42*h1(re,7.);ux=q/w+h1(re,1.)*9;i_=np.floor(ux);fx=(ux-i_)*w
d=np.minimum(np.minimum(fx,w-fx),np.minimum(ry,hr-ry));fuge=1-np.clip((d-.022)/.035,0,1);bos=(h1(i_,re+5.)-.5)*.03
gx,gy=q*1.9+.5*np.sin(z*2.3),z*4.0+.4*np.sin(q*1.7);ix,iy=np.floor(gx),np.floor(gy);a=np.full(len(v),9.);b=a.copy();c_=a*0
for j in(-1,0,1):
    for i in(-1,0,1):
        l=np.hypot(ix+i+.24+.52*h1(ix+i,iy+j)-gx,iy+j+.24+.52*h1(ix+i+17.3,iy+j+17.3)-gy);nn=l<a;b=np.where(nn,a,np.minimum(b,l));c_=np.where(nn,h1(ix+i+9,iy+j+9),c_);a=np.where(nn,l,a)
fb=1-np.clip((b-a-.05)/.16,0,1);tief=np.where(br>.5,-.055*fb+(c_-.5)*.05,-.058*fuge+bos)
zone=np.clip((.75-np.abs(n[:,2]))/.2,0,1)*(~aus);v+=n*(tief*zone*K)[:,None];W=MM(mf.Mesh64(v,np.asarray(t.faces,'u8')));print('Fugen',W.status().name,W.num_tri(),round(time.time()-t0))
# --- 2. Oeffnungen
FU,FT=.075,.075   # Fugenbreite und -tiefe in m = 0,38 mm im Druck
class Fr:
    def __init__(s,o,T_,N):s.o,s.T,s.N=map(np.array,(o,T_,N))
    def __call__(s,u,v,z):u,v,z=np.broadcast_arrays(u,v,z);xy=s.o+u[...,None]*s.T+v[...,None]*s.N;return np.c_[xy.reshape(-1,2),z.ravel()]
def kontur(hw_,z0,zs,ri,n=33):a_=np.linspace(0,np.pi,n);return np.r_[-hw_,-hw_*np.cos(a_),hw_],np.r_[z0,zs+ri*np.sin(a_),z0]
def loft(F,k1,v1,k2,v2):return hull(np.r_[F(k1[0],v1,k1[1]),F(k2[0],v2,k2[1])])
def box(F,u0,u1,v0,v1,a_,b_):return hull(F(*[np.array(q_).ravel() for q_ in np.meshgrid([u0,u1],[v0,v1],[a_,b_])]))
def keil(F,hw_,zs,ri,rb,w_,va,vb):   # Fuge zwischen zwei Keilsteinen
    p=[];cx,cz=-np.cos(w_),np.sin(w_);tx,tz=np.sin(w_)*FU/2,np.cos(w_)*FU/2
    for r in(-.04,rb+.02):
        for s in(-1,1):
            for q_ in(va,vb):p.append(F((hw_+r)*cx+s*tx,q_,zs+(ri+r)*cz+s*tz))
    return hull(np.concatenate(p))
def rahmen(F,hw_,z0,zs,ri,rb,v,rein,nk):   # Fugen von Bogen und Gewaende auf einer Ansichtsflaeche
    a_,b_=sorted((v-rein*.12,v+rein*FT));r=[keil(F,hw_,zs,ri,rb,np.pi*i/nk,a_,b_) for i in range(nk+1)]
    for sg in(-1,1):
        n_=max(2,round((zs-z0)/.46))
        for i in range(1,n_):zf=z0+(zs-z0)*i/n_;r.append(box(F,*sorted((sg*(hw_-.04),sg*(hw_+rb+.02))),a_,b_,zf-FU/2,zf+FU/2))
    return r
weg,dazu,fug=[],[],[]
def kammer(cx,a_,c,hw_,z0,top,zb,zt):
    l=np.hypot(1,a_);F=Fr([cx,a_*cx+c],[1/l,a_/l],[a_/l,-1/l]);D=(-.3089*F.o[0]-15.004-F.o[1])/(F.N[1]+.3089*F.N[0]);zs=top-hw_;li=zt+.11
    dazu.append(loft(F,kontur(hw_+.33,z0-.12,zs,hw_+.33),-.07,kontur(hw_+.33,z0-.12,zs,hw_+.33),D-.3));dazu.append(box(F,-.62,.62,D-.7,D+.05,zb-.5,zt+.45))
    weg.append(loft(F,kontur(hw_,z0,zs,hw_),-.3,kontur(hw_,z0,zs,hw_),0));weg.append(loft(F,kontur(hw_,z0,zs,hw_),0,kontur(.43,z0+.25,li-.02,.2),1.14));weg.append(box(F,-.43,.43,1.1,min(2.15,D-.5),z0+.25,li))
    s1=kontur(.115,zb,zt-.115,.115);weg.append(loft(F,s1,1.9,s1,D+.4));s2=kontur(.27,zb-.2,zt-.09,.27);weg.append(loft(F,s1,min(2.15,D-.5)+.14,s2,D+.06))
    fug.extend(rahmen(F,hw_,z0,zs,hw_,.33,-.07,1,9));print('Kammer Wandstaerke',round(D,2))
kammer(-16.02,-.2642,-11.322,.935,-1.93,.5,-1.15,.01);kammer(-17.2,-.2762,-11.60,.80,2.72,4.60,3.12,4.28);kammer(-14.62,-.2762,-11.60,.72,2.72,4.52,3.12,4.28)
F=Fr([-7.2,13.40],[1,0],[0,1]);D=2.36;zg=-2.45
dazu.append(loft(F,kontur(1.57,zg-.9,.05,1.05),-.08,kontur(1.57,zg-.9,.05,1.05),1.2));dazu.append(loft(F,kontur(1.62,zg-.9,.12,1.26),1.1,kontur(1.62,zg-.9,.12,1.26),D+.12))
for a_,b_,h_,zs,ri in((-.5,1.3,1.15,.05,.63),(1.2,1.7,1.0,.05,.52),(1.6,D+.6,1.22,.12,.86)):weg.append(loft(F,kontur(h_,zg,zs,ri),a_,kontur(h_,zg,zs,ri),b_))
fug+=rahmen(F,1.15,zg,.05,.63,.42,-.08,1,11)+rahmen(F,1.22,zg,.12,.86,.40,D+.12,-1,11)
fug+=[box(F,s*.56-.07,s*.56+.07,-.1,D+.1,zg-.08,zg+.1) for s in(-1,1)]   # Karrenspuren
F=Fr([-9.40,-1.6],[0,1],[-1,0]);zk=-2.95
dazu.append(loft(F,kontur(1.21,zk-.5,-2.15,1.21),-.05,kontur(1.21,zk-.5,-2.15,1.21),1.0));weg.append(loft(F,kontur(.85,zk,-2.15,.85),-1.2,kontur(.85,zk,-2.15,.85),3.0));fug+=rahmen(F,.85,zk,-2.15,.85,.36,-.05,1,9)
W=W+ver(dazu);W=W-ver(weg);W=W-ver(fug);print('Oeffnungen',W.status().name,round(time.time()-t0))
D_=W.decompose();W=max(D_,key=lambda c:c.volume());print('lose Teile entfernt',len(D_)-1,'mm3',round(sum(c.volume() for c in D_)-W.volume(),1))
W=W-S;W=W.simplify(.02);G=G-W;G=max(G.decompose(),key=lambda c:c.volume())
for n_,m_ in(('W',W),('G',G),('S',S)):t=X(m_);t.export(T+n_+'.ply');print(n_,m_.status().name,m_.num_tri(),'cm3',round(m_.volume()/1000,1),'Masse',t.extents.round(1))
A=W+G+S;Z=A.decompose();print('gesamt Teile',len(Z),[round(c.volume(),2) for c in Z][:6],round(time.time()-t0))
