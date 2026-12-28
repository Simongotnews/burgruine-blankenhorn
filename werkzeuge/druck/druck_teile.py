# Gemeinsame Teile der Druckmodelle: Wappen, Text, Export
import numpy as np,trimesh,manifold3d as mf,zipfile,io
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
MM,CS=mf.Manifold,mf.CrossSection;U=mf.OpType.Add
SCHRIFT='/System/Library/Fonts/Supplemental/Copperplate.ttc'
def L(t):return MM(mf.Mesh64(np.asarray(t.vertices,'f8'),np.asarray(t.faces,'u8')))
def X(m):q=m.to_mesh64();return trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
ver=lambda l:MM.batch_boolean([m for m in l if not m.is_empty()],U)
def text(s,h,mitte=True,fett=.0,schrift='/System/Library/Fonts/Supplemental/Georgia Bold.ttf'):
    """Text als Querschnitt, h = Versalhoehe in mm"""
    p=FontProperties(fname=schrift);k=h/TextPath((0,0),'H',size=100,prop=p).get_extents().height
    Q=[np.asarray(q)[:-1]*k for q in TextPath((0,0),s,size=100,prop=p).to_polygons() if len(q)>3];A=[a[:,0]@np.roll(a[:,1],-1)-a[:,1]@np.roll(a[:,0],-1) for a in Q]
    if A[int(np.argmax(np.abs(A)))]<0:Q=[a[::-1] for a in Q]   # TrueType: aussen im Uhrzeigersinn
    c=CS(Q)
    if fett:c=c.offset(fett,mf.JoinType.Round)
    b=c.bounds();return c.translate([-(b[0]+b[2])/2 if mitte else -b[0],0])
def linie(P,w):
    P=np.asarray(P,float);r=[]
    for a,b in zip(P[:-1],P[1:]):r.append(CS.batch_hull([CS.circle(w/2,14).translate(a),CS.circle(w/2,14).translate(b)]))
    return CS.batch_boolean(r,U)
def poly(P):
    P=np.asarray(P,float);a=P[:,0]@np.roll(P[:,1],-1)-P[:,1]@np.roll(P[:,0],-1);return CS([P if a>0 else P[::-1]])
def wappen(H,rand=1.7,lw=1.0):
    """Drei Hoerner im Schild nach der Familientafel. Rueckgabe Schild, Rand, Hoerner; oben = +y, Mitte 0"""
    k=H/436.;f=lambda P:[(x*k,(276-y)*k) for x,y in P]
    u=np.linspace(0,1,40);l=[(-187,58),(-187,170)]+[(-187+187*q**2.0*(1-.0*q),170+324*(1-(1-q)**1.55)) for q in u[1:]];sch=poly(f(l+[(-x,y) for x,y in l[::-1][1:]]));rd=sch-sch.offset(-rand,mf.JoinType.Miter)
    t=np.linspace(0,1,70);hs=[]
    for cy,sz in((158,122),(276,116),(384,92)):
        x=sz*(-1+2*t);y=sz*(.05+.62*np.sin(np.pi*t*.92)-.30*t**2.2-.18*(1-t));w=sz*(.08+.21*t**1.4);dx,dy=np.gradient(x),np.gradient(y);q=np.hypot(dx,dy);a=np.c_[x+dy/q*w,cy-30+y-dx/q*w];e=np.c_[x-dy/q*w,cy-30+y+dx/q*w]
        h=poly(f(list(a)+list(e[::-1])))
        for j in(12,30,46,61):h=h-linie(f([a[j]+(a[j]-e[j])*.3,e[j]+(e[j]-a[j])*.3]),.62)
        s=linie(f([(-.86*sz+1.60*sz*q,cy-24-8*q-30*(1-(2*q-1)**2)) for q in np.linspace(0,1,24)]),lw)
        hs.append(h+(s-h.offset(.45,mf.JoinType.Round)))
    return sch,rd,CS.batch_boolean(hs,U)
def umlauf(sk,K,mitte,z,t0,t1):
    """Schrift aussen um den Sockel legen. K: Kontur gegen den Uhrzeigersinn, mitte: Index der Textmitte"""
    K=np.roll(K,-mitte,0);P=np.vstack([K,K[:1]]);d=np.hypot(*np.diff(P,axis=0).T);s=np.r_[0,np.cumsum(d)];Lg=s[-1];T=np.roll(K,-1,0)-np.roll(K,1,0);T/=np.hypot(*T.T)[:,None];T=np.vstack([T,T[:1]])
    m=sk.extrude(t1-t0).refine_to_length(1.2)
    def w(v):
        u=np.mod(v[:,0],Lg);p=np.c_[np.interp(u,s,P[:,0]),np.interp(u,s,P[:,1])];q=np.c_[np.interp(u,s,T[:,0]),np.interp(u,s,T[:,1])];n=np.c_[q[:,1],-q[:,0]];r=v[:,2]+t0;return np.c_[p+n*r[:,None],z+v[:,1]]
    return m.warp_batch(w)
FARBEN=(('1_Mauerwerk_grau','#A9A9A4'),('2_Gelaende_gruen','#4F7A3A'),('3_Sockel_schwarz','#1E1E20'))
def dreimf(p,teile,name,FARBEN=FARBEN):
    """3MF mit einem Objekt aus farbigen Teilen (Kernformat, Farben als basematerials)"""
    o=io.StringIO();o.write('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="de-DE" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">%s</metadata><resources><basematerials id="1">'%name)
    for n,f in FARBEN:o.write(f'<base name="{n}" displaycolor="{f}FF"/>')
    o.write('</basematerials>')
    for i,((n,f),m) in enumerate(zip(FARBEN,teile)):
        t=X(m);o.write(f'<object id="{i+2}" name="{n}" type="model" pid="1" pindex="{i}"><mesh><vertices>');o.write(''.join('<vertex x="%.6f" y="%.6f" z="%.6f"/>'%tuple(v) for v in t.vertices));o.write('</vertices><triangles>');o.write(''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(v) for v in t.faces));o.write('</triangles></mesh></object>')
    o.write(f'<object id="9" name="{name}" type="model"><components>'+''.join(f'<component objectid="{i+2}"/>' for i in range(len(teile)))+'</components></object></resources><build><item objectid="9" transform="1 0 0 0 1 0 0 0 1 138 140 0"/></build></model>')
    cfg='<?xml version="1.0" encoding="UTF-8"?>\n<config><object id="9"><metadata key="name" value="%s"/>'%name+''.join(f'<part id="{i+2}" subtype="normal_part"><metadata key="name" value="{n}"/><metadata key="extruder" value="{i+1}"/></part>' for i,(n,f) in enumerate(FARBEN))+'</object></config>'
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="application/xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',o.getvalue());z.writestr('Metadata/model_settings.config',cfg)
def unterseite(zeilen,yw,Hw,zmax=.6):
    """Einlage in der Unterseite, von unten lesbar; Hochkant der Betrachtung ist +y"""
    r=[text(s,h,fett=f).translate([0,y]) for s,h,y,f in zeilen]
    if Hw:_,a,b=wappen(Hw,1.5,.95);r+=[(a+b).translate([0,yw])]
    return CS.batch_boolean(r,U).mirror([1,0]).extrude(zmax+.01).translate([0,0,-.01])
