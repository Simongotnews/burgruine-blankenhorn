# Backt Gelaende, Scan, fehlende Steine, Wappenrelief und Karte in eine komprimierte Binaerdatei
import numpy as np,trimesh,json,sys,gzip,open3d as o3d,fast_simplification as fs
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from pyproj import Transformer
import os;O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','');Q=O+'quellen/';out=sys.argv[1]
H=np.load(Q+'dgm1_4km.npz')['H'];th,ox,oy,z0=np.load(Q+'lage_utm.npy');s,c=np.sin(th),np.cos(th)
blob=[];meta={}
def put(n,a):
    a=np.ascontiguousarray(a);off=sum(len(b) for b in blob);pad=-off%4;blob.append(b'\0'*pad);meta[n]=[off+pad,a.size,a.dtype.str[1:]];blob.append(a.tobytes())
hu=lambda E,N:nd.map_coordinates(H,[np.clip(N-5430000.5,0,3999),np.clip(E-497000.5,0,3999)],order=1)
# --- Gelaende: Tensorgitter, 1 m an der Burg, nach aussen groeber
def axis(lo,hi,o):
    p=list(np.arange(-70,71,1.))
    for sg,lim in((1,hi-o),(-1,o-lo)):
        x=70.;st=1.;l=[]
        while x+st<lim-1:x+=st;l.append(sg*x);st*=1.038
        l.append(sg*(lim-1));p+=l
    return np.array(sorted(p))
ax,ay=axis(497000,501000,ox),axis(5430000,5434000,oy);E,N=np.meshgrid(ax+ox,ay+oy)
sm=nd.gaussian_filter(H,6);d=np.hypot(E-ox,N-oy);w=np.clip((d-250)/500,0,1);h=hu(E,N)*(1-w)+nd.map_coordinates(sm,[np.clip(N-5430000.5,0,3999),np.clip(E-497000.5,0,3999)],order=1)*w-z0
put('ax',ax.astype('f4'));put('ay',ay.astype('f4'));put('h',h.astype('f4'));print('Gelaende',h.shape,h.min(),h.max())
# --- Karte
T=Transformer.from_crs(4326,25832,always_xy=True);els=json.load(open('osm.json'))['elements'];R=1000;k=R/4000
def px(g):
    x,y=T.transform([p['lon'] for p in g],[p['lat'] for p in g]);return np.c_[(np.array(x)-497000)*k,(5434000-np.array(y))*k]
M={n:Image.new('L',(R,R),0) for n in('wald','feld','wein','weg','bach')};D={n:ImageDraw.Draw(i) for n,i in M.items()};B=[];paths=[]
for e in els:
    t=e['tags'];cl='wald' if t.get('landuse')=='forest' or t.get('natural')=='wood' else 'wein' if t.get('landuse')=='vineyard' else 'feld' if t.get('landuse') in('farmland','meadow','orchard') else None
    if e['type']=='relation' and cl:
        for role,v in(('outer',255),('inner',0)):
            segs=[[(p['lon'],p['lat']) for p in m['geometry']] for m in e['members'] if m.get('role')==role and m.get('geometry')]
            while segs:
                r=segs.pop()
                while r[0]!=r[-1]:
                    j=next((i for i,q in enumerate(segs) if r[-1] in(q[0],q[-1])),None)
                    if j is None:break
                    q=segs.pop(j);r+=q[1:] if q[0]==r[-1] else q[::-1][1:]
                D[cl].polygon([tuple(p) for p in px([dict(lon=a,lat=b) for a,b in r])],fill=v)
    elif e['type']=='way' and e.get('geometry'):
        g=px(e['geometry'])
        if cl:D[cl].polygon([tuple(p) for p in g],fill=255)
        if 'building' in t:
            q=g[:-1]/k;m=q.mean(0);u=np.diff(g/k,axis=0);l=np.hypot(*u.T);j=l.argmax();a=np.arctan2(-u[j,1],u[j,0]);dd=(q-m)@np.array([[np.cos(a),-np.sin(a)],[-np.sin(a),-np.cos(a)]]).T
            ex=np.ptp(dd,0);B.append([m[0]+497000-ox,5434000-m[1]-oy,a,*np.clip(ex,2,60)])
        if 'highway' in t:D['weg'].line([tuple(p) for p in g],fill=255,width=2 if t['highway'] in('secondary','tertiary','residential') else 1)
        if 'waterway' in t:D['bach'].line([tuple(p) for p in g],fill=255,width=1)
