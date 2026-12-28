// Fensterkammern, Burgtor, Kellerbogen und Himmelsleiter als saubere Geometrie, Stein für Stein.
// Lage: eigener Scan. Form und Maße: Burgwerk, Bilder 14 bis 17, 23 bis 29, 33 und 39 (nur Vorlage, kein Bild übernommen).
import * as THREE from 'three';
const {PI,cos,sin,sqrt,abs,min,max,hypot}=Math,lp=(a,b,t)=>a+(b-a)*t;
let sd=5;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
/* Innenseite der Ostmauer y=a*x+c, Außenseite y=d*x+e (Ausgleichsebenen aus dem Scan) */
const kammer=(cx,a,c,hw,z0,top,zb,zt)=>{const l=hypot(1,a),T=[1/l,a/l],N=[a/l,-1/l],o=[cx,a*cx+c],D=(.3089*-1*o[0]-15.004-o[1])/(N[1]+.3089*N[0]);return{art:'kammer',T,N,o,hw,z0,top,zb,zt,D}};
export const KAMMERN=[kammer(-16.02,-.2642,-11.322,.935,-1.93,.5,-1.15,.01),kammer(-17.2,-.2762,-11.60,.80,2.72,4.60,3.12,4.28),kammer(-14.62,-.2762,-11.60,.72,2.72,4.52,3.12,4.28)];
const TOR={T:[1,0],N:[0,1],o:[-7.2,13.40],hw:1.15,zs:.05,ri:.63,D:2.36,rb:.42},KEL={T:[0,1],N:[-1,0],o:[-9.40,-1.6],hw:.85,zs:-2.15,ri:.85,D:1.0,rb:.36};
/* Ausschnitte im Scan, damit nichts doppelt liegt */
const f=x=>x.toFixed(4);
export const AUSSCHNITT='bool aus(vec3 p){vec2 q;float u,v,b;'+KAMMERN.map(k=>`q=p.xy-vec2(${f(k.o[0])},${f(k.o[1])});u=abs(dot(q,vec2(${f(k.T[0])},${f(k.T[1])})));v=dot(q,vec2(${f(k.N[0])},${f(k.N[1])}));b=${f(k.top-k.hw)};if(v>-.45&&v<${f(k.D-.32)}&&p.z>${f(k.z0-.02)}&&(p.z<b?u<${f(k.hw+.29)}:length(vec2(u,p.z-b))<${f(k.hw+.29)}))return true;if(v>=${f(k.D-.33)}&&v<${f(k.D+.4)}&&u<.56&&p.z>${f(k.zb-.49)}&&p.z<${f(k.zt+.44)})return true;`).join('')+
[[TOR,1],[KEL,0]].map(([k,t])=>`q=p.xy-vec2(${f(k.o[0])},${f(k.o[1])});u=abs(dot(q,vec2(${f(k.T[0])},${f(k.T[1])})));v=dot(q,vec2(${f(k.N[0])},${f(k.N[1])}));b=${f(k.zs)};if(${t?'':'uY>1483.&&'}v>-.6&&v<${t?f(k.D+.45):'.3'}&&(p.z<b?u<${f(k.hw+k.rb-.01)}:length(vec2(u/${f(k.hw+k.rb-.01)},(p.z-b)/${f(k.ri+k.rb-.01)}))<1.))return true;${t?'':`if(uY>1483.&&v>-.6&&v<2.9&&length(vec2(u/.95,max(0.,p.z-b)/.93))<1.)return true;`}`).join('')+'return false;}\n';

