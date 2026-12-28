# Druckmodell 1: Burgruine, 200 mm lang (1:240), drei Farben. Aufruf: druck_burg.py <Ordner mit W,G,S.ply aus v3_druckmodell.py> <Ausgabeordner>
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from druck_teile import *
from scipy.spatial import ConvexHull
Q,Z=sys.argv[1]+'/',sys.argv[2]+'/';W,G,S=[L(trimesh.load(Q+n+'.ply')) for n in'WGS'];k=200/240.
v=X(S).vertices;b=v[v[:,2]<.01][:,:2];K=b[ConvexHull(b).vertices]*k;mx,my=(K.max(0)+K.min(0))/2
W,G=[m.scale([k]*3).translate([-mx,-my,5]) for m in(W,G)];K=K-[mx,my];S=CS([K]).extrude(5*(1+k));h0=5*(1+k);print('Sockelhoehe',round(h0,2))
# Wappen: waagerechtes Beet im Burghof, Oberkante zur Schildmauer
cx,cy,H=-1.5*k-mx,3*k-my,50.
sch,rd,ho=[c.rotate(90).translate([cx,cy]) for c in wappen(H,1.6,.95)]
gt=X(G);gv=gt.vertices[gt.vertex_normals[:,2]>.3];r=gv[(abs(gv[:,0]-cx)<H/2)&(abs(gv[:,1]-cy)<21)];z=np.percentile(r[:,2],93)+.1;print('Beet z',z.round(2),'Gelaende',r[:,2].min().round(1),r[:,2].max().round(1))
z=np.round((z-.2)/.16)*.16+.2
frei=sch.offset(.0).extrude(12).translate([0,0,z-1.6]);G=G-frei;W=W-frei
S2=(sch-rd-ho).extrude(1.6).translate([0,0,z-1.6]);W2=(rd+ho).extrude(1.6+.96).translate([0,0,z-1.6])
# saeubere Boeschung, falls das Gelaende tiefer liegt
G=G+(sch.offset(2.2,mf.JoinType.Round).extrude(1.4,scale_top=(1,1)).translate([0,0,z-1.9])-frei-W-S-W2)
# Schrift vorn (Nordseite) und Einlage unten
i=int(np.argmin(np.hypot(K[:,0]-K[:,0].max(),K[:,1])));T=umlauf(text('BURG BLANKENHORN',5.0),K,i,2.1,-.8,.7)
E=unterseite([('BURGRUINE',7,57,0),('BLANKENHORN',10,41,0),('Eibensbach im Stromberg',4.6,-34,.05),('erbaut um 1220–1235',4.6,-43,.05),('1241 erstmals genannt',4.6,-52,.05),('Maßstab 1 : 240',4.0,-63,.05)],4,56) if 0 else None
E=unterseite([('BURGRUINE',6,46,0),('BLANKENHORN',9,31,0),('Eibensbach im Stromberg',4.4,-39,.05),('erbaut um 1220–1235',4.4,-48,.05),('1241 erstmals genannt',4.4,-57,.05),('Maßstab 1 : 240',3.6,-66,.05)],-3,54).rotate([0,0,0])
S=S-T-E;W=W+W2+T+E;S=S+S2;G=G-W-S
G=max(G.decompose(),key=lambda c:c.volume());W=ver([c for c in W.decompose() if c.volume()>.3])
P=[W,G,S]=[m.simplify(.008) for m in (W,G,S)]
for n,m in zip('WGS',P):t=X(m);t.export(Q+'f/'+n+'.ply');print(n,m.status().name,m.num_tri(),'cm3',round(m.volume()/1000,1),t.is_watertight,t.bounds.round(1).tolist())
A=W+G+S;c=A.decompose();print('Teile',len(c),'groesstes',round(max(q.volume() for q in c)/1000,1),'Rest mm3',round(sum(q.volume() for q in c)-max(q.volume() for q in c),3))
print('Ueberschneidung mm3',[round((a^b).volume(),4) for a,b in((W,G),(W,S),(G,S))])
A=max(c,key=lambda q:q.volume());t=X(A.simplify(.008));t.export(Z+'Burgruine_200mm_einfarbig.stl');dreimf(Z+'Burgruine_200mm_3farbig.3mf',P,'Burgruine Blankenhorn');print('gesamt',t.is_watertight,t.extents.round(1))