B=np.array(B,'f4');B=np.c_[B,hu(B[:,0]+ox,B[:,1]+oy)-z0].astype('f4');put('haus',B);print('Haeuser',len(B),{n:round(np.asarray(i).mean()/255,3) for n,i in M.items()})
put('karte',np.stack([np.asarray(M['wald']),np.maximum(np.asarray(M['feld']),0),np.maximum(np.asarray(M['weg']),0),np.maximum(np.asarray(M['wein']),0)],-1).astype('u1'))
# --- Scan
W=trimesh.load('1_Mauerwerk_hellgrau.ply');G=trimesh.load('2_Gelaende_mittelgrau.ply');zz=np.array([0,0,-9.0909])
Wv=W.vertices/5+zz;gn=G.vertex_normals;gv=G.vertices/5+zz;gv=gv[gn[:,2]>.5];gt=cKDTree(gv[:,:2])
sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(Wv.astype('f4')),o3d.core.Tensor(np.asarray(W.faces).astype('u4')))
v,f=fs.simplify(Wv.astype('f4'),np.asarray(W.faces),target_count=330000)
gz=gv[gt.query(v[:,:2])[1],2];low=v[:,2]-gz<.22;v=v.copy();v[low,2]-=.9;print('Scan',len(v),len(f),'abgesenkt',low.sum())
m=trimesh.Trimesh(v,f,process=False);n=m.vertex_normals;rng=np.random.default_rng(3);hit=np.zeros(len(v));K=40
for i in range(K):
    r=rng.normal(size=(len(v),3));r/=np.linalg.norm(r,axis=1)[:,None];r=r+n*1.0;r/=np.linalg.norm(r,axis=1)[:,None]+1e-9
    t=sc.cast_rays(o3d.core.Tensor(np.c_[v+n*.06,r].astype('f4')))['t_hit'].numpy();hit+=np.clip(t/3.5,0,1)
