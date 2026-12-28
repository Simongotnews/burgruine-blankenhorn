# Stecksatz, zweite Ausbaustufe: hohles Podest mit Wappenboden, 32 Zeichen-Chips im Schwalbenschwanz, Schuppenkranz, Gelaende mit Steckloechern, Steckteile und gedruckte Duebel.
# Aufruf: druck_details.py <Ausgabeordner>. Liest die fertigen Teile aus druckdaten neben diesem Skript (erzeugt druck_stecksatz.py, liegt nicht im Repo) (zusammengesetzte Lage, mm). Aussenform des Gelaendes, Ruine, Aufsatz und Magnete bleiben gleich.
import sys,os;H_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H_)
from druck_teile import *
from druck_podest import zeichen,bahn,biege,schuppen
from scipy import ndimage as nd
import open3d as o3d
D=H_+'/druckdaten/';J=mf.JoinType.Round
SPD,SPS=.2,.2                 # Spalt: Duebel (im Durchmesser), Schwalbenschwanz (je Seite)
TB,SI,KO,XF=-8.,6.,10.6,108.5 # Standflaeche, Sitz von Gelaende und Kranz, Oberkante Kranz, Front
DU=3.0                        # grosser Duebel, Durchmesser
LOCH=3.9                      # ein Loch fuer alle Steckteile im Gelaende
CB,CF,CT,FA=12.4,10.4,2.4,.8  # Chip: Breite hinten, vorn, Dicke; Ruecksprung der Chipflaeche
CZ0,CZ1=-5.6,5.6              # Chip unten, oben
lade=lambda n:L(trimesh.load(D+n+'.ply'))
zyl=lambda x,y,z0,z1,r,n=48:MM.cylinder(z1-z0,r,r,n).translate([x,y,z0])
haupt=lambda m:max(m.decompose(),key=lambda c:c.volume())
def szene(m):t=X(m);s=o3d.t.geometry.RaycastingScene();s.add_triangles(o3d.core.Tensor(np.asarray(t.vertices,'f4')),o3d.core.Tensor(np.asarray(t.faces,'u4')));return s
def feld(H,gx,gy,u):
    a,b=H.shape;A,B=np.meshgrid(gx,gy,indexing='ij');v=np.vstack([np.c_[A.ravel(),B.ravel(),H.ravel()],np.c_[A.ravel(),B.ravel(),np.full(a*b,u)]]);i=np.arange(a*b).reshape(a,b);q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);F=[q[:,[0,1,2]],q[:,[0,2,3]],q[:,[0,2,1]]+a*b,q[:,[0,3,2]]+a*b];r=np.r_[i[:,0],i[-1,1:],i[-2::-1,-1],i[0,-2:0:-1]];s=np.roll(r,-1);F+=[np.c_[r,r+a*b,s+a*b],np.c_[r,s+a*b,s]];return MM(mf.Mesh64(v,np.vstack(F).astype('u8')))
def drin(c,GX,GY):
    from matplotlib.path import Path
    im=np.zeros(GX.shape,bool)
    for q in c.to_polygons():im^=Path(np.asarray(q)).contains_points(np.c_[GX.ravel(),GY.ravel()]).reshape(GX.shape)
    return im
