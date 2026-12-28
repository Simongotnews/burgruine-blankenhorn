# Stecksatz: jedes Bauteil einfarbig. Zwei Baugruppen (Ruine auf Podest, Burgaufsatz) halten mit 4 Magnetpaaren (Taschen 6,1 mm Durchmesser, 3,2 mm tief), der Rest wird geklebt. Podest (druck_podest.py), Gelaende, Ruine (3 Teile), Aufsatz (3 Teile, stuetzenfrei), Daecher, Wehrgang, Stall, Treppe, Wappen, Himmelsleiter.
# Aufruf: druck_stecksatz.py <Ordner mit f/W,G,S.ply aus druck_burg.py> <Ausgabeordner>. Alles in Druck-mm, zusammengesetzte Lage.
from druck_frueher import *
from druck_podest import podest,bandplatte
MD,MT,SP=6.1,3.2,.15          # Magnettasche: Durchmesser, Tiefe; Spalt zwischen zwei Teilen
zyl=lambda x,y,z0,z1,r,n=48:MM.cylinder(z1-z0,r,r,n).translate([x,y,z0])
haupt=lambda m:max(m.decompose(),key=lambda c:c.volume())
V=np.array([K,K,K]);T3=lambda p:np.asarray(p,float)*K+TX
paare=[];stifte=[]
def magnet(A,B,p,n,d=MD,t=MT,liste=paare):
    """Taschenpaar an der Fuge: p Punkt auf der Flaeche von A (mm), n Richtung von A nach B; B beginnt im Abstand SP"""
    n=np.asarray(n,float)/np.linalg.norm(n);h=np.array([0,0,1.]) if abs(n[2])<.9 else np.array([1.,0,0]);a=np.cross(h,n);a/=np.linalg.norm(a);b=np.cross(n,a);R=np.c_[a,b,n]
    c=lambda u,v:MM.cylinder(v-u,d/2,d/2,48).transform(np.c_[R,p+n*u])
    liste.append((np.round(p,1).tolist(),np.round(n,2).tolist()));return A-c(-t,1.),B-c(SP-1.,SP+t)
def stift(A,B,p,n):return magnet(A,B,p,n,2.0,3.2,stifte)   # Passstift: 6 mm Stueck Filament 1,75 mm
# ------------------------------------------------ Ruine, Gelaende, Podest
RW,G=[L(trimesh.load(Q+'f/'+n+'.ply')) for n in'WG'];RW=haupt(RW);zs=trimesh.load(Q+'f/S.ply').bounds[1][2]
Kk=X(G).vertices;Kk=Kk[Kk[:,2]<9.3][:,:2];from scipy.spatial import ConvexHull
Kk=CS([Kk[ConvexHull(Kk).vertices]]).simplify(.01)
WB,PB=24.5,6.0                # Unterkante Mauerfuss, Boden des Podests
P=RW.trim_by_plane([0,0,-1],-40).project();P=P.offset(1.2,mf.JoinType.Round).offset(-1.2,mf.JoinType.Round);P=CS([q for q in P.to_polygons() if abs(np.dot(np.asarray(q)[:,0],np.roll(np.asarray(q)[:,1],-1))-np.dot(np.asarray(q)[:,1],np.roll(np.asarray(q)[:,0],-1)))/2>30])
# Gelaendehoehe unter den Mauern aus der Umgebung
sG=o3d.t.geometry.RaycastingScene();t=trimesh.load(Q+'f/G.ply');sG.add_triangles(o3d.core.Tensor(np.asarray(t.vertices,'f4')),o3d.core.Tensor(np.asarray(t.faces,'u4')));h=.5;gx,gy=np.arange(-101,101.1,h),np.arange(-88,88.1,h);GX,GY=np.meshgrid(gx,gy,indexing='ij')
w=sG.cast_rays(o3d.core.Tensor(np.stack([GX,GY,GX*0+200,GX*0,GX*0,GX*0-1],-1).astype('f4')))['t_hit'].numpy();Hg=200-w
fr=np.ones(Hg.shape,bool);po=P.offset(1.,mf.JoinType.Round);from matplotlib.path import Path
im=np.zeros(Hg.shape,bool)
for c in po.to_polygons():im^=Path(np.asarray(c)).contains_points(np.c_[GX.ravel(),GY.ravel()]).reshape(Hg.shape)
bad=im|~np.isfinite(Hg);ix=nd.distance_transform_edt(bad,return_indices=True)[1];Hf=nd.gaussian_filter(Hg[ix[0],ix[1]],1.5)
from scipy.interpolate import RegularGridInterpolator
hg=RegularGridInterpolator((gx,gy),Hf)
def feld(H,gx,gy,u=-5.):
    a,b=H.shape;A,B=np.meshgrid(gx,gy,indexing='ij');v=np.vstack([np.c_[A.ravel(),B.ravel(),H.ravel()],np.c_[A.ravel(),B.ravel(),np.full(a*b,u)]]);i=np.arange(a*b).reshape(a,b);q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);F=[q[:,[0,1,2]],q[:,[0,2,3]],q[:,[0,2,1]]+a*b,q[:,[0,3,2]]+a*b];r=np.r_[i[:,0],i[-1,1:],i[-2::-1,-1],i[0,-2:0:-1]];s=np.roll(r,-1);F+=[np.c_[r,r+a*b,s+a*b],np.c_[r,s+a*b,s]];return MM(mf.Mesh64(v,np.vstack(F).astype('u8')))