ao=(hit/K*255).astype('u1');lo,hi=v.min(0),v.max(0);put('sv',np.c_[((v-lo)/(hi-lo)*65535).round(),np.zeros(len(v))].astype('u2'))
# Mauerart je Punkt: [Vertiefung (Fuge), Bruchstein, Aussenseite, frei]
kt=cKDTree(v);nb=kt.query_ball_point(v,.24,workers=4);ce=np.array([v[q].mean(0) for q in nb]);fu=np.einsum('ij,ij->i',ce-v,n);nb2=kt.query(v,24,distance_upper_bound=.6,workers=4)[1];nn=np.vstack([n,[0,0,0]]);gl=np.linalg.norm(nn[nb2].mean(1),axis=1)
Eo=np.interp(v[:,0],[-21.4,-18,-14,-8,1.5,17.5],[-8.1,-9.4,-10.7,-11.6,-12.8,-17.0]);Ei=np.interp(v[:,0],[-22,-18,-10,2,17.5],[-5.7,-6.8,-8.9,-10.9,-14.8]);WO=np.interp(v[:,0],[-22,-18,-10,-8,-7,0,3,20.5],[15.2,15.55,16.15,16.1,15.7,15.2,14.6,9.4])
aus=(np.abs(v[:,1]-Eo)<.45)|(np.abs(v[:,1]-WO)<.45)|(v[:,0]<-21.2)|(v[:,0]>17.0);hw=(v[:,0]>-12.6)&(v[:,0]<-8.)&(v[:,1]>-9)&(v[:,1]<12.8);ob=(v[:,1]<Ei+.9)&(v[:,1]>Eo+.5)&(v[:,0]>-13.5)&(v[:,0]<-9)&(v[:,2]>-1.5)
br=np.clip((.93-gl)/.10,0,1);br=np.maximum(br,(hw|ob)*1.);br[aus]*=.35;br=np.array([br[q].mean() for q in nb]);put('sart',np.c_[np.clip(fu/.05*127+128,0,255),br*255,aus*255,np.zeros(len(v))].astype('u1'));print('Bruchstein',br.mean().round(2),'aussen',aus.mean().round(2),'Fuge',np.percentile(fu,[5,50,95]).round(3));put('sf',f.astype('u4'));put('sao',ao);meta['sb']=[lo.tolist(),hi.tolist()]
# --- fehlende Steine
Ein=lambda x:np.interp(x,[-22,-18,-10,2,17.5],[-5.7,-6.8,-8.9,-10.9,-14.8]);Eout=lambda x:np.interp(x,[-21.4,-18,-14,-8,1.5,17.5],[-8.1,-9.4,-10.7,-11.6,-12.8,-17.0])
Wo=lambda x:np.interp(x,[-22,-18,-10,-8,-7,0,3,20.5],[15.2,15.55,16.15,16.1,15.7,15.2,14.6,9.4]);Wi=lambda x:np.interp(x,[-19.6,-10,-6,-4.5,3,18.4],[12.8,13.5,13.6,12.4,11.6,7.2])
No=lambda y:np.interp(y,[-17,9.4],[17.6,20.6]);Ni=lambda y:No(y)-2.2
C=[]
def occ(p):return sc.compute_occupancy(o3d.core.Tensor(p.astype('f4').reshape(-1,3))).numpy().reshape(p.shape[:-1])
HR=.42
def wall(name,U,fo,fi,ax,top,holes=(),cls=1,base=None,seed=0,frei=()):
    r=np.random.default_rng(seed);L=[]
    for lay,(a,b) in enumerate(((0,.5),(.5,1))):
        for row in range(int((top+3.4)/HR)):
            z=-3.4+(row+.5)*HR;u=U[0]-r.uniform(0,.6)
            while u<U[1]:
                l=r.uniform(.5,1.05);uc=u+l/2;u0=max(u,U[0]);u1=min(u+l,U[1]);u+=l
                if u1-u0<.2:continue
                uc=(u0+u1)/2
                if any(x0<uc<x1 and (z<z1-(((uc-(x0+x1)/2)/((x1-x0)/2))**2)*(x1-x0)/2*ar and z>zu) for x0,x1,zu,z1,ar in holes):continue
                if any(u1>x0 and u0<x1 and z+HR/2>zu and z-HR/2<zo for x0,x1,zu,zo in frei):continue   # hier ist der Scan vollstaendig: echte Fensternischen und Tueren nie zusetzen
                P=lambda uu,t:np.array([uu,fo(uu)*(1-t)+fi(uu)*t]) if ax==0 else np.array([fo(uu)*(1-t)+fi(uu)*t,uu])
                q0,q1=P(u0,(a+b)/2),P(u1,(a+b)/2);ct=(q0+q1)/2;dr=q1-q0;yaw=np.arctan2(dr[1],dr[0]);th_=np.linalg.norm(P(uc,0)-P(uc,1))*(b-a)
                L.append([ct[0],ct[1],z,yaw,np.linalg.norm(dr),HR,th_,cls])
    L=np.array(L);ca,sa=np.cos(L[:,3]),np.sin(L[:,3]);S=[]
    for i in(-.3,0,.3):
        for j in(-.3,.3):
            for kz in(-.25,.25):S.append(np.c_[L[:,0]+ca*i*L[:,4]-sa*j*L[:,6],L[:,1]+sa*i*L[:,4]+ca*j*L[:,6],L[:,2]+kz*HR])
    fr=occ(np.stack(S,1)).mean(1);k=fr<.55;L=L[k];g=hu(ox+L[:,0]*s-L[:,1]*c,oy+L[:,0]*c+L[:,1]*s)-z0;L=L[L[:,2]>g-.6];print(name,len(k),'fehlen',len(L));C.append(L)
