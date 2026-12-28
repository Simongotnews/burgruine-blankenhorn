#!/usr/bin/env python3
"""Lokale Werkbank: Fotos eines Druckblatts entzerren, übereinanderlegen, restaurieren und lesen. Ohne Cloud, ohne API-Kosten.
  werkbank.py pruefen                       was ist installiert
  werkbank.py stich     <projekt.json>      Fotos deckungsgleich auf die Vorlage legen
  werkbank.py mischen   <projekt.json>      überlagern: je Bildpunkt zählt das schärfste Foto am meisten
  werkbank.py restaurieren <projekt.json>   Licht ausgleichen, entrauschen, Striche schärfen (nichts wird dazu erfunden)
  werkbank.py lesen     <projekt.json>      Text lesen: Apple Vision, dazu Ollama, wenn ein Bildmodell da ist
  werkbank.py alles     <projekt.json>      alle Schritte und Bericht
  werkbank.py dienst    [--port 8791]       Schnittstelle für n8n, nur auf diesem Rechner erreichbar
"""
import sys,os,json,subprocess,shutil,base64,urllib.request,difflib,html,threading,argparse
from pathlib import Path
HIER=Path(__file__).resolve().parent;OLL=os.environ.get('OLLAMA_HOST','http://127.0.0.1:11434')
if not OLL.startswith('http'):OLL='http://'+OLL
def sag(*a):print(*a,file=sys.stderr,flush=True)
class Projekt:
    def __init__(s,p):
        s.p=Path(p).resolve();s.d=json.loads(s.p.read_text());b=s.p.parent;s.aus=(b/s.d.get('ausgabe',s.p.stem)).resolve();s.aus.mkdir(parents=True,exist_ok=True);s.pf=lambda q:(b/q) if not os.path.isabs(q) else Path(q);s.b,s.h=s.d['blatt']
def lade(pr,q):
    import cv2;p=pr.pf(q['datei'])
    if p.suffix.lower() in('.heic','.heif'):
        t=pr.aus/(p.stem+'_roh.png')
        if not t.exists():subprocess.run(['sips','-s','format','png',str(p),'--out',str(t)],check=True,stdout=subprocess.DEVNULL)
        p=t
    im=cv2.imread(str(p),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
    if im is None:raise SystemExit(f'Foto nicht lesbar: {p}')
    d=q.get('drehen',0);return im if not d else cv2.rotate(im,{90:0,180:1,270:2}[d])
def lagen(pr,neu=False):
    """Homographien Foto -> Blatt. Erstes Foto: vier Ecken von Hand, die anderen über SIFT-Merkmale."""
    import cv2,numpy as np
    f=pr.aus/'lagen.json'
    if f.exists() and not neu and f.stat().st_mtime>pr.p.stat().st_mtime:return json.loads(f.read_text())
    F=pr.d['fotos'];v=F[0];z=np.float32([(0,0),(pr.b,0),(pr.b,pr.h),(0,pr.h)]);H0=cv2.getPerspectiveTransform(np.float32(v['ecken']),z)
    cl=cv2.createCLAHE(3,(16,16));gr=lambda i:cl.apply(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY));sf=cv2.SIFT_create(40000,contrastThreshold=.02)
    ref=gr(cv2.warpPerspective(lade(pr,v),H0,(pr.b,pr.h),flags=cv2.INTER_CUBIC));kr,dr=sf.detectAndCompute(ref,None);L={v['name']:{'H':H0.tolist(),'fehler':0,'treffer':0}}
    for q in F[1:]:
        k,d=sf.detectAndCompute(gr(lade(pr,q)),None);m=[a for a,b in cv2.BFMatcher().knnMatch(d,dr,k=2) if a.distance<.75*b.distance]
        if len(m)<30:sag(q['name'],'übersprungen: nur',len(m),'gemeinsame Merkmale');continue
        A=np.float32([k[a.queryIdx].pt for a in m]);B=np.float32([kr[a.trainIdx].pt for a in m]);H,ok=cv2.findHomography(A,B,cv2.USAC_MAGSAC,6,maxIters=20000,confidence=.9999)
        ok=ok.ravel()>0;e=float(np.median(np.linalg.norm(cv2.perspectiveTransform(A[None],H)[0]-B,axis=1)[ok]))
        if ok.sum()<40 or e>8:sag(q['name'],'übersprungen: Lage unsicher',int(ok.sum()),round(e,1));continue
        L[q['name']]={'H':H.tolist(),'fehler':round(e,2),'treffer':int(ok.sum())};sag(q['name'],'passt:',int(ok.sum()),'Punkte, Abweichung',round(e,2),'px')
    f.write_text(json.dumps(L));return L
