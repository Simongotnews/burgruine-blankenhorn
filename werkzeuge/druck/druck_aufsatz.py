# Aufsatz "frueher" in einem Stueck, zweifarbig. Aufruf: druck_aufsatz.py <Ordner mit f/W,G,S.ply aus druck_burg.py> <Ausgabeordner>
from druck_frueher import *
# --- Zusammensetzen, in Druckmass
W=ver(grau)-ver(weg);S=ver(schwarz);W,S=mm(W),mm(S);print('Rohkoerper',W.status().name,S.status().name)
W=W-N;S=S-N;W=W-S
# lose Reste entfernen: nur behalten, was mit dem Hauptkoerper verbunden ist
A=(W+S).decompose();A.sort(key=lambda c:-c.volume());print('Teile',[round(c.volume(),1) for c in A[:12]]);W,S=W^A[0],S^A[0]
W0,S0=W,S
W=fugen(W,S)
W=(W-S).simplify(.01);S=S.simplify(.01);W=ver([c for c in W.decompose() if c.volume()>.5]);S=ver([c for c in S.decompose() if c.volume()>.5])
os.makedirs(Q+'a',exist_ok=True);os.makedirs(Q+'z',exist_ok=True)
for n_,m_ in(('W',W),('S',S)):t=X(m_);t.export(Q+'a/'+n_+'.ply');print(n_,m_.status().name,m_.num_tri(),'cm3',round(m_.volume()/1000,1),t.is_watertight,t.bounds.round(1).tolist())
A=W+S;c=A.decompose();print('Teile',[round(q.volume(),2) for q in c][:8],'Ueberschneidung',round((W^S).volume(),3))
u=A.bounding_box()[2];W,S=[m.translate([0,0,-u]) for m in(W,S)];T=S_=None
dreimf(Z+'Burg_um_1241_Aufsatz_2farbig.3mf',[W,S],'Burg um 1241 - Aufsatz',(FARBEN[0],('2_Dach_und_Holz_schwarz','#1E1E20')))
t=X(max((W+S).decompose(),key=lambda q:q.volume()).simplify(.008));t.export(Z+'Burg_um_1241_Aufsatz_einfarbig.stl');print('gesamt',t.is_watertight,t.extents.round(1))
