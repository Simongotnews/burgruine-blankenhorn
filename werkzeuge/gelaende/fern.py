# Fernes Gelände bis Brackenheim und Neipperg: Höhen aus Terrain Tiles (Terrarium, Zoom 12), Wald, Feld, Wein und Ortskerne aus OpenStreetMap.
# Aufruf: fern.py. Schreibt assets/daten/fern.bin.gz und fern.json
import numpy as np,json,gzip,os,glob,math
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from pyproj import Transformer
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','');Q=W+'quellen/'
th,ox,oy,z0=np.load(Q+'lage_utm.npy');A0,A1=-4000,10000;ZF=12
zu=Transformer.from_crs(4326,25832,always_xy=True);ab=Transformer.from_crs(25832,4326,always_xy=True)
# --- Höhen
K={tuple(map(int,os.path.basename(p)[:-4].split('_'))):np.asarray(Image.open(p).convert('RGB'),'f8') for p in glob.glob(Q+'fern/hoehen/*.png')}
x0,y0=min(k[0] for k in K),min(k[1] for k in K);nx,ny=max(k[0] for k in K)-x0+1,max(k[1] for k in K)-y0+1;T=np.zeros((ny*256,nx*256))
for(x,y),a in K.items():T[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
def hoch(e,n):
    lo,la=ab.transform(e+ox,n+oy);s=2**ZF*256;px=(lo+180)/360*s-x0*256-.5;f=np.radians(la);py=(1-np.log(np.tan(f)+1/np.cos(f))/math.pi)/2*s-y0*256-.5;return nd.map_coordinates(T,[py,px],order=1)
g=np.arange(A0,A1+1,100.);E,N=np.meshgrid(g,g);H=hoch(E,N)
D=np.load(Q+'dgm1_4km.npz')['H'];fein=lambda e,n:nd.map_coordinates(nd.uniform_filter(D,25),[np.clip(n+oy-5430000.5,0,3999),np.clip(e+ox-497000.5,0,3999)],order=1)
q=np.arange(-1900,1901,100.);a,b=np.meshgrid(q,q);v=np.median(hoch(a,b)-fein(a,b));H-=v;print('Versatz zum DGM',round(v,2),'Streuung',np.std(hoch(a,b)-v-fein(a,b)).round(2))
H=nd.gaussian_filter(H,.6)-z0
# --- Karte, 20 m je Punkt
R=(A1-A0)//20;k=1/20;M={n:Image.new('L',(R,R),0) for n in('wald','feld','wein')};Z={n:ImageDraw.Draw(i) for n,i in M.items()};els=json.load(gzip.open(Q+'fern/osm_fern.json.gz'))['elements'];ORT=[];B=[]
def lok(p):x,y=zu.transform([a for a,_ in p],[b for _,b in p]);return np.c_[np.array(x)-ox,np.array(y)-oy]
def px(p):p=lok(p);return[(float((x-A0)*k),float((A1-y)*k)) for x,y in p]
for e in els:
    t=e['tags'];c='wald' if t.get('landuse')=='forest' or t.get('natural')=='wood' else 'wein' if t.get('landuse')=='vineyard' else 'feld' if t.get('landuse') in('farmland','meadow','orchard') else None
    if e['type']=='node' and t.get('place'):p=lok([(e['lon'],e['lat'])])[0];ORT.append([t['name'],round(p[0]),round(p[1]),1 if t['place']=='town' else 0])
    elif e['type']=='relation' and c:
        for rolle,f in(('outer',255),('inner',0)):
            s=[[(p['lon'],p['lat']) for p in m['geometry'] if p] for m in e['members'] if m.get('role')==rolle and m.get('geometry')]
            while s:
                r=s.pop()
                while r[0]!=r[-1]:
                    j=next((i for i,w in enumerate(s) if r[-1] in(w[0],w[-1])),None)
                    if j is None:break
                    w=s.pop(j);r+=w[1:] if w[0]==r[-1] else w[::-1][1:]
                if len(r)>2:Z[c].polygon(px(r),fill=f)
    elif e['type']=='way' and e.get('geometry'):
        gm=[(p['lon'],p['lat']) for p in e['geometry']]
        if c and len(gm)>2:Z[c].polygon(px(gm),fill=255)
        if 'building' in t:
            p=lok(gm)[:-1];m=p.mean(0);u=np.diff(lok(gm),axis=0);j=np.hypot(*u.T).argmax();w=np.arctan2(u[j,1],u[j,0]);d=(p-m)@np.array([[np.cos(w),-np.sin(w)],[np.sin(w),np.cos(w)]]);B.append([*m,w,*np.clip(np.ptp(d,0),3,40)])
B=np.array(B);h=nd.map_coordinates(H,[(B[:,1]-A0)/100,(B[:,0]-A0)/100],order=1);B=np.c_[B,h].astype('f4');print('Häuser',len(B),'Orte',len(ORT))
kar=np.stack([np.asarray(M[n]) for n in('wald','feld','wein')],-1);print({n:round(np.asarray(M[n]).mean()/255,3) for n in M})
teile={'fh':np.round(H*10).astype('<i2'),'fk':np.packbits(kar>127,axis=1),'fb':B.astype('<f4')};meta={'a0':A0,'a1':A1,'r':R,'orte':ORT};blob=b''
for n,a in teile.items():blob+=b'\0'*(-len(blob)%4);meta[n]=[len(blob),int(a.size),a.dtype.str[1:]];blob+=a.tobytes()
z=gzip.compress(blob,9);open(W+'assets/daten/fern.bin.gz','wb').write(z);json.dump(meta,open(W+'assets/daten/fern.json','w'),ensure_ascii=False);print('KB',len(blob)//1000,'gz',len(z)//1000)