def ausschnitt(pr,q,L,box,s,fein=None):
    """Foto im Blattausschnitt. fein: Graubild, auf das örtlich nachgezogen wird."""
    import cv2,numpy as np
    x0,y0,x1,y1=box;T=np.array([[s,0,-x0*s],[0,s,-y0*s],[0,0,1.]]);g=(round((x1-x0)*s),round((y1-y0)*s));M=T@np.array(L[q['name']]['H']);im=lade(pr,q)
    w=cv2.warpPerspective(im,M,g,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);m=cv2.warpPerspective(np.full(im.shape[:2],255,'u1'),M,g)
    if fein is not None:
        n=lambda a:cv2.createCLAHE(3,(8,8)).apply(cv2.GaussianBlur(a,(0,0),2*s));r=n(cv2.cvtColor(w,cv2.COLOR_BGR2GRAY));r=np.where(m>0,r,n(fein))
        d=cv2.DISOpticalFlow_create(1);d.setFinestScale(2);fl=cv2.GaussianBlur(d.calc(n(fein),r.astype('u1'),None),(0,0),14*s);fl=np.clip(fl,-14*s,14*s)
        Y,X=np.mgrid[:g[1],:g[0]].astype('f4');w,m=[cv2.remap(a,X+fl[...,0],Y+fl[...,1],i,borderMode=cv2.BORDER_REPLICATE) for a,i in((w,cv2.INTER_CUBIC),(m,cv2.INTER_NEAREST))]
    return w,m
def bereiche(pr):return pr.d.get('bereiche') or {'blatt':{'box':[0,0,pr.b,pr.h],'massstab':1}}
def stich(pr):
    import cv2
    L=lagen(pr,True)
    for n,b in bereiche(pr).items():
        f=None
        for q in pr.d['fotos']:
            if q['name'] not in L:continue
            w,m=ausschnitt(pr,q,L,b['box'],b.get('massstab',2),f)
            if f is None:f=cv2.cvtColor(w,cv2.COLOR_BGR2GRAY)
            cv2.imwrite(str(pr.aus/f'{n}__{q["name"]}.png'),cv2.merge([w,m]))
    return{'lagen':{k:{a:v[a] for a in('fehler','treffer')} for k,v in L.items()}}