sR=o3d.t.geometry.RaycastingScene();t=X(RW);sR.add_triangles(o3d.core.Tensor(np.asarray(t.vertices,'f4')),o3d.core.Tensor(np.asarray(t.faces,'u4')))
Lu=sR.cast_rays(o3d.core.Tensor(np.stack([GX,GY,GX*0,GX*0,GX*0,GX*0+1],-1).astype('f4')))['t_hit'].numpy();Lm=nd.maximum_filter(np.where(np.isfinite(Lu)&(Lu-Hf<3),Lu,-9),3)   # Hohlstellen unter dem Scan auffuellen
fuss=P.extrude(60-WB).translate([0,0,WB])^feld(np.maximum(Hf-.3,Lm+.25),gx,gy);RW=haupt(RW+fuss)
sch,rd,ho=[c.rotate(90).translate([7.9167,5.4167]) for c in wappen(50.,1.6,1.1)]
G=G+Kk.extrude(4).translate([0,0,PB+SP])+sch.extrude(zs-1-20).translate([0,0,20])+(P.offset(.6).extrude(60)^feld(Hf-.1,gx,gy)^Kk.extrude(99).translate([0,0,PB+SP]))
G=G-P.offset(.25,mf.JoinType.Round).extrude(99).translate([0,0,WB-SP])-RW.trim_by_plane([0,0,-1],-41).translate([0,0,0])
# Weg von der Himmelsleiter zum Tor als flache Rinne
weg_=np.array([(60,57.5),(45,65),(20,73),(-14,76),(-20.8,74),(-20.8,66)]);r=linie(weg_,5.).extrude(99)-G.translate([0,0,-.45]);G=G-r
# Himmelsleiter: 1:240, an die Ecke vorgerueckt (in Wirklichkeit beginnt sie rund 20 m vor der Mauer)
a,b=np.array([82.5,69.]),np.array([60.,57.]);lg=np.hypot(*(b-a));e=(b-a)/lg;z0,z1=[float(hg(q)[0]) for q in(a,b)];n=round(lg/1.6);za=z0+1.;hub=(z1+.9-za)/n;pr=[]
for i in range(n):pr+=[(i*lg/n,za+hub*(i+1)),((i+1)*lg/n,za+hub*(i+1))]
def leiter(pr,u,br,extra=0):
    p=[(0-extra,za-u)]+([(-extra,za+hub)] if extra else [])+pr+[(lg+extra,z1+.9-u)];m=poly(p).extrude(br);R=np.array([[e[0],0,-e[1]],[e[1],0,e[0]],[0,1,0]],float);R=np.c_[R,[a[0]+e[1]*br/2,a[1]-e[0]*br/2,0]];m=m.transform(R);return m if m.volume()>0 else None