RT=7.6;PT=8.6
gate=(-8.45,-5.95,-4,.75,.55)
win=lambda cx,z0,h=1.5,w=.7:(cx-w/2,cx+w/2,z0,z0+h,1.)
slit=[(-17.6-.16,-17.6+.16,3.2,4.5,1),(-15.16,-14.84,3.2,4.5,1),(-16.56,-16.24,-1.2,.1,1),(-10.9,-10.3,1.6,3.5,1)]
wall('Ost',(-21.2,17.5),Eout,Ein,0,RT,slit,seed=1,frei=[(-18.3,-11.7,-3.4,5.0)])
wall('West',(-21.5,20.4),Wo,Wi,0,RT,[gate,(-16.6,-15.2,2.3,4.3,.4)],seed=2,frei=[(-16.6,-14.7,1.9,4.4)])
wall('Nord',(-17,9.0),No,Ni,1,RT,cls=2,seed=3)
# Kellertuer: Rundbogen im Rest der Hofwand (Scan: y -2,45..-0,75, heute bis auf 0,5 m verschuettet), hier in voller Hoehe.
# Palaseingang: an der Westmauer, wo die Hofwand unterhalb 5 m nicht verzahnt ist (Scan) und Burgwerk Bild 19 die Fallgatterschiene beschreibt.
KT=(-2.45,-.75,-4,-.1,1.);PE=(11.3,12.75,1.65,4.0,.6)
fw=[win(y+dy,z) for y in(-5.0,-1.6,3.6,8.8) for dy in(-.5,.5) for z in(2.7,6.95)]   # Bruestung 1 m ueber den Boeden 1,70 und 5,95 (Balkenloecher im Scan bei 1,4 / 5,65 / 10,45)
wall('Palas-Hofwand',(-8.6,13.3),lambda y:-9.45+0*np.asarray(y),lambda y:-11.35+0*np.asarray(y),1,PT,[KT,PE]+fw,cls=1,seed=4)
# Giebel auf Ost- und Westmauer, Bruestung mit Zinnen (Annahme)
def extra(U,f,ax,zf,cls,seed,t=.6):
    r=np.random.default_rng(seed);L=[];u=U[0]
    while u<U[1]-.2:
        l=r.uniform(.6,.95);uc=u+l/2;u+=l;p=(np.array([uc,f(uc)]) if ax==0 else np.array([f(uc),uc]));q=(np.array([uc+.1,f(uc+.1)]) if ax==0 else np.array([f(uc+.1),uc+.1]))-p;zs,ze=zf(uc)
        for z in np.arange(zs+HR/2,ze,HR):L.append([p[0],p[1],z,np.arctan2(q[1],q[0]),l,HR,t,cls])
    C.append(np.array(L));print('Aufsatz',len(L))
mer=lambda uc:(RT-.1,RT+(1.9 if (uc%3.0)<1.7 else .95))
extra((-9.2,17.4),lambda x:Eout(x)+.32,0,mer,3,5);extra((-9.2,18.4),lambda x:Wo(x)-.32,0,mer,3,6);extra((-16.6,9.2),lambda y:No(y)-.32,1,mer,3,7)
gb=lambda uc:(7.5,8.1+(-9.4-uc)*.737)   # Pultdach an der Schildmauer: die Balkenreihe bei 10,45 laege ausserhalb eines Satteldachs
extra((-18.5,-9.4),lambda x:(Eout(x)+Ein(x))/2,0,gb,2,8,1.3);extra((-18.5,-9.4),lambda x:(Wo(x)+Wi(x))/2,0,gb,2,9,1.3)
# Gewaende und Bogen der Kellertuer
K_=[]
for x in(-9.75,-10.4,-11.05):
    for y in(-2.66,-.54):
        for z in np.arange(-2.7,-.95,HR):K_.append([x,y,z,0,.63,HR,.42,1])
    for w_ in np.linspace(0,np.pi,9):K_.append([x,-1.6+1.02*np.cos(w_),-.95+1.02*np.sin(w_),0,.63,.34,.36,1])
C.append(np.array(K_))
C=np.vstack(C).astype('f4');put('stein',C);print('Steine',len(C))
# Ruinenhoehe entlang x/y fuer Verfall: hoechster Scanpunkt je 0.5 m
# --- Futtermauer (Verlauf aus DGM)
P=np.array([[366.5,5432066],[366,5432052.5],[360.5,5432043.2],[334.5,5432043.2],[327.5,5432050.5],[327,5432062]]);P[:,0]+=np.where(P[:,0]<1000,499000,0);F=[]
P=P[1:-1]
for a,b in zip(P[:-1],P[1:]):
    n_=max(2,int(np.linalg.norm(b-a)/.8))
    for t in np.linspace(0,1,n_,endpoint=False):F.append(a+(b-a)*t)