def licht(w):
    import cv2,numpy as np
    k=max(1,min(w.shape[:2])//220);s=cv2.resize(w,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA);p=cv2.GaussianBlur(cv2.dilate(cv2.medianBlur(s,5),np.ones((9,9))),(0,0),12);return cv2.resize(p,w.shape[1::-1]).astype('f4')
def mischen(pr):
    import cv2,numpy as np
    if not (pr.aus/'lagen.json').exists():stich(pr)
    for n in bereiche(pr):
        S=W=0;Z=None
        for q in pr.d['fotos']:
            f=pr.aus/f'{n}__{q["name"]}.png'
            if not f.exists():continue
            a=cv2.imread(str(f),-1);w=a[...,:3];m=(cv2.erode(a[...,3],np.ones((9,9)))>200).astype('f4');v=np.clip(w/np.maximum(licht(w),20),0,1.15)
            g=cv2.cvtColor(w,cv2.COLOR_BGR2GRAY).astype('f4');sch=cv2.GaussianBlur(cv2.Laplacian(cv2.GaussianBlur(g,(0,0),1.2),cv2.CV_32F)**2,(0,0),14);c=cv2.GaussianBlur((sch**1.5+1e-4)*m,(0,0),5)*m+1e-9
            S=S+v*c[...,None];W=W+c
        cv2.imwrite(str(pr.aus/f'{n}_gemischt.png'),(np.clip(S/W[...,None],0,1)*255).astype('u1'))
    return{'gemischt':list(bereiche(pr))}
def restaurieren(pr):
    import cv2,numpy as np
    if not (pr.aus/f'{next(iter(bereiche(pr)))}_gemischt.png').exists():mischen(pr)
    for n in bereiche(pr):
        i=cv2.imread(str(pr.aus/f'{n}_gemischt.png'));i=cv2.fastNlMeansDenoisingColored(i,None,4,7,5,15);g=cv2.GaussianBlur(i,(0,0),2.2);i=cv2.addWeighted(i,1.7,g,-.7,0)
        t=np.array(pr.d.get('papier',[168,205,233]),'f4')/255;cv2.imwrite(str(pr.aus/f'{n}_restauriert.png'),np.clip(i*t,0,255).astype('u1'))
    return{'restauriert':list(bereiche(pr))}
def vision(p):
    b=HIER/'.bau/lesen'
    if not b.exists() or b.stat().st_mtime<(HIER/'lesen.swift').stat().st_mtime:
        b.parent.mkdir(exist_ok=True);subprocess.run(['swiftc','-O',str(HIER/'lesen.swift'),'-o',str(b)],check=True)
    z=json.loads(subprocess.run([str(b),str(p)],check=True,capture_output=True,text=True).stdout);return sorted(z,key=lambda a:(round(a['y'],2),a['x']))
def ollama(weg,d=None,zeit=600):
    r=urllib.request.Request(OLL+weg,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'})
    with urllib.request.urlopen(r,timeout=zeit) as a:return json.load(a)
def bildmodell(pr=None):
    w=(pr.d.get('ollama_modell') if pr else None) or os.environ.get('WERKBANK_MODELL')
    try:
        for m in ollama('/api/tags',zeit=4)['models']:
            if w and m['name']!=w:continue
            if 'vision' in ollama('/api/show',{'model':m['name']},8).get('capabilities',[]):return m['name']
    except Exception:pass
def lesen(pr):
    import cv2
    M=bildmodell(pr);E={};
    for n,b in bereiche(pr).items():
        if not b.get('text'):continue
        q=pr.aus/f'{n}_gemischt.png'
        if not q.exists():mischen(pr)
        i=cv2.imread(str(q));z=b.get('zeilen',8);h=i.shape[0];st=max(1,round(b.get('streifen',4)));L=[];O=[]
        for k in range(st):
            y0=max(0,h*k//st-h//(st*8));t=pr.aus/f'.{n}_{k}.png';s=i[y0:h*(k+1)//st];f=max(1,min(3,3600/s.shape[1]));cv2.imwrite(str(t),cv2.resize(s,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC))
            L+=[dict(a,streifen=k) for a in vision(t)]
            if M:
                r=ollama('/api/generate',{'model':M,'stream':False,'options':{'temperature':0,'num_predict':900},'images':[base64.b64encode(t.read_bytes()).decode()],'prompt':'Schreibe den deutschen Text auf diesem Bild Zeile für Zeile genau ab. Unlesbare Wörter ersetzt du durch […]. Ergänze nichts, erkläre nichts.'});O+=r['response'].strip().splitlines()
            t.unlink()
        A=[a['text'] for a in L];E[n]={'vision':L,'ollama':O,'modell':M}
        (pr.aus/f'{n}_lesevorschlag.md').write_text(f'# {n}: Lesevorschlag, von Hand prüfen\n\n## Apple Vision (Sicherheit in Klammern)\n'+''.join(f"- {a['text']} ({a['sicher']:.1f})\n" for a in L)+(f'\n## Ollama, {M}\n'+''.join(f'- {a}\n' for a in O) if M else '\nKein Bildmodell in Ollama gefunden.\n'))
        # Übereinstimmung mit der geprüften Abschrift, falls vorhanden
        ab=b.get('abschrift')
        if ab and pr.pf(ab).exists():
            s=pr.pf(ab).read_text().split();E[n]['deckung']={k:round(difflib.SequenceMatcher(None,s,' '.join(v).split(),autojunk=False).ratio(),2) for k,v in(('vision',A),('ollama',O)) if v}
    (pr.aus/'lesen.json').write_text(json.dumps(E,ensure_ascii=False,indent=1));return{n:{'zeilen':len(v['vision']),'modell':v['modell'],'deckung':v.get('deckung')} for n,v in E.items()}
def bericht(pr,R):
    t=['<!doctype html><meta charset=utf-8><title>Werkbank</title><style>body{font:16px/1.5 Georgia,serif;max-width:1200px;margin:30px auto;padding:0 20px;background:#f3e6cb;color:#2b1d12}img{max-width:100%;border:1px solid}div{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:12px}pre{white-space:pre-wrap}</style><h1>',html.escape(pr.d.get('titel',pr.p.stem)),'</h1><pre>',html.escape(json.dumps(R,ensure_ascii=False,indent=1)),'</pre>']
    for n in bereiche(pr):t+=['<h2>',html.escape(n),'</h2><div>']+[f'<figure><img loading=lazy src="{html.escape(p.name)}"><figcaption>{html.escape(p.stem)}</figcaption></figure>' for p in sorted(pr.aus.glob(f'{n}_*.png'))]+['</div>']
    (pr.aus/'bericht.html').write_text(''.join(t));return str(pr.aus/'bericht.html')
def alles(pr):
    R={}
    for n,f in(('stich',stich),('mischen',mischen),('restaurieren',restaurieren),('lesen',lesen)):sag('…',n);R[n]=f(pr)
    R['bericht']=bericht(pr,R);return R
def pruefen(_=None):
    R={};
    for m in('numpy','cv2','PIL'):
        try:R[m]=__import__(m).__version__
        except Exception:R[m]='fehlt: ./einrichten.sh'
    R['apple_vision']=bool(shutil.which('swiftc'));R['ollama_bildmodell']=bildmodell() or 'keins'
    try:R['n8n']=urllib.request.urlopen('http://127.0.0.1:5678/healthz',timeout=3).status==200
    except Exception:R['n8n']='läuft hier nicht'
    return R
SCHRITTE={'stich':stich,'mischen':mischen,'restaurieren':restaurieren,'lesen':lesen,'alles':alles}
def dienst(port):
    """POST /<schritt> {"projekt":"tafel"} ; nur Projekte aus werkbank/projekte, nur 127.0.0.1, eins nach dem anderen."""
    from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
    S=threading.Lock()
    class A(BaseHTTPRequestHandler):
        def ant(s,c,d):
            b=json.dumps(d,ensure_ascii=False).encode();s.send_response(c);s.send_header('Content-Type','application/json; charset=utf-8');s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)
        def erlaubt(s):return s.headers.get('Host','').split(':')[0] in('127.0.0.1','localhost','host.docker.internal') and not s.headers.get('Origin')
        def do_GET(s):s.ant(200,{'projekte':sorted(p.stem for p in (HIER/'projekte').glob('*.json') if p.name[0]!='.'),**pruefen()}) if s.erlaubt() else s.ant(403,{'fehler':'nicht erlaubt'})
        def do_POST(s):
            if not s.erlaubt():return s.ant(403,{'fehler':'nicht erlaubt'})
            try:
                n=min(int(s.headers.get('Content-Length',0)),65536);d=json.loads(s.rfile.read(n) or b'{}');P={p.stem:p for p in (HIER/'projekte').glob('*.json')};f=SCHRITTE.get(s.path.strip('/'));p=P.get(str(d.get('projekt')))
                if not f or not p:return s.ant(404,{'fehler':'Schritt oder Projekt unbekannt','schritte':list(SCHRITTE),'projekte':list(P)})
                if not S.acquire(blocking=False):return s.ant(409,{'fehler':'Es läuft schon ein Auftrag'})
                try:s.ant(200,f(Projekt(p)))
                finally:S.release()
            except (Exception,SystemExit) as e:s.ant(500,{'fehler':str(e)})
        def log_message(s,*a):sag(a[0]%a[1:])
    sag(f'Werkbank hört auf http://127.0.0.1:{port}');ThreadingHTTPServer(('127.0.0.1',port),A).serve_forever()
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('schritt',choices=['pruefen','dienst',*SCHRITTE]);a.add_argument('projekt',nargs='?');a.add_argument('--port',type=int,default=8791);o=a.parse_args()
    if o.schritt=='dienst':dienst(o.port)
    elif o.schritt=='pruefen':print(json.dumps(pruefen(),ensure_ascii=False,indent=1))
    else:
        if not o.projekt:a.error('projekt fehlt')
        print(json.dumps(SCHRITTE[o.schritt](Projekt(o.projekt)),ensure_ascii=False,indent=1))