HL=leiter(pr,3.8,8.);kan=leiter([(-9,za+30),(lg+.15,za+45)],3.8+SP,8.3,.15);kan=kan+leiter([(-14,za+30),(5,za+30)],3.8+SP,8.3,.15) if 0 else kan
G=G-kan;HL=HL^Kk.offset(-.2).extrude(99);G=haupt(G)
# Wappen: schwarzer Schild, darin grauer Rand und drei graue Hoerner
s2=sch.offset(-.15);fe=rd^s2;hz=ho.offset(.36,mf.JoinType.Round).offset(-.36,mf.JoinType.Round);G=G-sch.extrude(30).translate([0,0,zs-2.4-SP])
SCH=s2.extrude(2.4).translate([0,0,zs-2.4])-(fe.offset(.1)+hz.offset(.1,mf.JoinType.Round)).extrude(9).translate([0,0,zs-1.4]);SCH=ver([c for c in SCH.decompose() if c.volume()>.8])
RA=fe.extrude(2.3).translate([0,0,zs-1.4]);HO=hz.extrude(.7).translate([0,0,zs-1.4])+(ho^hz).extrude(2.3).translate([0,0,zs-1.4]);HO=[c for c in HO.decompose() if c.volume()>3];print('Hoerner',len(HO),'Schildteile',len(SCH.decompose()))
PO,NS,KE,BA,ZE,ban,zei=podest(Kk);PO=haupt(PO)
# ------------------------------------------------ Aufsatz: Mauern grau, Holz und Daecher einzeln schwarz
D_R=.77;TL=[(-19.0,11.1),(-16.6,11.1)];uk=lambda x,s=0:ZT+(TR-x)*stg-D_R*np.hypot(1,stg)-s
sl=lambda s0,s1,n0,n1:[p0+d*s0+nn*n0,p0+d*s1+nn*n0,p0+d*s1+nn*n1,p0+d*s0+nn*n1]
kappe=band(lambda x:Eo(x)-.4,lambda x:Wo(x)+.4,-18.22,-8.0).extrude(40).translate([0,0,-10])
DA=((dach+(quer([p0,p0+d*L_,p0+d*L_-nn*D_R,p0+d*.6-nn*D_R],-14,19)))^quer(sl(0,L_,-D_R,.3),-14,19)^kappe)
innen=quer([(-11.35,-15),(-11.35,2.8),(-19.6,11.05),(-19.6,-15)],-13,18)^band(Ei,Wi,-19.6,-11.35).extrude(40).translate([0,0,-15])
kl=klotz-innen-quer(sl(-3,L_+3,-D_R-.03,9),-14,19);zu=[(-19.0,uk(-19.0,.04)),(-16.6,uk(-16.6,.04))]
zunge=quer(TL+zu[::-1],-3.,11.);nest=quer([(-19.4,11.06),(-16.55,11.06),(-16.55,20),(-19.4,20)],-3.05,11.05)
WG=g+schwarz[[i for i,m in enumerate(schwarz) if m is g][0]+1]+box(-19.4,x1,y0+.4,y1-.4,13.9,z+.2)+zunge
WG=WG+(box(-19.4,x1,-3.,11.,11.1,14.)^quer([(-19.4,11.1),(x1,11.1),(x1,14),(-19.4,14)],-3,11))
frei=quer([(-19.6,13.86),(x1+.04,13.86),(x1+.04,30),(-19.6,30)],y0+.35,y1-.35)
TP=treppe+box(-8.72,-8.40,11.1,12.95,1.5,2.6);ST=st-ver(nut)+sd
def dick(m,s=.045):return ver([m.translate(q) for q in((s,0,0),(-s,0,0),(0,s,0),(0,-s,0),(0,0,s),(0,0,-s))])+m
AW=ver(grau[:-1]+[kl])-ver(weg)-nest-frei-dick(st+sd)-dick(treppe)
AW,DA,WG,TP,ST=[mm(m) for m in(AW,DA,WG,TP,ST)];hart=ver([DA,WG,TP,ST]);AW=haupt(AW-N)
WG,TP,ST,DA=[haupt(m-N) for m in(WG,TP,ST,DA)];DA=haupt(DA-ver([WG.translate(q) for q in((.15,0,0),(0,0,-.15))]));AW=haupt(fugen(AW,hart))
AW=haupt(AW-ver([DA.translate(q) for q in((0,0,0),(0,.15,0),(0,-.15,0),(.15,0,0),(0,0,.4),(0,0,-.12))]))
# Einschubwege freihalten
AW=haupt(AW-ver([DA.translate([0,0,q]) for q in(.3,.8,1.5,2.5,3.5)]+[ST.translate([-q,0,0]) for q in(.3,.8,1.5,2.5,3.5,5)]));WG=haupt(WG-ver([DA.translate([0,0,q]) for q in(.3,.8,1.5,2.5,3.5)]));G=haupt(G-ver([RW.translate([0,0,q]) for q in(.3,.8,1.5,2.2)]))
# ------------------------------------------------ Magnete
def sz(m):t=X(m);s=o3d.t.geometry.RaycastingScene();s.add_triangles(o3d.core.Tensor(np.asarray(t.vertices,'f4')),o3d.core.Tensor(np.asarray(t.faces,'u4')));return s
h=.5;gx,gy=np.arange(-98,98,h),np.arange(-85,85,h);GX,GY=np.meshgrid(gx,gy,indexing='ij');st_=lambda z,q:o3d.core.Tensor(np.stack([GX,GY,GX*0+z,GX*0,GX*0,GX*0+q],-1).astype('f4'))
u=sz(AW).cast_rays(st_(0,1))['t_hit'].numpy();RT_={'R':200-sz(RW).cast_rays(st_(200,-1))['t_hit'].numpy(),'G':200-sz(G).cast_rays(st_(200,-1))['t_hit'].numpy()}
kr=np.hypot(*np.mgrid[-9:10,-9:10])*h<=4.4;k3=np.hypot(*np.mgrid[-8:9,-8:9])*h<=3.9;mx=nd.maximum_filter(np.where(np.isfinite(u),u,999),footprint=k3);sp_=nd.minimum_filter(np.where(np.isfinite(u),u,999),footprint=k3)
def setze(x,y,art,rad=9):
    global AW,RW,G
    o=RT_[art];o=np.where(np.isfinite(o),o,-99);an=RT_['G' if art=='R' else 'R'];an=np.where(np.isfinite(an),an,-99);ok=(nd.minimum_filter((o>an).astype('u1'),footprint=kr)>0) if art=='R' else (nd.maximum_filter((an>0).astype('u1'),footprint=kr)==0)
    lo_=nd.minimum_filter(o,footprint=kr);q=mx-lo_+np.hypot(GX-x,GY-y)*.12;q[~ok|(mx-lo_>4)|(mx>900)|(np.hypot(GX-x,GY-y)>rad)]=1e9;i=np.unravel_index(q.argmin(),q.shape)
    if q[i]>1e8:print('KEIN PLATZ',x,y,art);return
    px,py,zr,zo=GX[i],GY[i],float(lo_[i])-.05,float(mx[i]);AW=AW+zyl(px,py,zr+SP,zo+.4,3.9);host=RW if art=='R' else G;host=host-zyl(px,py,zr,zr+40,4.3)
    host,AW=magnet(host,AW,np.array([px,py,zr]),[0,0,1]);print('Aufsatz auf',{'R':'Ruine','G':'Gelaende'}[art],px,py,'Hoehe',round(zr,1),'angepasst um',round(zo-zr,1))
    if art=='R':RW=host
    else:G=host
