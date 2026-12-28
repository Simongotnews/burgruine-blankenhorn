# Podest des Stecksatzes: Sockel mit Schuppenrand wie auf der Familientafel und umlaufendem Band mit allen 32 Steinmetzzeichen in Reihenfolge der Tafel.
# Das Band wird flach gedruckt (0,8 mm schwarz, darauf 0,6 mm grau), dann in die Nut geklebt. Masse in mm, zusammengesetzte Lage; Oberkante und Sitz des Gelaendes unveraendert.
import os
from druck_teile import *
OB,PB,TB,XF=10.6,6.0,-8.0,107.       # Oberkante, Sitz des Gelaendes, Standflaeche, Front
NU,NO,NT=-5.3,5.7,1.0                # Nut: unten, oben, Tiefe
BD,ZD=.8,.6                          # Band: Grundplatte, Zeichen darauf
def zeichen():
    from steinmetzzeichen import Z
    return Z
def bahn(q):
    """Umriss q ab der Frontecke (y>0) gegen den Uhrzeigersinn bis zur anderen Frontecke: Punkte, Aussennormalen, Weglaenge"""
    P=max(q.to_polygons(),key=len);P=np.asarray(P);x=P[:,0].max();e=np.where(P[:,0]>x-.05)[0];a=e[np.argmax(P[e,1])];P=np.roll(P,-a,0);j=[i for i in range(len(P)) if P[i,0]>x-.05 and P[i,1]<0][0];P=P[:j+1]
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];u=np.linspace(0,s[-1],int(s[-1]/.4));Q=np.c_[np.interp(u,s,P[:,0]),np.interp(u,s,P[:,1])]
    from scipy.ndimage import gaussian_filter1d as gf;T=np.gradient(Q,axis=0);T=np.c_[gf(T[:,0],4,mode='nearest'),gf(T[:,1],4,mode='nearest')];T/=np.hypot(*T.T)[:,None];return Q,np.c_[T[:,1],-T[:,0]],u
def biege(m,B,r0,fein=1.0):
    """flaches Teil (x Weg, y Hoehe, z nach aussen) an die Bahn legen"""
    Q,N,u=B;c=lambda x,A:np.c_[np.interp(x,u,A[:,0]),np.interp(x,u,A[:,1])]
    return m.refine_to_length(fein).warp_batch(lambda v:np.c_[c(v[:,0],Q)+c(v[:,0],N)*(v[:,2]+r0)[:,None],v[:,1]])
