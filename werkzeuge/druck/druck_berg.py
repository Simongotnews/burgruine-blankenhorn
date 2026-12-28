# Druckmodell 2: Burgberg mit Himmelsleiter, 200 mm lang (1:1000), drei Farben. Aufruf: druck_berg.py <Ordner mit W,G.ply> <Ausgabeordner>
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from druck_teile import *
from scipy import ndimage as nd
from scipy.interpolate import LinearNDInterpolator
Q,Z=sys.argv[1]+'/',sys.argv[2]+'/';D=os.path.dirname(os.path.abspath(__file__))+'/../quellen/';lo=-9.0909135;rng=np.random.default_rng(7)
Hm=np.load(D+'dgm1_4km.npz')['H'];th,ox,oy,z0=np.load(D+'lage_utm.npy');s,c=np.sin(th),np.cos(th);MX,MY=36.,24.   # Mitte im Burgsystem
dgm=lambda x,y:nd.map_coordinates(Hm,[oy+x*c+y*s-5430000.5,ox+x*s-y*c-497000.5],order=1)-z0
g=trimesh.load(Q+'G.ply');v=g.vertices;t=v[(g.vertex_normals[:,2]>.3)&(v[:,2]>8)][::3];gi=LinearNDInterpolator(t[:,:2]/5,t[:,2]/5+lo)
def hoehe(x,y):
    a=dgm(x,y);b=gi(x,y);r=np.maximum(np.abs(x+2.5)/22.5,np.abs(y+.5)/19.);w=np.clip((1.-r)/.18,0,1);return np.where(np.isnan(b),a,a+(np.nan_to_num(b)-a)*w)
B0,SH=-80.,9.   # Sockeloberkante in m, Sockelhoehe mm
u=np.linspace(0,2*np.pi,200,endpoint=False);e=2/3.6;K=np.c_[100*np.sign(np.cos(u))*abs(np.cos(u))**e,85*np.sign(np.sin(u))*abs(np.sin(u))**e]
zt=lambda x,y:hoehe(np.asarray(x,float)+MX,np.asarray(y,float)+MY)-B0+SH    # Drucklage -> Hoehe mm
# Gelaende
gx,gy=np.arange(-102,102.1,.6),np.arange(-87,87.1,.6);nx,ny=len(gx),len(gy);X_,Y_=np.meshgrid(gx,gy);H_=nd.gaussian_filter(zt(X_,Y_),.8);v=np.r_[np.c_[X_.ravel(),Y_.ravel(),H_.ravel()],np.c_[X_.ravel(),Y_.ravel(),np.full(nx*ny,1.)]]
i,j=np.meshgrid(np.arange(nx-1),np.arange(ny-1));a=(j*nx+i).ravel();q=nx*ny;f=[np.c_[a,a+1,a+nx+1],np.c_[a,a+nx+1,a+nx],np.c_[a+q,a+q+nx+1,a+q+1],np.c_[a+q,a+q+nx,a+q+nx+1]]
rand=np.r_[np.arange(nx-1),np.arange(ny-1)*nx+nx-1,(ny-1)*nx+np.arange(nx-1,0,-1),np.arange(ny-1,0,-1)*nx];rn=np.roll(rand,-1);f+=[np.c_[rand,rand+q,rn+q],np.c_[rand,rn+q,rn]]
T=MM(mf.Mesh64(v,np.concatenate(f).astype('u8')));print('Gelaende',T.status().name);G=T^CS([K]).extrude(200).translate([0,0,SH])
# Burg
W=L(trimesh.load(Q+'W.ply')).simplify(.12).scale([.2]*3).translate([-MX,-MY,lo-B0+SH]);print('Burg',W.num_tri(),W.bounding_box())
# Himmelsleiter: Verlauf OSM 38161589, etwa jede sechste Stufe
P=np.array([(112,93),(91,67),(64,31),(41,8)],float)-[MX,MY];l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=46;st=[]
at=lambda d:np.c_[np.interp(d,l,P[:,0]),np.interp(d,l,P[:,1])]
hs=zt(*at(np.linspace(0,l[-1],400)).T);hs=np.maximum.accumulate(hs);hh=lambda d:np.interp(d,np.linspace(0,l[-1],400),hs)
for k in range(n):
    d0,d1=l[-1]*k/n,l[-1]*(k+1)/n;a,b=at([d0,d1]);r=(b-a)/np.hypot(*(b-a));m=np.array([-r[1],r[0]])*1.5;b=b+r*.25;z=hh(d1)+.45;st.append(CS([[a+m*-1,b-m,b+m,a+m]]).extrude(3.2).translate([0,0,z-3.2]))
LT=ver(st)
def weg(pts,w,h=.35):
    pts=np.asarray(pts,float)-[MX,MY];d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))];q=np.arange(0,d[-1],.8);p=np.c_[np.interp(q,d,pts[:,0]),np.interp(q,d,pts[:,1])];r=[]
    c_=linie(p,w).simplify(.02);lift=T.translate([0,0,h]);return (lift-T.translate([0,0,-1.0]))^c_.extrude(200)