for x_,y_,a_ in((-44,65,'R'),(-35,-40,'R'),(86,-8,'G'),(70,42,'G')):setze(x_,y_,a_)
# Stall und Treppe werden mit Passstiften ausgerichtet und geklebt, Dach und Wehrgang sitzen formschluessig
for y_ in(-10.6,-5.4):ST,AW=stift(ST,AW,T3([tief,y_,.6]),[1,0,0])
AW,TP=stift(AW,TP,T3([-9.75-.045,11.3,-.1]),[1,0,0])
# ------------------------------------------------ Trennen: jedes Teil liegt mit einer grossen glatten Flaeche auf der Druckplatte
XR,XN,ZK,FU=-60.,-30.1,72.5,.1   # Ruine; Naht Palas/Ringmauer (dort nur 1,5 bis 4 mm hoch, daher glatt getrennt, jede Haelfte hat zwei eigene Magnetpaare); Unterkante Zinnenplatte; Fuge
RS=haupt(RW.trim_by_plane([-1,0,0],-XR+FU/2));rr=sorted([c for c in RW.trim_by_plane([1,0,0],XR+FU/2).decompose() if c.volume()>5000],key=lambda c:c.bounding_box()[1]);assert len(rr)==2;RO,RWe=rr
nd_=np.array([stg,0,1.])/np.hypot(1,stg);t=X(AW);q=(np.abs(t.face_normals-nd_).max(1)<.02)&(t.area_faces>.5);dd=float(np.median(t.triangles_center[q]@nd_))
kl_=AW.trim_by_plane([-1,0,0],-XN);AP=haupt(kl_.trim_by_plane(-nd_,-dd));AR=haupt(AW.trim_by_plane([1,0,0],XN+FU).trim_by_plane([0,0,-1],-ZK))
AZ=haupt(AW.trim_by_plane([1,0,0],XN+FU).trim_by_plane([0,0,1],ZK))
print('Klebeflaeche Zinnen',round((AR.slice(ZK-.05)^AZ.slice(ZK+.05)).area()))
# vier Passstifte zwischen Ringmauer und Zinnenplatte, dort wo die Mauer am breitesten ist (Stift 4,5 mm lang)
cs_=AR.slice(ZK-.05);h=.25;px,py=np.arange(-25,97,h),np.arange(-70,72,h);PX,PY=np.meshgrid(px,py,indexing='ij');im=np.zeros(PX.shape,bool)
for c in cs_.to_polygons():im^=Path(np.asarray(c)).contains_points(np.c_[PX.ravel(),PY.ravel()]).reshape(PX.shape)
dt=nd.distance_transform_edt(im)*h
for x,y in((-8,62),(82,40),(-8,-46),(76,-58)):
    w_=dt-np.hypot(PX-x,PY-y)*.05;w_[np.hypot(PX-x,PY-y)>14]=-9;i=np.unravel_index(w_.argmax(),w_.shape);x,y=PX[i],PY[i];print('Stift',x,y,'Wand',round(dt[i]-1,1));AR=AR-zyl(x,y,ZK-3.2,ZK+1,1.);stifte.append((x,y))