def schuppen(l,h,s,t):
    """zwei Reihen gestapelter Schuppen, Laenge l, Bandhoehe h, Teilung s, Relief t; flach liegend"""
    n=int(l//s);x0=(l-n*s)/2;r=[];w=h/2
    P=[(0,-.16*w),(.45*s,-.46*w),(.80*s,-.30*w),(1.02*s,0),(.80*s,.30*w),(.45*s,.46*w),(0,.16*w)]
    for j in(-1,1):
        for i in range(n):
            c=poly(P).translate([x0+i*s,j*w/2]);r+=[c.extrude(t*.55),c.offset(-.32).extrude(t)]
    return ver([m.translate([0,0,-.3]) for m in r]+[MM.cube([l,.6,t*.8+.3]).translate([0,q-.3,-.3]) for q in(-h/2-.35,h/2+.35)])
def podest(Kk):
    au=CS.batch_hull([Kk.offset(4,mf.JoinType.Round),CS.square([10,104],True).translate([XF-5,0])]);PO=au.extrude(OB-TB).translate([0,0,TB])
    for z0,z1,d0,d1 in((TB,TB+1.4,1.3,1.3),):   # Fussleiste mit Schraege
        PO=PO+au.offset(d0,mf.JoinType.Round).extrude(z1-z0).translate([0,0,z0])+ver([au.offset(d0*(1-k/5),mf.JoinType.Round).extrude(.26).translate([0,0,z1+k*.25]) for k in range(5)])
    # Zeichenband: Bahn in der Mitte der Grundplatte
    r0=-NT+BD/2+.1;B=bahn(au.offset(r0,mf.JoinType.Round));Lg=B[2][-1];ra=5.;frei=Lg-2*ra;H=NO-NU-.3
    Q=B[0];dT=np.unwrap(np.arctan2(B[1][:,1],B[1][:,0]));R=1/np.maximum(np.abs(np.gradient(dT,B[2])),1e-6);print('Umfang Band',round(frei,1),'engster Bogen',round(float(R[20:-20].min()),1),'mm')
    nut=MM.cube([frei+.6,NO-NU,9]).translate([ra-.3,NU,0]);PO=PO-biege(nut,B,-NT-r0,1.)
    n=8;st=frei/4;te=frei/32;hz=7.6;Z=zeichen();ban,zei=[],[]
    for k in range(4):
        l=st-.25;ban.append(CS.square([l,H]).translate([.125,0]).extrude(BD));c=[]
        for i in range(n):
            w={16:.62,13:.95,14:.95}.get(k*8+i,1.25)   # eng gezeichnete Zeichen feiner, sonst laufen sie zu
            q=CS.batch_boolean([linie(p,w/hz) for p in Z[k*8+i]],U);b=q.bounds();f=min(hz/(b[3]-b[1]),9.6/(b[2]-b[0]))
            q=CS.batch_boolean([linie(np.asarray(p)*f*.985,w) for p in Z[k*8+i]],U);b=q.bounds();c.append(q.translate([(i+.5)*te-(b[0]+b[2])/2,H/2-(b[1]+b[3])/2]))
        c+=[CS.square([l,.7]).translate([.125,y]) for y in(.35,H-1.05)];zei.append(CS.batch_boolean(c,U).extrude(ZD).translate([0,0,BD]))
    legen=lambda L_:ver([biege(m.translate([ra+k*st,NU+.15,0]),B,-BD/2,1.) for k,m in enumerate(L_)])
    BA,ZE=legen(ban),legen(zei)
    # Schuppenrand oben, laeuft auch ueber die Front
    B2=bahn(au);PO=PO+biege(schuppen(B2[2][-1]-3,2.9,2.35,.75).translate([1.5,8.35,0]),B2,0,.6)
    fr=schuppen(101,2.9,2.35,.75).translate([-50.5,8.35,0]);PO=PO+fr.transform(np.array([[0,0,1,XF],[1,0,0,0],[0,1,0,0]],float))
    # Front: Schablonenschrift, graues Schild wird von unten dahinter geschoben
    pt=text('BURG BLANKENHORN',6.4,schrift='/System/Library/Fonts/Supplemental/Arial Bold.ttf');br=[]
    for q in pt.to_polygons():
        q=np.asarray(q);A_=(q[:,0]@np.roll(q[:,1],-1)-q[:,1]@np.roll(q[:,0],-1))/2
        if A_<0:c=(q.min(0)+q.max(0))/2;br.append(CS([[(c[0]-.5,-1),(c[0]+.5,-1),(c[0]+.5,10),(c[0]-.5,10)]]))
    pt=pt-CS.batch_boolean(br,U);tb=pt.bounds();dm_=np.array([[0,0,1,XF-1.2],[1,0,0,0],[0,1,0,-3.0]],float);bl=(tb[2]-tb[0])/2+1.8;print('Schriftbreite',round(tb[2]-tb[0],1))
    h=6.6-TB;PO=PO-pt.extrude(5).transform(dm_)-MM.cube([3.2,2*bl+.4,h+.3]).translate([XF-4.4,-bl-.2,TB-.5])
    NS=MM.cube([1.8,2*bl,h-.6]).translate([XF-3.05,-bl,TB+.1])+pt.offset(-.12).extrude(1.35).translate([0,0,-.15]).transform(dm_);KE=MM.cube([1.2,2*bl-8,h-1]).translate([XF-4.35,-bl+4,TB+.1])
    PO=PO-Kk.offset(.3,mf.JoinType.Round).extrude(20).translate([0,0,PB])
    # Unterseite
    PO=PO-CS.batch_boolean([text(s_,h_,fett=f_).translate([0,y_]) for s_,h_,y_,f_ in(('BURGRUINE',6,30,0),('BLANKENHORN',9,14,0),('Eibensbach im Stromberg',4.4,-6,.1),('erbaut um 1220–1235',4.4,-16,.1),('1241 erstmals genannt',4.4,-26,.1),('Maßstab 1 : 240',4.,-37,.1))],U).mirror([1,0]).extrude(.61).translate([0,0,TB-.01])
    return PO,NS,KE,BA,ZE,ban,zei
def bandplatte(p,ban,zei):
    """vier Streifen flach auf einer Platte: Grundplatte schwarz, Zeichen grau"""
    a=[ver([m.translate([-m_.bounding_box()[3]/2,(k-1.5)*18-5.35,0]) for k,(m,m_) in enumerate(zip(L_,ban))]) for L_ in(ban,zei)]
    dreimf(p,a,'Zeichenband',(('Band_schwarz','#1E1E20'),('Zeichen_grau','#A9A9A4')));return a
if __name__=='__main__':
    import sys
    D=sys.argv[1]+'/';o=sys.argv[2]+'/';os.makedirs(o,exist_ok=True)
    G=L(trimesh.load(D+'02_Gelaende.ply'));Kk=G.slice(7.5).hull().simplify(.01);PO,NS,KE,BA,ZE,ban,zei=podest(Kk)
    c=PO.decompose();print('Podest Teile',[round(q.volume(),1) for q in c]);PO=max(c,key=lambda q:q.volume())
    TE={'01_Podest':PO,'10_Namensschild':NS,'14_Keil':KE,'15_Zeichenband':BA,'16_Zeichen':ZE}
    for n,m in TE.items():m=m.simplify(.01);TE[n]=m;t=X(m);t.export(o+n+'.ply');print(n,m.status().name,'dicht',t.is_watertight,'cm3',round(m.volume()/1000,1),t.bounds.round(1).tolist())
    ks=list(TE);A={**TE,'02_Gelaende':G};print('Ueberschneidungen',[(p,q,round(v,2)) for i,p in enumerate(A) for q in list(A)[i+1:] if (v:=(A[p]^A[q]).volume())>.05])
    bandplatte(o+'band.3mf',ban,zei)