WG=[weg([(41,8),(34,16),(30,18),(26,22),(3,30),(-1,23),(-5,17.5)],1.8),weg([(-33,-24),(-30,-24),(0,-28),(20,-31),(37,-30),(45,-25),(49,-19),(49,-9),(47,0),(41,8)],2.0),weg([(3,30),(-45,41),(-70,45)],2.0),weg([(126,76),(112,93),(103,112)],2.4)]
inn=CS([K]).extrude(200);W=W+ver([LT]+WG)^inn
W=W-CS([K*2]).extrude(SH)
# Baeume (Standorte frei gewaehlt)
def kegel(r0,r1,h,z):return MM.cylinder(h,r0,r1,18).translate([0,0,z])
def tanne(h):r=h*.2;return ver([kegel(r,r*.42,h*.42,0),kegel(r*.84,r*.30,h*.36,h*.32),kegel(r*.62,.22,h*.38,h*.62)])
def laub(h):
    r=h*.27;pr=[(0,0),(r*.55,0),(r*.86,h*.24),(r,h*.45),(r*.93,h*.64),(r*.68,h*.83),(r*.32,h*.96),(0,h)];return CS([pr]).revolve(20)
Pk=np.vstack([at(np.linspace(0,l[-1],80))]+[np.asarray(p,float)-[MX,MY] for p in ([(np.interp(q_,[0,1],[x0,x1]),np.interp(q_,[0,1],[y0,y1])) for (x0,y0),(x1,y1) in zip(w_[:-1],w_[1:]) for q_ in np.linspace(0,1,14)] for w_ in ([(41,8),(30,18),(3,30),(-1,23)],[(-33,-24),(0,-28),(37,-30),(49,-19),(47,0),(41,8)],[(3,30),(-45,41),(-70,45)],[(126,76),(112,93),(103,112)]))])
nL=80;bm,pos=[],[]
for _ in range(9000):
    if len(pos)>=210:break
    p=np.array([rng.uniform(-97,97),rng.uniform(-82,82)]);x,y=p+[MX,MY];h=rng.uniform(11,17)
    if (abs(p[0])/95)**3.6+(abs(p[1])/80)**3.6>1:continue
    if -31<x<40 and -27<y<31:continue
    fr=np.hypot(*(Pk[:nL]-p).T).min();fw=np.hypot(*(Pk[nL:]-p).T).min()
    if fr<7.5 or fw<4.8:continue
    if x>38 and abs(y-1)<(22) and x<150 and rng.random()<.8:h*=.72   # Blick von Norden auf die Burg niedriger halten
    if pos and np.min([np.hypot(*(p-o[:2]))-(o[2]+h)*.2 for o in pos])<.7:continue
    pos.append((*p,h));z=float(zt([p[0]],[p[1]])[0])
    b=(tanne if rng.random()<.45 else laub)(h).rotate([0,0,rng.uniform(0,90)]);q_=h*(.2 if len(b.decompose())and b.bounding_box()[3]-b.bounding_box()[0]<h*.44 else .15);fu=MM.cylinder(4,q_*.8,q_*1.0,18).translate([0,0,-3.6]);bm.append((b+fu).translate([p[0],p[1],z-.5]))
print('Baeume',len(pos));G=G+(ver(bm)^inn)-W
# Sockel, Schrift
S=CS([K]).extrude(SH);iN=int(np.argmin(np.hypot(K[:,0]-100,K[:,1])));TX=umlauf(text('HIMMELSLEITER',5.0),K,iN,2.0,-.8,.7);iW=int(np.argmin(np.hypot(K[:,0],K[:,1]-85)));TX=TX+umlauf(text('BURG BLANKENHORN',5.0),K,iW,2.0,-.8,.7)
E=unterseite([('BURG BLANKENHORN',6.6,44,0),('und die Himmelsleiter',5,33,.05),('Eibensbach im Stromberg',4.4,-39,.05),('Stufenweg: 110 m lang, 49 m hoch',4.0,-48,.05),('Gelände: LGL Baden-Württemberg',3.4,-57,.05),('Wege: OpenStreetMap',3.4,-64,.05),('Maßstab 1 : 1000',3.4,-71,.05)],-4,52)
S=S-TX-E;W=W+TX+E;G=G-W-S
G=max(G.decompose(),key=lambda q_:q_.volume());W=ver([q_ for q_ in W.decompose() if q_.volume()>.3])
os.makedirs(Q+'b',exist_ok=True);P3=[W,G,S]=[m.simplify(.008) for m in (W,G,S)]
for n_,m in zip('WGS',P3):t=X(m);t.export(Q+'b/'+n_+'.ply');print(n_,m.status().name,m.num_tri(),'cm3',round(m.volume()/1000,1),t.is_watertight,t.bounds.round(1).tolist())
A=W+G+S;d=A.decompose();print('Teile',len(d),'Rest mm3',round(sum(q_.volume() for q_ in d)-max(q_.volume() for q_ in d),3),'Ueberschneidung',[round((a^b).volume(),3) for a,b in((W,G),(W,S),(G,S))])
A=max(d,key=lambda q_:q_.volume());t=X(A.simplify(.008));t.export(Z+'Burgberg_Himmelsleiter_200mm_einfarbig.stl');dreimf(Z+'Burgberg_Himmelsleiter_200mm_3farbig.3mf',P3,'Burgberg mit Himmelsleiter');print('gesamt',t.is_watertight,t.extents.round(1))