def faltig(m):   # Bodenflaechen, die sich ueberlappen und aufheben (sehen im Slicer wie eine Folie ueber dem Hof aus)
    t=X(m.simplify(.01));q=np.abs(t.triangles[:,:,2]-t.bounds[0][2]).max(1)<.005;return t.area_faces[q].sum()-abs((t.area_faces*t.face_normals[:,2])[q].sum())
AB=AW-ver([zyl(x,y,ZK-1,ZK+1.6,1.) for x,y in stifte[-4:]])
oben_=AB.trim_by_plane([1,0,0],XN+FU)
for tol in(.01,.02,.03,.05,.08):   # unterste 0,3 mm aus einem bereinigten Umriss, damit der Boden sauber vernetzt wird
    um=oben_.slice(ZK+.1).simplify(tol);um=CS([c for c in um.to_polygons() if len(c)>2 and abs(np.dot(c[:,0],np.roll(c[:,1],-1))-np.dot(c[:,1],np.roll(c[:,0],-1)))/2>.5])
    AZ=haupt(oben_.trim_by_plane([0,0,1],ZK+.2)+um.extrude(.3).translate([0,0,ZK]));f_=faltig(AZ);print('Zinnen Umriss',tol,'Punkte',um.num_vert(),'Falten mm2',round(f_,1))
    if f_<5:break