# Kammern im Gelaende wurden erprobt und verworfen: 45-Grad-Decken kosten mehr Zeit (8 h) als eine offene Unterseite mit 8 % Fuellung (4 h).
def drei(p,teile,farben):
    """3MF mit einzelnen Objekten. teile: (Name, [(Koerper, Farbindex)...], x, y); mehrere Koerper werden ein Objekt mit Farben"""
    o=io.StringIO();o.write('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="de-DE" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1">'+''.join(f'<base name="Farbe {i+1}" displaycolor="{f}FF"/>' for i,f in enumerate(farben))+'</basematerials>');it='';cfg='';k=2
    for n,ms,x,y in teile:
        b=np.array([m.bounding_box() for m,_ in ms]);a,e=b[:,:3].min(0),b[:,3:].max(0);v0=[x-(a[0]+e[0])/2,y-(a[1]+e[1])/2,-a[2]];ids=[]
        for m,f in ms:
            t=X(m.translate(v0));o.write(f'<object id="{k}" name="{n}" type="model" pid="1" pindex="{f}"><mesh><vertices>'+''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>'%tuple(v) for v in t.vertices)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(v) for v in t.faces)+'</triangles></mesh></object>');ids.append((k,f));k+=1
        if len(ms)>1:
            o.write(f'<object id="{k}" name="{n}" type="model"><components>'+''.join(f'<component objectid="{i}"/>' for i,_ in ids)+'</components></object>')
            cfg+=f'<object id="{k}"><metadata key="name" value="{n}"/>'+''.join(f'<part id="{i}" subtype="normal_part"><metadata key="name" value="{n}_{f+1}"/><metadata key="extruder" value="{f+1}"/></part>' for i,f in ids)+'</object>';it+=f'<item objectid="{k}"/>';k+=1
        else:it+=f'<item objectid="{ids[0][0]}"/>'
    o.write('</resources><build>'+it+'</build></model>')
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="application/xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>');z.writestr('3D/3dmodel.model',o.getvalue())
        if cfg:z.writestr('Metadata/model_settings.config','<?xml version="1.0" encoding="UTF-8"?>\n<config>'+cfg+'</config>')
# ------------------------------------------------ Schwalbenschwanz: Querschnitt in (t entlang der Wand, n nach aussen)
def chipform(bh,bv,g=0.):return poly([(-bh/2-g,-FA-CT-g),(bh/2+g,-FA-CT-g),(bv/2+g,-FA),(-bv/2-g,-FA)])
def lage(p,n):
    """lokale Achsen (t, n, z) an Punkt p mit Aussennormale n (rechtshaendig)"""
    t=np.array([-n[1],n[0]]);return np.array([[-t[0],n[0],0,p[0]],[-t[1],n[1],0,p[1]],[0,0,1,0]],float)
def nut_(p,n,bh,bv,z0=CZ0,z1=60.,g=None):
    g=SPS if g is None else g;c=chipform(bh,bv,g)+CS([[(-bv/2-g,-FA-.01),(bv/2+g,-FA-.01),(bv/2+g+1.6,3),(-bv/2-g-1.6,3)]]);return c.extrude(z1-z0).translate([0,0,z0]).transform(lage(p,n))
def flach(bh,bv,h=CZ1-CZ0):
    """Chip in Drucklage: breite Rueckseite unten, x Breite, y Hoehe, z Dicke"""
    return poly([(-bh/2,0),(bh/2,0),(bv/2,CT),(-bv/2,CT)]).extrude(h).rotate([90,0,0]).translate([0,h,0])
def einsetzen(m,p,n):
    """Chip aus der Drucklage in die Wand: x->t, y->z, z->n"""
    A=lage(p,n);R=np.array([[-1,0,0,0],[0,0,1,-FA-CT],[0,1,0,CZ0]],float);A4=np.vstack([A,[0,0,0,1]]);R4=np.vstack([R,[0,0,0,1]]);return m.transform((A4@R4)[:3])
def podest(Kk):
    au=CS.batch_hull([Kk.offset(5.5,J),CS.square([10,110],True).translate([XF-5,0])]);inn=Kk.offset(.5,J)
    PO=(au-inn).extrude(SI-TB).translate([0,0,TB])
    # Auflage fuer das Gelaende, darunter 45 Grad
    n=20;st=5./n;PO=PO+ver([(Kk.offset(.6,J)-Kk.offset(.5-(k+1)*st,J)).extrude(st+.01 if k<n-1 else st).translate([0,0,SI-5+k*st]) for k in range(n)])
    # Fuss aussen mit Schraege, innen breiter fuer die Haftung
    for k in range(6):PO=PO+(au.offset(1.3*(1-max(0,k-1)/5),J)-inn.offset(-3.*(1-k/6),J)).extrude((1.4 if k==0 else .26)).translate([0,0,TB+(0 if k==0 else 1.4+(k-1)*.25)])
    # Boden: Wappen mit ausgeschnittenen Hoernern, Speichen, zwei Schriftbaender (von unten lesbar)
    BO=2.4;W=84.;sch,rd,ho=wappen(W,3.,1.4);k_=W/436.
    ho=ho.offset(.5,J).offset(-.5,J);tafel=sch.offset(1.5,J)-ho.offset(.1);tafel=CS([q for q in tafel.to_polygons() if abs(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))/2>3])
    tafel=tafel.rotate(-90)                                      # oben = +x (Rueckseite zum Betrachter gedreht)
    sp=[]
    for w in np.radians((0,45,135,180,225,315)):sp.append(CS.square([140,5.5]).translate([20,-2.75]).rotate(np.degrees(w)))
    yb=62.;bn=[CS.square([240,11.5],True).translate([0,s*yb]) for s in(-1,1)]
    boden=((CS.batch_boolean(sp,U)-sch.offset(1.,J).rotate(-90))+CS.batch_boolean(bn,U)+tafel)^inn.offset(.2,J)
    t1=text('BLANKENHORN',6.5).translate([0,-3.2]);t2=text('erbaut um 1220–1235  ·  1241 erstmals genannt',3.6,fett=.12).translate([0,-1.8])
    PO=PO+boden.extrude(BO).translate([0,0,TB]);gr=[t1.mirror([1,0]).translate([0,yb]),t2.mirror([1,0]).translate([0,-yb])]
    PO=PO-CS.batch_boolean(gr,U).extrude(.61).translate([0,0,TB-.01])
    # 32 Plaetze: vier Gruppen zu acht, dazwischen Luft fuer die Duebel des Kranzes
    B=bahn(au);Q_,N_,u=B;Lg=u[-1];ra,lu=7.,5.;te=(Lg-2*ra-3*lu)/32;ort=lambda s:(np.array([np.interp(s,u,Q_[:,0]),np.interp(s,u,Q_[:,1])]),(lambda n:n/np.hypot(*n))(np.array([np.interp(s,u,N_[:,0]),np.interp(s,u,N_[:,1])])))
    pl=[ort(ra+(i+.5)*te+(i//8)*lu) for i in range(32)];print('Teilung der Chips',round(te,2))
    front=[(np.array([XF,y]),np.array([1.,0.])) for y in(-41.5,0,41.5)];bt=(CB,62.,CB)
    # Kranz mit Schuppenrand, Duebel in den Luecken
    KR=(au-Kk.offset(.3,J)).extrude(KO-SI-.05).translate([0,0,SI+.05])
    s_=schuppen(Lg-3,2.9,2.35,.75).translate([1.5,8.35,0]);KR=KR+(biege(s_,B,0,.6)+schuppen(106,2.9,2.35,.75).translate([-53,8.35,0]).transform(np.array([[0,0,1,XF],[1,0,0,0],[0,1,0,0]],float)))
    du=[p-n*2.7 for p,n in(ort(ra+8*k*te+(k-.5)*lu) for k in(1,2,3))]+[np.array([XF-5.,y]) for y in(-52.,52.)]
    r=(DU+SPD)/2
    for i,(p,n) in enumerate(pl):PO=PO-nut_(p,n,CB,CF)
    for (p,n),b in zip(front,bt):PO=PO-nut_(p,n,b,b-2.)
    for x,y in du:PO=PO-zyl(x,y,SI-6.2,SI+1,r);KR=KR-zyl(x,y,SI-1,SI+3.2,r)
    return haupt(PO),haupt(KR),pl,front,du,au
def chips():
    """32 Zeichen, zwei Wappen, ein Namensschild; je (schwarz, grau) in Drucklage"""
    Z=zeichen();r=[];h=CZ1-CZ0;hz=8.2
    for k in range(32):
        w={16:.62,13:.95,14:.95}.get(k,1.25);f=1.
        for _ in range(2):   # Strichbreite bleibt, Zeichen auf Feldgroesse bringen
            q=CS.batch_boolean([linie(np.asarray(p,float)*hz*f,w) for p in Z[k]],U);b=q.bounds();f*=min(hz/(b[3]-b[1]),8.6/(b[2]-b[0]))
        b=q.bounds();r.append((flach(CB,CF),q.translate([-(b[0]+b[2])/2,h/2-(b[1]+b[3])/2]).extrude(.6).translate([0,0,CT])))
    sch,rd,ho=wappen(9.8,.7,.5);b=sch.bounds();w_=(rd+ho.offset(.12,J)).translate([-(b[0]+b[2])/2,h/2-(b[1]+b[3])/2]);wa=(flach(CB,CF),w_.extrude(.6).translate([0,0,CT]))
    t=text('BLANKENHORN',6.,schrift='/System/Library/Fonts/Supplemental/Arial Bold.ttf');b=t.bounds();f=min(1,57/(b[2]-b[0]));t=t.scale([f,f]);b=t.bounds();print('Namensschild Schrift',round(b[2]-b[0],1),'x',round(b[3]-b[1],1))
    ns=(flach(62.,60.),(t.translate([0,h/2-(b[1]+b[3])/2])+CS.square([58.5,.6],True).translate([0,.8])+CS.square([58.5,.6],True).translate([0,h-.8])).extrude(.6).translate([0,0,CT]));return r,wa,ns

# ------------------------------------------------ Steckteile, alle flach gedruckt (x, y in der Druckebene, y=0 Boden, Zapfen nach unten)
def duebel(d,l):
    """liegend gedruckt, oben und unten abgeflacht: Schichten laufen laengs, deshalb bricht er nicht"""
    return (CS.circle(d/2,40)^CS.square([d+1,.84*d],True)).extrude(l).rotate([90,0,90]).translate([-l/2,0,.42*d])
def baum(h=34.,r=8.,sa=1):
    """zwei Haelften, kreuzweise gesteckt; nur Haelfte A traegt den Zapfen"""
    R=np.random.default_rng(sa);b=2.;s=2.2;kr=[CS.circle(r*.62,30).translate([0,h*.62])]
    for w in np.linspace(0,2*np.pi,9)[:-1]:q=r*.36*R.uniform(.9,1.15);kr.append(CS.circle(q,24).translate([(r-q)*np.cos(w),h*.62+(h*.38-q)*np.sin(w)]))
    kr=CS.batch_boolean(kr,U);st=poly([(-2.3,-.3),(2.3,-.3),(1.5,3),(1.4,h*.5),(-1.4,h*.5),(-1.5,3)])
    ast=CS.batch_boolean([linie([(0,h*.36),(x,h*.52)],1.3) for x in(-r*.5,r*.5)],U)
    lo=CS.batch_boolean([CS.circle(.8,14).translate([x*r,y*h]) for x,y in((-.45,.72),(.5,.66),(-.5,.55),(.42,.8))],U)
    f=(kr-lo)+st+ast;m=h*.5;A=f+CS.square([3.,6.2]).translate([-1.5,-6.]);A=A-CS.square([s,h]).translate([-s/2,m]);B=f-CS.square([s,m+.2+1]).translate([-s/2,-1])
    return haupt(A.extrude(b)),B.extrude(b)
def zapfen():return CS.square([2.6,6.5]).translate([-1.3,-6.])
def wegweiser():
    t=CS.batch_boolean([text('Ruine',2.3,fett=.06).translate([-.8,14.9]),text('Blankenhorn',2.3,fett=.06).translate([-.8,11.2])],U);b=t.bounds()
    br=poly([(b[0]-1.2,9.9),(b[2]+1.2,9.9),(b[2]+4.6,13.95),(b[2]+1.2,18.),(b[0]-1.2,18.)]);return (br+CS.square([2.6,18]).translate([-1.3,0])+zapfen()).extrude(2.2),t.extrude(.5).translate([0,0,2.2])
def wappenstein():
    st=poly([(-6,0),(6.2,0),(6.5,8),(5.2,13.4),(1,14.4),(-4.6,13.7),(-6.4,7)]);sch,rd,ho=wappen(10.,.8,.5);b=sch.bounds();v=[-(b[0]+b[2])/2,7-(b[1]+b[3])/2]
    return (st+zapfen()).extrude(2.6)+st.offset(-.5).extrude(3.)-(sch.extrude(9).translate([*v,2.4]))+(rd+ho.offset(.1,J)).translate(v).extrude(.6).translate([0,0,2.39])
def banner():
    """Fahne nach dem Codex Manesse: blaues Tuch, drei dunkle Hoerner"""
    f=CS.square([2.6,33.]).translate([-1.3,0])+zapfen()+CS.square([13.,19.]).translate([1.2,13.]);_,_,ho=wappen(17.,.8,.55);b=ho.bounds();ho=ho.scale([10.4/(b[2]-b[0])]*2);b=ho.bounds()
    return f.extrude(2.2),ho.offset(.08,J).translate([7.7-(b[0]+b[2])/2,22.5-(b[1]+b[3])/2]).extrude(.6).translate([0,0,2.2])
def aufstellen(m,x,y,z,w=0,d=2.):
    """aus der Drucklage aufrichten: y nach oben, Dicke mittig, um w Grad gedreht"""
    return m.translate([0,0,-d/2]).rotate([90,0,0]).rotate([0,0,w]).translate([x,y,z])
def sitz(b,d,x,y,z,w):return MM.cube([b,d,12]).translate([-b/2,-d/2,0]).rotate([0,0,w]).translate([x,y,z])   # ebene Tasche am Hang
def passprobe():
    m=MM.cube([68,15,12]).translate([-34,-15,0]);o=[]
    for i,g in enumerate((.1,.15,.2,.25)):
        x=-24.75+i*16.5;p=np.array([x,0.]);n=np.array([0.,1.]);m=m-nut_(p,n,CB,CF,1.4,20,g)-text('%.2f'%g,2.4,fett=.1).extrude(1).translate([x,-14.2,11.5])-zyl(x-3.6,-8,4,13,(DU+g*2-.1)/2)-zyl(x+3.6,-8,4,13,(1.8+g*2-.1)/2)
    return m
BAEUME=[(-62,-66,34,8,1,20),(-27,-69,30,7.5,2,50),(10,-73,36,8.5,3,5),(46,-76,28,7,4,35),(-92.8,-12,24,5.5,5,45)]
WEG,WST=(48,75,112),(26,80.5,125);FL=(-75.,62.)   # x, y, Drehung; Banner auf dem First des Wehrgangs
def alles():
    G=lade('02_Gelaende');Kk=G.slice(7.5).hull().simplify(.01);PO,KR,pl,fr,du,au=podest(Kk);r,wa,ns=chips();T={}   # Name -> (Koerper zusammengesetzt, Farbe)
    sG=szene(G)
    def hz(x,y,r=2.4):
        P=np.array([(x+a*np.cos(w),y+a*np.sin(w)) for a in(0,r) for w in np.arange(8)*np.pi/4]);t=sG.cast_rays(o3d.core.Tensor(np.c_[P,np.full(len(P),200.),np.zeros((len(P),2)),np.full(len(P),-1.)].astype('f4')))['t_hit'].numpy();return 200-t.max()
    TT={}
    for i,(x,y,h,rr,sa,w) in enumerate(BAEUME):
        z=hz(x,y);A,B=baum(h,rr,sa);G=G-zyl(x,y,z-6.4,z+9,LOCH/2)-sitz(5.,2.4,x,y,z-.3,w)-sitz(5.,2.4,x,y,z-.3,w+90);TT[f'Baum_{i+1}_A'],TT[f'Baum_{i+1}_B']=A,B;T[f'Baum_{i+1}_A']=(aufstellen(A,x,y,z,w),'G');T[f'Baum_{i+1}_B']=(aufstellen(B,x,y,z,w+90),'G')
    for n,(x,y,w),f,d in(('Wegweiser',WEG,wegweiser(),2.2),('Wappenstein',WST,(wappenstein(),),2.6)):
        z=hz(x,y);G=G-zyl(x,y,z-6.4,z+9,LOCH/2)-(sitz(13.6,3.5,x,y,z-.4,w) if n=='Wappenstein' else sitz(3.,2.6,x,y,z-.4,w));TT[n]=f
        for k,m in enumerate(f):T[f'{n}_{k}']=(aufstellen(m,x,y,z-.2,w,d),'SW'[k] if len(f)>1 else 'W')
    # Wehrgang teilen: Dach und Laufgang, beide liegen auf der Trennflaeche
    WG=lade('06_Wehrgang');ZW=115.55;x,y=FL;zf=WG.trim_by_plane([0,1,0],y-1).trim_by_plane([0,-1,0],-y-1).bounding_box()[5];WG=WG-zyl(x,y,zf-7.6,zf+9,LOCH/2);wd,wl=haupt(WG.trim_by_plane([0,0,1],ZW)),haupt(WG.trim_by_plane([0,0,-1],-ZW+.05));k=[(x,40.),(x,-10.)]
    for a,b in k:wd,wl=wd-zyl(a,b,ZW-1,ZW+3.4,(DU+SPD)/2),wl-zyl(a,b,ZW-6.2,ZW+1,(DU+SPD)/2)
    T['Wehrgang_Dach'],T['Wehrgang_Laufgang']=(wd,'S'),(wl,'S');ba=banner();TT['Banner']=ba
    for i,m in enumerate(ba):T[f'Banner_{i}']=(aufstellen(m,x,y,zf-1.4,90,2.2),'BS'[i])
    T['Podest'],T['Kranz'],T['Gelaende']=(PO,'S'),(KR,'S'),(haupt(G),'G')
    for i,((a,b),(p,n)) in enumerate(zip(r+[wa,ns,wa],pl+fr)):n_=f'Chip_{i+1:02d}' if i<32 else('Schild_links','Name','Schild_rechts')[i-32];T[n_+'_s'],T[n_+'_w']=(einsetzen(a,p,n),'S'),(einsetzen(b,p,n),'W')
    dl=duebel(DU,9.).translate([0,0,-.42*DU]).rotate([0,90,0])
    for i,(a,b,z) in enumerate([(a,b,SI-1.5) for a,b in du]+[(a,b,ZW-1.45) for a,b in k]):T[f'Duebel_{i+1}']=(dl.translate([a,b,z]),'W')
    return T,TT,(r,wa,ns)
def platten(o,T,TT,C):
    r,wa,ns=C;SW,GR,GN,BL='#1E1E20','#A9A9A4','#4F7A3A','#1D5D7C';P={}
    drei(o+'0_zuerst_Passprobe.3mf',[('Passprobe',[(passprobe(),0)],128,128),('Probechip',[(r[0][0]+r[0][1],0)],128,152),*[(f'Duebel_3_{i}',[(duebel(DU,9),0)],100+i*13,152) for i in range(2)],('Duebel_1.8',[(duebel(1.8,5.8),0)],100,160)],[SW])
    drei(o+'1_schwarz_Podest.3mf',[('Podest',[(T['Podest'][0],0)],128,128)],[SW])
    kl=[('Schuppenkranz',[(T['Kranz'][0],0)],128,128)]
    for i in range(10):kl.append((f'Duebel_3x9_{i+1}',[(duebel(DU,9.),0)],90+(i%5)*16,90+(i//5)*7))
    for i in range(12):kl.append((f'Duebel_1.8_{i+1}',[(duebel(1.8,5.8 if i<5 else 4.4),0)],90+(i%6)*12,110+(i//6)*6))
    kl+=[('Wehrgang_Dach',[(T['Wehrgang_Dach'][0],0)],75,128)]
    drei(o+'2a_schwarz_Kranz_Duebel_Wehrgangdach.3mf',kl,[SW])
    b=T['Wehrgang_Laufgang'][0].rotate([180,0,0]);wi=np.degrees(np.arctan((15.16-8)/9.6));au=lambda m:m.slice(m.bounding_box()[2]+.05).area();da=max([lade('05_Palasdach').rotate([0,w,0]) for w in(-wi,wi)],key=au);print('Palasdach Auflage mm2',round(au(da)))   # Dachneigung aus druck_frueher.py
    drei(o+'2b_schwarz_Daecher.3mf',[('Palasdach',[(da,0)],75,128),('Wehrgang_Laufgang',[(b,0)],130,128),('Stall',[(lade('07_Stall').rotate([0,90,0]),0)],170,170),('Aussentreppe',[(lade('08_Aussentreppe').rotate([0,-90,0]),0)],170,128),('Wappenschild',[(lade('11_Wappenschild'),0)],180,85)],[SW])
    drei(o+'3_gruen_Gelaende.3mf',[('Gelaende',[(T['Gelaende'][0],0)],128,128)],[GN])
    drei(o+'3b_gruen_Baeume.3mf',[(n,[(m,0)],70+(i%5)*26,100+(i//5)*50) for i,(n,m) in enumerate((n,TT[n]) for n in [f'Baum_{i}_{h}' for h in'AB' for i in range(1,6)])],[GN])
    drei(o+'6_grau_Kleinteile.3mf',[('Wappenrand',[(lade('12_Wappenrand'),0)],110,155),('Wappenhoerner',[(lade('13_Horn_1'),0)],110,100),('Himmelsleiter',[(lade('09_Himmelsleiter').rotate([0,0,29.05]).rotate([90,0,0]),0)],165,128),('Wappenstein',[(TT['Wappenstein'][0],0)],165,160)],[GR])
    ch=[(f'Zeichen_{i+1:02d}',[(a,0),(b,1)],128+(i%8-3.5)*16,150-(i//8)*15) for i,(a,b) in enumerate(r)]+[('Schild_links',[(wa[0],0),(wa[1],1)],80,85),('Name_BLANKENHORN',[(ns[0],0),(ns[1],1)],128,85),('Schild_rechts',[(wa[0],0),(wa[1],1)],176,85),('Wegweiser',[(TT['Wegweiser'][0],0),(TT['Wegweiser'][1],1)],128,175)]
    drei(o+'7_Zeichen_Chips_schwarz_grau.3mf',ch,[SW,GR]);drei(o+'8_Banner_blau_schwarz.3mf',[('Banner',[(TT['Banner'][0],0),(TT['Banner'][1],1)],128,128)],[BL,SW])
if __name__=='__main__':
    o=sys.argv[1]+'/';os.makedirs(o+'teile',exist_ok=True);T,TT,C=alles();platten(o,T,TT,C);import json
    for n,(m,f) in T.items():
        t=X(m);t.export(o+'teile/'+n+'.ply')
        if m.status().name!='NoError' or not t.is_watertight:print('FEHLER',n,m.status().name)
    fest={n:lade(n) for n in('03_Ruine_Schildmauer','03_Ruine_Westmauer','03_Ruine_Ostmauer','04_Aufsatz_Palasmauern','04_Aufsatz_Ringmauer','04_Aufsatz_Zinnen','05_Palasdach','07_Stall','08_Aussentreppe','09_Himmelsleiter','11_Wappenschild')}
    A={**{n:m for n,(m,f) in T.items()},**fest};bb={n:np.array(m.bounding_box()) for n,m in A.items()};ks=list(A);u=[]
    for i,p in enumerate(ks):
        for q in ks[i+1:]:
            if p in fest and q in fest or (bb[p][3:]<bb[q][:3]).any() or (bb[q][3:]<bb[p][:3]).any():continue
            v=(A[p]^A[q]).volume()
            if v>.02:u.append((p,q,round(v,2)))
    print('Ueberschneidungen',u);json.dump({**{n:f for n,(m,f) in T.items()}},open(o+'farbe.json','w'))
    for n in('Podest','Kranz','Gelaende','Wehrgang_Dach','Wehrgang_Laufgang'):m=T[n][0];print(n,'Teile',len(m.decompose()),'cm3',round(m.volume()/1000,1),np.round(m.bounding_box(),1).tolist())