export function oeffnungen(hL){const P=[],I=[],A=[],V=[];
/* Ein Stein auf der Fläche F(s,t): gefaste Ränder, leichte Unruhe. Die Vorderseite zeigt zum Auge. */
const bau=(k,ab)=>{const w=(u,v,z)=>[k.o[0]+u*k.T[0]+v*k.N[0],k.o[1]+u*k.T[1]+v*k.N[1],z];
const netz=(F,ss,ts,auge,off,art,r,ao,ru=0)=>{const n0=P.length/3,e=1e-3,Q=[];const pt=(s,t)=>w(...F(s,t));let fl=1;{const s=(ss[0]+ss[ss.length-1])/2,t=(ts[0]+ts[ts.length-1])/2,a=pt(s,t),b=pt(s+e,t),c=pt(s,t+e),x=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],y=[c[0]-a[0],c[1]-a[1],c[2]-a[2]],n=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]],g=w(...auge);if((g[0]-a[0])*n[0]+(g[1]-a[1])*n[1]+(g[2]-a[2])*n[2]<0)fl=-1}
ss.forEach((s,i)=>ts.forEach((t,j)=>{const a=pt(s,t),b=pt(s+e,t),c=pt(s,t+e),x=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],y=[c[0]-a[0],c[1]-a[1],c[2]-a[2]];let n=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]];const l=hypot(...n)||1;const rand=i==0||j==0||i==ss.length-1||j==ts.length-1,h=(rand?off[0]:off[1]+ru*(.5+.5*sin(a[0]*7+a[2]*9+r*40)*cos(a[1]*8-a[2]*6+r*9)))*fl/l;P.push(a[0]+n[0]*h,a[1]+n[1]*h,a[2]+n[2]*h);const fq=F(s,t);A.push(r,art,typeof ao=='function'?ao(fq[0],fq[1],fq[2]):ao);V.push(ab)}));
const m=ts.length;for(let i=0;i<ss.length-1;i++)for(let j=0;j<m-1;j++){const q=n0+i*m+j;fl>0?I.push(q,q+m,q+m+1,q,q+m+1,q+1):I.push(q,q+m+1,q+m,q,q+1,q+m+1)}};
const lin=(a,b,n)=>Array.from({length:n+1},(_,i)=>lp(a,b,i/n));
return(F,s0,s1,t0,t1,auge,ao,o={})=>{const sm=(s0+s1)/2,tm=(t0+t1)/2,L=(a,b)=>hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]),ls=L(F(sm+.01,tm),F(sm-.01,tm))/.02||1,lt=L(F(sm,tm+.01),F(sm,tm-.01))/.02||1,g=o.g||.007,fa=o.fa||.022,n=o.n||4,m=o.m||4,z=(a,b,l,q)=>[a+g/l,...lin(a+fa/l,b-fa/l,q),b-g/l];
netz(F,z(s0,s1,ls,n),z(t0,t1,lt,m),auge,[-(o.d||.02),0],0,rnd(),ao,o.ru==null?.012:o.ru)};};
const moertel=(k,ab,F,s,t,auge,ao)=>{const b=P.length;const alt=bau(k,ab);alt(F,s[0],s[1],t[0],t[1],auge,ao,{g:-.004,fa:.001,d:.012,n:s[2]||8,m:t[2]||8,ru:0});for(let i=b/3;i<P.length/3;i++){A[i*3+1]=1}};
/* Lagen: Höhen mit leichter Unregelmäßigkeit */
const lagen=(a,b,h)=>{const n=max(1,Math.round((b-a)/h)),r=[a];for(let i=1;i<n;i++)r.push(a+(b-a)*(i+(rnd()-.5)*.28)/n);r.push(b);return r};
for(const k of KAMMERN){const st=bau(k,0),{hw,z0,top,zb,zt,D}=k,d1=1.14,d2=min(2.15,D-.5),li=zt+.11,zs=top-hw,wi=.43,ey=[0,.25,(z0+top)/2],ao=(u,v)=>lp(1,.42,min(1,max(0,v)/1.7));
const W=v=>lp(hw,wi,v/d1),R=v=>lp(hw,.20,v/d1),Z=v=>lp(zs,li-.02,v/d1);
const flaeche=(F,s,t,auge)=>moertel(k,0,F,s,t,auge,ao);
/* Vorderseite: Gewändequader und Keilsteine */
const vor=[0,-3,zs];for(const sg of[-1,1]){const F=(s,t)=>[sg*s,-.03,t],L=lagen(z0,zs,.36);flaeche(F,[hw,hw+.33],[z0,zs],vor);for(let i=0;i<L.length-1;i++)st(F,hw,hw+.33,L[i],L[i+1],vor,1,{d:.05})}
{const n=hw>.85?13:11,F=(a,r)=>[-(hw+r)*cos(a),-.03,zs+(hw+r)*sin(a)];flaeche(F,[0,PI,40],[0,.33],vor);for(let i=0;i<n;i++)st(F,PI*i/n,PI*(i+1)/n,0,.33,vor,1,{d:.05,n:3})}
/* Trichter: schräge Wände, Tonne, Boden */
for(const sg of[-1,1]){const F=(v,t)=>[sg*W(v),v-.03,t<=0?z0:t<1?lp(z0,zs,t):lp(zs,Z(v),t-1)],L=[...lagen(0,1,.36/(zs-z0)),2];flaeche(F,[0,d1],[0,1],ey);flaeche(F,[0,d1],[1.001,2],ey);for(let i=0;i<L.length-1;i++){const q=.42+.3*rnd();const lo=L[i]+(i==L.length-2?.001:0);st(F,0,q,lo,L[i+1],ey,ao);st(F,q,d1,lo,L[i+1],ey,ao)}}
{const F=(v,a)=>[-W(v)*cos(a),v-.03,Z(v)+R(v)*sin(a)],ek=[0,.4,z0+.6];flaeche(F,[0,d1,10],[0,PI,36],ek);[0,.36,.74,d1].forEach((v,i,l)=>{if(i<3){const n=[9,8,7][i];for(let j=0;j<n;j++)st(F,v,l[i+1],PI*j/n,PI*(j+1)/n,ek,ao,{n:3,m:5})}})}
{const F=(s,v)=>[s*(v<d1?W(v):wi),v-.03,z0+(v>d1?(v-d1)/(d2-d1)*max(0,zb-.32-z0)*.6:0)],eo=[0,.8,z0+2];flaeche(F,[-1,1],[0,d2,16],eo);for(const[a,b,n]of[[0,.55,2],[.55,1.14,2],[1.14,d2,1]])for(let i=0;i<n;i++)st(F,-1+2*i/n,-1+2*(i+1)/n,a,b,eo,ao,{ru:.02})}
/* Stirn über dem Sturz, dann der schmale Schacht */
{const F=(s,t)=>[s*wi,d1-.03,lp(li,Z(d1)+R(d1)*sqrt(max(0,1-s*s)),t)];st(F,-.995,.995,0,1,ey,ao,{n:10})}
for(const sg of[-1,1]){const F=(v,z)=>[sg*wi,v,z],L=lagen(z0,li,.42);flaeche(F,[d1-.03,d2],[z0,li],[0,1.5,zb]);for(let i=0;i<L.length-1;i++){const q=i%2?1.5:1.78;st(F,d1-.03,q,L[i],L[i+1],[0,1.5,zb],ao);st(F,q,d2,L[i],L[i+1],[0,1.5,zb],ao)}}
{const F=(u,v)=>[u,v,li],e=[0,1.5,zb];flaeche(F,[-wi,wi],[d1-.03,d2],e);st(F,-wi,wi,d1-.03,1.62,e,ao);st(F,-wi,wi,1.62,d2,e,ao)}
/* Lichtschlitz: 21 x 116 cm, oben rund, nach außen trichterförmig */
const sw=.105,sp=zt-sw,ei=[0,1.2,(zb+zt)/2],au=[0,D+4,(zb+zt)/2],ds=.14;
for(const sg of[-1,1]){const F=(u,z)=>[sg*u,d2,z];flaeche(F,[sw,wi],[z0,sp],ei);const m=zb+.52;for(const[a,b]of[[zb,m],[m,sp]])st(F,sw,wi,a,b,ei,ao)}
{const F=(u,z)=>[u,d2,z];st(F,-wi,wi,z0,zb,ei,ao)}
{const F=(u,t)=>[u,d2,lp(sp+(abs(u)<sw?sqrt(sw*sw-u*u):0),li,t)];st(F,-wi,wi,0,1,ei,ao,{n:28})}
const w1=.255,b1=zb-.2,t1=zt+.16,q=v=>{const t=max(0,(v-d2-ds)/(D-d2-ds));return[lp(sw,w1,t),lp(zb,b1,t),lp(sp,t1-w1,t)]},hell=(u,v)=>lp(.5,1,min(1,max(0,(v-d2)/(D-d2)))),im=[0,(d2+D)/2,(zb+zt)/2];
for(const[a,b]of[[d2,d2+ds],[d2+ds,D]]){for(const sg of[-1,1]){const F=(v,t)=>{const[x,l,h]=q(v);return[sg*x,v,lp(l,h,t)]};st(F,a,b,0,.46,im,hell,{ru:.006});st(F,a,b,.46,1,im,hell,{ru:.006})}
{const F=(v,c)=>{const[x,,h]=q(v);return[-x*cos(c),v,h+x*sin(c)]};st(F,a,b,0,PI,im,hell,{m:16,ru:.004})}{const F=(v,s)=>{const[x,l]=q(v);return[s*x,v,l]};st(F,a,b,-1,1,im,hell,{ru:.006})}}
/* Außenseite: glatte Quader rund um den Trichter */
{const D1=D+.035,o={d:.10,fa:.03,ru:.02},ra=.61,un=zb-.54,ob=zt+.49,sh=t1-w1;for(const sg of[-1,1]){const F=(u,z)=>[sg*u,D1,z],L=[b1,lp(b1,sh,.36),lp(b1,sh,.7),sh];flaeche((u,z)=>[sg*u,D1-.04,z],[w1,ra],[b1,sh],au);for(let i=0;i<3;i++)st(F,w1,ra,L[i],L[i+1],au,1,o)}
const F=(u,z)=>[u,D1,z];flaeche((u,z)=>[u,D1-.04,z],[-ra,ra],[un,b1],au);st(F,-ra,.1,un,b1,au,1,o);st(F,.1,ra,un,b1,au,1,o);const G=(u,t)=>[u,D1,lp(sh+(abs(u)<w1?sqrt(w1*w1-u*u):0),ob,t)];st(G,-ra,ra,0,1,au,1,{...o,n:30})}}
/* Burgtor und Kellerbogen: Abschnitte entlang der Mauerdicke [von, bis, halbe Breite, Kämpfer, Stich] */
const bogen=(k,ab,T,zu,nk)=>{const st=bau(k,ab),{rb,D}=k,ao=(u,v)=>.62+.38*min(1,abs(v-D/2)/(D/2)),X=(q,a,r=0)=>[-(q[2]+r)*cos(a),q[3]+(q[4]+r)*sin(a)];
for(const[q,v,au]of[[T[0],-.02,-4],[T[T.length-1],D+(ab?.02:.10),D+4]]){const e=[0,au,q[3]],F=(a,r)=>{const[x,z]=X(q,a,r);return[x,v,z]};moertel(k,ab,F,[0,PI,40],[0,rb],e,1);for(let i=0;i<nk;i++)st(F,PI*i/nk,PI*(i+1)/nk,0,rb,e,1,{d:.08});for(const sg of[-1,1]){const G=(u,z)=>[sg*u,v,z],L=lagen(zu,q[3],.46);moertel(k,ab,G,[q[2],q[2]+rb],[zu,q[3]],e,1);for(let i=0;i<L.length-1;i++)st(G,q[2],q[2]+rb,L[i],L[i+1],e,1,{d:.08})}}
T.forEach((q,i)=>{const e=[0,(q[0]+q[1])/2,q[3]-.3],a=q[0]+(i?0:-.02),b=q[1]+(i==T.length-1?(ab?.02:.10):0),t=b-a>1.1?[a,lp(a,b,.52),b]:[a,b];
for(const sg of[-1,1]){const F=(v,z)=>[sg*q[2],v,z],L=lagen(zu,q[3],.46);moertel(k,ab,F,[a,b],[zu,q[3]],e,ao);for(let j=0;j<L.length-1;j++)for(let m=0;m<t.length-1;m++)st(F,t[m],t[m+1],L[j],L[j+1],e,ao)}
{const F=(v,w)=>{const[x,z]=X(q,w);return[x,v,z]};moertel(k,ab,F,[a,b,4],[0,PI,40],e,ao);for(let j=0;j<nk;j++)for(let m=0;m<t.length-1;m++)st(F,t[m],t[m+1],PI*j/nk,PI*(j+1)/nk,e,ao)}
const n=T[i+1];if(n){/* Anschlag zwischen zwei Abschnitten */const v=q[1],au=n[2]<q[2]?v-3:v+3,e=[0,au,q[3]-.5];for(const sg of[-1,1])st((s,z)=>[sg*lp(q[2],n[2],s),v,z],0,1,zu,min(q[3],n[3]),e,ao,{m:8});st((w,s)=>{const A1=X(q,w),B=X(n,w);return[lp(A1[0],B[0],s),v,lp(A1[1],B[1],s)]},0,PI,0,1,e,ao,{n:36})}})};
bogen(TOR,0,[[0,1.30,1.15,.05,.63],[1.30,1.60,1.0,.05,.52],[1.60,2.36,1.22,.12,.86]],-3.3,11);
bogen(KEL,1,[[0,.42,.85,-2.15,.85],[.42,1.0,.93,-2.12,.9]],-3.4,9);
/* Fenster in der Hofwand des Palas, nur in der bewohnten Zeit: gekuppelte Rundbogen, Form angenommen */
for(const cy of[-5.0,-1.6,3.6,8.8])for(const z0 of[2.7,6.95]){const k={T:[0,1],N:[-1,0],o:[-9.45,cy],D:1.9},st=bau(k,2),hw=.33,sp=z0+1.02,ra=1.12,ob=z0+(z0>5?1.46:1.86),un=z0-.30,ao=(u,v)=>.62+.38*min(1,abs(v-.95)/.95);
for(const[v,au]of[[-.05,-3],[1.95,5]]){const e=[0,au,z0+.7],o={d:.10,fa:.03},Fl=(u,z)=>[u,v,z],Fm=(u,z)=>[u,v+(v<0?.03:-.03),z];moertel(k,2,Fm,[-ra,-.5-hw],[un,ob],e,1);moertel(k,2,Fm,[.5+hw,ra],[un,ob],e,1);moertel(k,2,Fm,[-.17,.17],[z0,sp],e,1);moertel(k,2,Fm,[-ra,ra],[un,z0],e,1);
st(Fl,-ra,-.1,un,z0,e,1,o);st(Fl,-.1,ra,un,z0,e,1,o);const L=lagen(z0,sp,.34);for(let i=0;i<L.length-1;i++){st(Fl,-ra,-.5-hw,L[i],L[i+1],e,1,o);st(Fl,.5+hw,ra,L[i],L[i+1],e,1,o)}st(Fl,-.17,.17,z0,sp,e,1,{...o,d:.05});
for(const c of[-.5,.5]){const a=c<0?-ra:0,b=c<0?0:ra;st((u,t)=>[u,v,lp(sp+(abs(u-c)<hw?sqrt(hw*hw-(u-c)*(u-c)):0),ob,t)],a,b,0,1,e,1,{...o,n:26})}}
for(const c of[-.5,.5]){const e=[c,.95,z0+.8];for(const sg of[-1,1]){const F=(v,z)=>[c+sg*hw,v,z];st(F,-.05,.95,z0,sp,e,ao);st(F,.95,1.95,z0,sp,e,ao)}st((v,w)=>[c-hw*cos(w),v,sp+hw*sin(w)],-.05,1.95,0,PI,e,ao,{m:14});st((v,u)=>[c+u,v,z0],-.05,1.95,-hw,hw,e,ao)}}
/* Riegelloch und Nut im Gewände des Kellereingangs (Burgwerk, Bilder 28 und 29) */
{const st=bau(KEL,1);for(const[sg,a,b,c,d]of[[-1,.14,.27,-2.62,-2.47],[1,.12,.36,-2.66,-2.45]]){const n=A.length;st((v,z)=>[sg*(.85-.012),v,z],a,b,c,d,[0,.2,-2.5],.12,{ru:0,d:.001});for(let i=n;i<A.length;i+=3)A[i+1]=2}}
/* Fels im Tor mit den Karrenspuren (Burgwerk, Bilder 15 und 16) */
{const st=bau(TOR,0),F=(u,v)=>{const x=TOR.o[0]+u,y=TOR.o[1]+v,r=abs(abs(u+.04*sin(v*2))-.56),kn=max(0,1-max(abs(v-1.2)-1.3,0)/.8);return[u,v,hL(x,y)-.10+.17*kn+.03*sin(u*5+v*3)*cos(v*4-u*2)-.085*Math.exp(-r*r/.006)*kn]};const n=A.length;st(F,-1.2,1.2,-.8,3.2,[0,1.2,4],1,{n:44,m:40,ru:.008,d:.12});for(let i=n;i<A.length;i+=3)A[i+1]=3}
const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('aI',new THREE.Float32BufferAttribute(A,3));g.setAttribute('aZ',new THREE.Float32BufferAttribute(V,1));g.setIndex(I);g.computeVertexNormals();return g}