F=np.array(F+[P[-1]]);cen=np.array([347,5432060.])+[499000,0];o_=[]
for p in F:
    dv=(p-cen)/np.linalg.norm(p-cen);l=np.linspace(-4,5,46);hh=hu(p[0]+dv[0]*l,p[1]+dv[1]*l)-z0;g=np.diff(hh);i=np.argmin(np.convolve(g,np.ones(5),'same'));a,b=max(0,i-6),min(45,i+7);o_.append([p[0]+dv[0]*l[a]-ox,p[1]+dv[1]*l[a]-oy,hh[a],p[0]+dv[0]*l[b]-ox,p[1]+dv[1]*l[b]-oy,hh[b]])
F=np.array(o_);F=nd.gaussian_filter1d(nd.median_filter(F,(7,1)),1.5,axis=0);print('Futtermauer Hoehe',np.round(F[::8,2]-F[::8,5],1));put('futter',F.astype('f4'))
# --- Wappen: Schild 9 x 11 m, 5 cm Raster
r=20;ss=3;w_,h_=int(11*r*ss),int(13*r*ss);I=Image.new('L',(w_,h_),0);Dw=ImageDraw.Draw(I);q=r*ss
def shield(m):
    p=[(5.5-4.5+m,1+m),(5.5+4.5-m,1+m)];a=np.linspace(0,1,40)
    R_=[(5.5+(4.5-m)*np.cos(t*np.pi/2)**.75,5.2+(6.8-m*1.3)*np.sin(t*np.pi/2)**1.05) for t in a];Lf=[(11-x,y) for x,y in R_[::-1]];return [(x*q,y*q) for x,y in p+R_+Lf]
Dw.polygon(shield(0),fill=235);Dw.polygon(shield(.32),fill=40)
def horn(cx,cy,sz,D_=Dw):
    t=np.linspace(0,1,60);x=cx+sz*(-1.0+2.0*t);y=cy+sz*(.05+.62*np.sin(np.pi*t*.92)-.30*t**2.2-.18*(1-t));w=sz*(.045+.25*t**1.5)
    dx,dy=np.gradient(x),np.gradient(y);n=np.hypot(dx,dy);a=np.c_[x-dy/n*w,y+dx/n*w];b=np.c_[x+dy/n*w,y-dx/n*w]
    e=[(sz*.95*np.cos(k)*1+cx,cy-sz*.12+sz*.52*np.sin(k)) for k in np.linspace(np.pi*1.06,np.pi*1.94,50)]
    D_.line([(u*q,v*q) for u,v in e],fill=170,width=int(.13*q),joint='curve')
    D_.polygon([(u*q,v*q) for u,v in np.r_[a,b[::-1]]],fill=255)
    for j in(3,17,38,56):
        D_.line([tuple(a[j]*q),tuple(b[j]*q)],fill=120,width=int(.12*q))
horn(5.5,3.25,2.45);horn(5.5,5.95,2.3);horn(5.5,8.45,1.7)
A=np.asarray(I.resize((w_//ss,h_//ss),Image.LANCZOS),'f4');A=nd.gaussian_filter(A,.9);msk=Image.new('L',(w_,h_),0);ImageDraw.Draw(msk).polygon(shield(-.12),fill=255);msk=nd.gaussian_filter(np.asarray(msk.resize((w_//ss,h_//ss)),'f4'),1.5)
Image.fromarray(np.uint8(np.clip(A,0,255))).save('wappen.png');put('wap',A.clip(0,255).astype('u1'));put('wmask',msk.clip(0,255).astype('u1'));meta['wsize']=[A.shape[1],A.shape[0]]
meta.update(th=float(th),z0=float(z0));data=b''.join(blob);open(out+'.bin.gz','wb').write(gzip.compress(data,9));json.dump(meta,open(out+'.json','w'));print('MB',len(data)/1e6,'gz',len(gzip.compress(data,6))/1e6)