else:raise SystemExit('Zinnenboden bleibt faltig')
for m_ in(AR,AP.rotate([0,180-np.degrees(np.arctan(stg)),0]),RS,RO,RWe):print('Falten',round(faltig(m_ if m_ is not AR else AR.rotate([180,0,0])),1))
# ------------------------------------------------ Pruefen und ausgeben
TE={'01_Podest':('S',PO),'02_Gelaende':('G',G),'03_Ruine_Schildmauer':('W',RS),'03_Ruine_Westmauer':('W',RWe),'03_Ruine_Ostmauer':('W',RO),'04_Aufsatz_Palasmauern':('W',AP),'04_Aufsatz_Ringmauer':('W',AR),'04_Aufsatz_Zinnen':('W',AZ),'05_Palasdach':('S',DA),'06_Wehrgang':('S',WG),'07_Stall':('S',ST),'08_Aussentreppe':('S',TP),'09_Himmelsleiter':('W',HL),'10_Namensschild':('W',NS),'14_Keil':('W',KE),'15_Zeichenband':('S',BA),'16_Zeichen':('W',ZE),'11_Wappenschild':('S',SCH),'12_Wappenrand':('W',RA)}
for i,c in enumerate(HO):TE[f'13_Horn_{i+1}']=('W',c)
os.makedirs(Q+'st',exist_ok=True);import json
for n_ in list(TE):
    f_,m=TE[n_];m=m.simplify(.01);c=m.decompose();gr=max(q.volume() for q in c);c=c if n_[:2] in('15','16') else [q for q in c if q.volume()>gr*.05];m=ver(c);TE[n_]=(f_,m);t=X(m);t.export(Q+'st/'+n_+'.ply');print(n_,f_,m.status().name,'Teile',len(c),'dicht',t.is_watertight,'cm3',round(m.volume()/1000,1),'Masse',t.extents.round(1).tolist())
ks=list(TE);print('Ueberschneidungen',[(p,q,round(v,2)) for i,p in enumerate(ks) for q in ks[i+1:] if (v:=(TE[p][1]^TE[q][1]).volume())>.05])
json.dump({'farbe':{k:v[0] for k,v in TE.items()},'magnete':paare},open(Q+'st/teile.json','w'));print('Magnetpaare',len(paare),'Stifte',len(stifte))