/* Himmelsleiter: Verlauf aus OpenStreetMap (Weg 38161589), Höhe aus dem amtlichen Geländemodell. Welt: x Ost, n Nord */
export const LEITER=[[-73,125],[-51,100],[-20,68],[-1,41]];
export const leiterOrt=t=>{const l=[];let L=0;for(let i=1;i<4;i++){const d=hypot(LEITER[i][0]-LEITER[i-1][0],LEITER[i][1]-LEITER[i-1][1]);l.push(d);L+=d}t=min(1,max(0,t))*L;for(let i=0;i<3;i++){if(t<=l[i]||i==2){const q=min(1,t/l[i]);return[lp(LEITER[i][0],LEITER[i+1][0],q),lp(LEITER[i][1],LEITER[i+1][1],q)]}t-=l[i]}};
export const leiterFrei=(e,n,r)=>{for(let i=0;i<=60;i++){const[a,b]=leiterOrt(i/60);if(hypot(a-e,b-n)<r+max(0,i-36)*.16)return false}for(let i=0;i<=10;i++)if(hypot(lp(-1,3,i/10)-e,lp(41,18,i/10)-n)<9)return false;return true}
/* Ergänzte Quader, die in den Torbogen ragen würden */
export const imTor=(x,y,z)=>{const u=abs(x-TOR.o[0]),b=TOR.hw+TOR.rb+.14;return y>13&&y<16.6&&z<1.6&&(z<TOR.zs?u<b:hypot(u/b,(z-TOR.zs)/(1.02+TOR.rb))<1)};
/* Himmelsleiter als verzinkte Stahltreppe: 187 Gitterroststufen (Anzahl und Material laut OpenStreetMap), Wangen, Pfosten, zwei Handläufe */
let HOE=null;const leiterProfil=hAt=>{if(HOE)return HOE;const N=600,r=[];for(let i=0;i<=N;i++){const[e,n]=leiterOrt(i/N);r.push(hAt(e,n))}let g=r.map((_,i)=>{let s=0,w=0;for(let k=-16;k<=16;k++){const q=r[min(N,max(0,i+k))],c=17-abs(k);s+=q*c;w+=c}return s/w});for(let i=1;i<=N;i++)g[i]=max(g[i],g[i-1]);g=g.map((v,i)=>max(v,r[i]-.05)+.22);for(let i=1;i<=N;i++)g[i]=max(g[i],g[i-1]);return HOE=t=>{const x=min(1,max(0,t))*N,k=min(N-1,Math.floor(x));return lp(g[k],g[k+1],x-k)}};
export const leiterHoehe=(hAt,t)=>leiterProfil(hAt)(t);
export function himmelsleiter(hAt){const h=leiterProfil(hAt),P=[],N=[],V=[],I=[],a0=h(0),a1=h(1),n=187,T=[0];for(let i=1;i<n;i++){const z=a0+(a1-a0)*i/n;let l=T[i-1],r=1;for(let k=0;k<22;k++){const m=(l+r)/2;h(m)<z?l=m:r=m}T.push(max(r,T[i-1]+.0016))}T.push(1);
const ort=t=>{const[e,o]=leiterOrt(t);return new THREE.Vector3(e,0,-o)},Y=new THREE.Vector3(0,1,0);
/* Quader entlang a->b mit Breite b9 (quer) und Dicke d; art: 0 Rohr und Wange, 1 Gitterrost */
const q=(a,b,b9,d,art)=>{const z=b.clone().sub(a),l=z.length();if(l<.01)return;z.divideScalar(l);const s=abs(z.y)>.95?new THREE.Vector3(1,0,0):new THREE.Vector3().crossVectors(Y,z).normalize(),u=new THREE.Vector3().crossVectors(z,s),c=a.clone().add(b).multiplyScalar(.5);for(const[m,p,r,x,y,w]of[[u,s,z,b9,l,d],[u.clone().negate(),z,s,l,b9,d],[s,z,u,l,d,b9],[s.clone().negate(),u,z,d,l,b9],[z,u,s,d,b9,l],[z.clone().negate(),s,u,b9,d,l]]){const k=P.length/3;for(const[f,g]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const v=c.clone().addScaledVector(m,w/2).addScaledVector(p,f*x/2).addScaledVector(r,g*y/2);P.push(v.x,v.y,v.z);N.push(m.x,m.y,m.z);V.push(art,m.y>.5?(p===s?f*x/2:g*y/2):9,m.y>.5?(p===s?g*y/2:f*x/2):9)}const A=i=>new THREE.Vector3(...P.slice((k+i)*3,(k+i)*3+3)),o0=A(0);A(1).sub(o0).cross(A(2).sub(o0)).dot(m)>0?I.push(k,k+1,k+2,k,k+2,k+3):I.push(k,k+2,k+1,k,k+3,k+2)}};
const W=.62;for(let i=0;i<n;i++){const y=a0+(a1-a0)*(i+1)/n,a=ort(T[i]),b=ort(T[i+1]);a.y=b.y=y;const z=b.clone().sub(a).setY(0).normalize();q(a.clone().addScaledVector(z,-.03),b,W*2,.045,1);q(a.clone().addScaledVector(z,-.035).add(new THREE.Vector3(0,.004,0)),a.clone().addScaledVector(z,.012).add(new THREE.Vector3(0,.004,0)),W*2,.06,2)}
const M=62,L=[];for(let i=0;i<=M;i++){const t=i/M,a=ort(t),b=ort(min(1,t+.004)),c=ort(max(0,t-.004)),z=b.sub(c).setY(0).normalize(),s=new THREE.Vector3().crossVectors(Y,z);a.y=h(t);L.push([a,s])}
for(const sg of[-1,1])for(let i=0;i<=M;i++){const p=(k,y,w=W+.05)=>L[k][0].clone().addScaledVector(L[k][1],sg*w).add(new THREE.Vector3(0,y,0));const g=p(i,0);q(new THREE.Vector3(g.x,min(g.y-.3,hAt(g.x,-g.z)-.2),g.z),p(i,1.02),.045,.045,0);if(i<M){q(p(i,1.04),p(i+1,1.04),.055,.05,3);q(p(i,.58),p(i+1,.58),.028,.028,0);q(p(i,.30),p(i+1,.30),.028,.028,0);q(p(i,-.06,W),p(i+1,-.06,W),.03,.2,0)}}
const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('aL',new THREE.Float32BufferAttribute(V,3));g.setIndex(I);const m=new THREE.Mesh(g);m.receiveShadow=m.castShadow=true;m.frustumCulled=false;return m}
