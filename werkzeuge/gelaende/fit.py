import numpy as np,trimesh,os
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize
Q=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','quellen','')
d=np.load(Q+'dgm1_4km.npz');H=d['H']
g=trimesh.load('2_Gelaende_mittelgrau.ply');n=g.face_normals;c=g.triangles_center/5+[0,0,-9.0909];a=g.area_faces
k=(n[:,2]>.6)&(c[:,2]>-8)
c=c[k];rng=np.random.default_rng(0);c=c[rng.choice(len(c),9000,p=a[k]/a[k].sum())]
def uv(p,th,ox,oy):
    s,co=np.sin(th),np.cos(th);return ox+p[:,0]*s-p[:,1]*co, oy+p[:,0]*co+p[:,1]*s
def res(q):
    E,N=uv(c,q[0],q[1],q[2]);h=map_coordinates(H,[N-5430000.5,E-497000.5],order=1);r=h-c[:,2];return r-np.median(r),np.median(r)
def f(q):r,_=res(q);return np.mean(np.minimum(np.abs(r),1.5))
best=[]
for th in np.radians(np.arange(5,50,5)):
    for ox in range(499330,499366,5):
        for oy in range(5432056,5432092,5):best.append((f((th,ox,oy)),th,ox,oy))
best.sort();print([(round(b[0],3),round(np.degrees(b[1])),b[2],b[3]) for b in best[:6]])
sol=min((minimize(f,b[1:],method='Nelder-Mead',options=dict(xatol=1e-3,fatol=1e-4,initial_simplex=np.array(b[1:])+np.array([[0,0,0],[.08,0,0],[0,3,0],[0,0,3]]))) for b in best[:8]),key=lambda s:s.fun)
r,m=res(sol.x);print('Fehler',sol.fun,'Peilung',np.degrees(sol.x[0]),sol.x[1:],'dz',m,'Quantile',np.percentile(np.abs(r),[50,80,95]))
np.save(Q+'lage_utm.npy',np.r_[sol.x,m])
for nme,p in(('SW',(-22,15.4)),('SO',(-21.4,-8.1)),('NO',(17.5,-17)),('NWende',(3,14.6))):print(nme,[round(v[0],1) for v in uv(np.array([p]),*sol.x)])