# ------------------------------------------------ Druckplatten je Farbe
def platte(p,teile,farbe):
    o=io.StringIO();o.write('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="de-DE" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1"><base name="Farbe" displaycolor="%sFF"/></basematerials>'%farbe);it=''
    for i,(n_,m,x,y) in enumerate(teile):
        b=m.bounding_box();m=m.translate([x-(b[0]+b[3])/2,y-(b[1]+b[4])/2,-b[2]]);t=X(m);o.write(f'<object id="{i+2}" name="{n_}" type="model" pid="1" pindex="0"><mesh><vertices>'+''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>'%tuple(v) for v in t.vertices)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(v) for v in t.faces)+'</triangles></mesh></object>');it+=f'<item objectid="{i+2}"/>'
        t.export(ZZ+'Einzelteile_STL/'+n_+'.stl')
    o.write('</resources><build>'+it+'</build></model>')
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z_:
        z_.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z_.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>');z_.writestr('3D/3dmodel.model',o.getvalue())
ZZ=Z+'Stecksatz/';os.makedirs(ZZ+'Einzelteile_STL',exist_ok=True);D_={k_[3:]:v_[1] for k_,v_ in TE.items()};GR,GN,SW=[f_[1] for f_ in FARBEN]
wi=np.degrees(np.arctan(stg));dachf=D_['Palasdach'].rotate([0,-wi,0]);b=dachf.bounding_box();nb=dachf.slice(b[2]+.05).area();
if nb<3000:dachf=D_['Palasdach'].rotate([0,wi,0]);b=dachf.bounding_box();nb=dachf.slice(b[2]+.05).area()
print('Dach liegt auf mm2',round(nb))
al=np.degrees(np.arctan2(e[1],e[0]));hl=D_['Himmelsleiter'].rotate([0,0,-al]).rotate([90,0,0])
te=MM.cube([74,13,5])
for i_,q_ in enumerate((6.0,6.1,6.2,6.3,6.4)):te=te-zyl(8+i_*14.5,8,1.8,9,q_/2)-text('%.1f'%q_,2.6).extrude(2).translate([8+i_*14.5,1,4.5])
platte(ZZ+'1_schwarz_Podest.3mf',[('01_Podest',D_['Podest'],128,128)],SW)
platte(ZZ+'2_schwarz_Daecher_und_Kleinteile.3mf',[('05_Palasdach',dachf,70,128),('06_Wehrgang',D_['Wehrgang'],128,128),('07_Stall',D_['Stall'],170,170),('08_Aussentreppe',D_['Aussentreppe'].rotate([0,-90,0]),170,128),('11_Wappenschild',D_['Wappenschild'],175,85)],SW)
platte(ZZ+'3_gruen_Gelaende.3mf',[('02_Gelaende',D_['Gelaende'],128,128)],GN)
platte(ZZ+'4_grau_Ruine_drei_Teile.3mf',[('03_Ruine_Schildmauer',D_['Ruine_Schildmauer'],45,128),('03_Ruine_Westmauer',D_['Ruine_Westmauer'],145,190),('03_Ruine_Ostmauer',D_['Ruine_Ostmauer'],150,95)],GR)
platte(ZZ+'5a_grau_Aufsatz_Palasmauern.3mf',[('04_Aufsatz_Palasmauern',D_['Aufsatz_Palasmauern'].rotate([0,180-wi,0]),128,128)],GR)   # Dachschraege liegt auf
platte(ZZ+'5b_grau_Aufsatz_Ringmauer.3mf',[('04_Aufsatz_Ringmauer',D_['Aufsatz_Ringmauer'].rotate([180,0,0]),128,128)],GR)   # Mauerkrone liegt auf
platte(ZZ+'5c_grau_Aufsatz_Zinnen.3mf',[('04_Aufsatz_Zinnen',D_['Aufsatz_Zinnen'],128,128)],GR)
platte(ZZ+'6_grau_Kleinteile.3mf',[('12_Wappenrand',D_['Wappenrand'],125,155),('13_Wappenhoerner',D_['Horn_1'],125,100),('10_Namensschild',D_['Namensschild'].rotate([0,-90,0]),60,128),('14_Keil',D_['Keil'].rotate([0,-90,0]),78,128),('09_Himmelsleiter',hl,180,128)],GR)
platte(ZZ+'0_zuerst_Magnet_Testleiste.3mf',[('00_Magnet_Testleiste',te,128,128)],GR)
bandplatte(ZZ+'7_Zeichenband_schwarz_grau.3mf',ban,zei)
