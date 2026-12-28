// Der Erzähler: eine einzige Uhr treibt Stimme, Untertitel, Kamera, Jahreszeit und Geräusche. Dadurch lässt sich alles anhalten und fortsetzen.
// Die Zeiten jedes Textstücks stehen in zeiten.json (film_schnitt.py misst sie an der Aufnahme). Neue Stimme: nur Aufnahmen und zeiten.json tauschen.
import {TEXTE} from './texte.js';
import {fluege} from './zug.js';
export {TEXTE};
const Z=window.ZEITEN||{};
/* Kamera: Einstellungen zwischen zwei Überblendungen. Der Weg wird zur Mitte hin gekürzt, die Fahrt ist eine einzige weiche Kurve, der Bildwinkel bleibt je Einstellung fest */
const fahrten=(k,ruhe=.85)=>{if(!k)return null;const F=[];k.forEach((s,i)=>{if(!i||s[3])F.push([]);F[F.length-1].push([s[0],[...s[1],...s[2]]])});
return F.map(L=>{const n=L.length,m=L[0][1].map((_,j)=>L.reduce((a,s)=>a+s[1][j],0)/n),P=L.map(s=>s[1].map((v,j)=>m[j]+(v-m[j])*ruhe)),T=L.map(s=>s[0]);
const M=P.map((p,i)=>p.map((v,j)=>{if(!i||i==n-1)return 0;const a=(v-P[i-1][j])/(T[i]-T[i-1]||1),b=(P[i+1][j]-v)/(T[i+1]-T[i]||1);return a*b<=0?0:2*a*b/(a+b)}));
const d=P.reduce((a,p)=>a+Math.hypot(p[0]-p[3],p[1]-p[4],p[2]-p[5]),0)/n;
return{ab:T[0],schnitt:!!k.find(s=>s[0]==T[0])[3],winkel:d<19?60:d<32?50:40,an(t){if(n==1||t<=T[0])return P[0];if(t>=T[n-1])return P[n-1];let i=1;while(T[i]<t)i++;const h=T[i]-T[i-1],u=(t-T[i-1])/h,u2=u*u,u3=u2*u;return P[i].map((b,j)=>(2*u3-3*u2+1)*P[i-1][j]+(u3-2*u2+u)*h*M[i-1][j]+(3*u2-2*u3)*b+(u3-u2)*h*M[i][j])}}})};
const S=TEXTE.map(x=>{const z=Z[x.n],D=z.d+z.nach+(x.plus||0),zt=v=>{if(typeof v!='string')return v;const[,i,o]=v.match(/^s(\d)([+-].*)?$/);return z.s[+i]/D+(+o||0)},L=l=>l&&l.map(([a,...r])=>[zt(a),...r]);
return{...x,D,d:z.d,u:z.u,p:L(x.p),k:L(x.k),zug:L(x.zug),innen:x.innen&&x.innen.map(zt),tag:L(x.tag),wege:x.wege&&{z:L(x.wege.z),a:L(x.wege.a)},flieger:x.flieger&&x.flieger.map(zt),fahrt:fahrten(L(x.k),x.ruhe),b:L(x.b),j:L(x.j),e:L(x.e),nebel:L(x.nebel),regen:L(x.regen),bi:L(x.bi)}});
fluege(S);
/* Zeitraffer: läuft an, hält Tempo, läuft aus */
const rampe=(u,e=.3)=>(u<e?u*u/(2*e):u>1-e?1-e-(1-u)*(1-u)/(2*e):u-e/2)/(1-e);
export const wert=(L,k)=>{if(k<=L[0][0])return L[0][1];for(let i=1;i<L.length;i++)if(k<=L[i][0]){const[a,p]=L[i-1],[b,q]=L[i];let u=(k-a)/(b-a||1);if(L[i][2])u=rampe(u);return p+(q-p)*u}return L[L.length-1][1]};
/* bild(szene,k,neu,dt) stellt die Welt, ut(text) die Untertitel, wahl(an,pause,nr) die Bedienung, spricht(v) lässt die Musik weichen, laut(name) ein Geräusch */
export function erzaehler({wecke=()=>{},bild,ut,spricht,wahl,ton,laut,anschluss}){let i=-1,t=0,an=false,pause=false,neu=true,x=null,letzt=null,red=null,vor=-1,haengt=0,zul=-1,uhr=0;const spieler={};
const stumm=()=>{if(x){x.pause();x=null}};
const hole=n=>{if(!S[n])return null;const m=S[n].n;if(!spieler[m]){const u=(window.STIMME||{})[m];if(!u)return null;const y=spieler[m]=new Audio(u);y.preload='auto';anschluss(y)}return spieler[m]};
const lade=n=>{stumm();i=n;t=0;haengt=0;zul=-1;neu=true;letzt=null;vor=-1;const y=hole(n);if(y){x=y;y.currentTime=0;y.muted=!ton();if(!pause)y.play().catch(e=>{if(e.name!='AbortError'&&x==y)x=null})}hole(n+1);wahl(true,pause,n)};
/* Welche Szene steht im Bild? Mit cut wechselt das Bild später oder früher als der Ton, der Versatz wird über 6 s weich ausgeglichen */
const E9=6,ausgleich=(u,m1)=>{const m0=1;return(u*u*u-2*u*u+u)*m0+(-2*u*u*u+3*u*u)+(u*u*u-u*u)*m1},
bildort=()=>{const c=q=>S[q]&&S[q].cut||0,D=S[i].D,a=c(i),n=c(i+1);let j=i,q=t;if(a>0&&t<a&&i){j=i-1;q=S[j].D+t}else if(n<0&&t>D+n){j=i+1;q=t-D}
const z=S[j],A=c(j),N=c(j+1),e=z.D-E9;if(A&&q<E9)q=E9*ausgleich(Math.max(0,(q-A)/(E9-A)),(E9-A)/E9);else if(N&&q>e)q=z.D-E9*ausgleich(Math.max(0,(z.D+N-q)/(E9+N)),(E9+N)/E9);return[j,Math.min(1,Math.max(0,q/z.D))]};let bi9=-1;
const api={S,get bildnr(){return bi9<0?i:bi9},get an(){return an},get pause(){return pause},get nr(){return i},get zeit(){return[t,S[i]?S[i].D:1]},los(n=0){an=true;bi9=-1;pause=false;red=null;lade(n)},
halt(v=!pause){if(!an||v==pause)return;pause=v;if(x){if(v)x.pause();else if(!x.ended)x.play().catch(()=>{})}wahl(true,pause,i)},
weiter(d){if(!an)return;const n=i+d;if(n>=S.length)return api.stopp(true);lade(Math.max(0,n))},
stopp(fertig){if(!an)return;an=false;pause=false;stumm();ut('');spricht(red=false);wahl(false,false,-1,fertig)},stumm(v){if(x)x.muted=v},
spring(k){if(!an)return;t=k*S[i].D;if(x)x.currentTime=Math.min(S[i].d,t);neu=true;vor=k},
tick(dt){if(!an||pause){uhr=0;return}const s=S[i];/* Die Bilduhr läuft immer weiter und gleicht sich sanft an die Stimme an. Steht die Stimme (Browser hält den Ton an), wird sie geweckt und springt dann auf die Bildzeit */
const jz=performance.now(),dw=uhr&&jz-uhr<1000?(jz-uhr)/1000:dt;uhr=jz;let v=1;
if(x&&!x.ended&&!x.error&&t<s.d-.05){const c=x.currentTime;if(c!=zul){if(haengt>.6&&Math.abs(c-t)>.35)x.currentTime=Math.min(s.d,t);haengt=0;zul=c;const q=c-t;if(Math.abs(q)>1.5)t=c;else v=1+Math.max(-.3,Math.min(.3,q*.8))}else{const h=haengt;haengt+=dw;if(Math.floor(haengt)>Math.floor(h)){wecke();if(x.paused)x.play().catch(()=>{})}}}
t+=dw*v;
const k=Math.min(1,t/s.D),r=t<s.d+.1||(s.D-t<.5&&i<S.length-1);if(r!=red)spricht(red=r);
let w='';if(t<s.d+.5)for(const[a,q]of s.u)if(t>=a-.12)w=q;if(w!=letzt){letzt=w;ut(w)}
{const v0=vor;vor=k;for(const[a,n]of s.e||[])if(a>v0&&a<=k)laut(n)}{const[j,q]=bildort();bild(S[j],q,neu||j!=bi9,dt,j);bi9=j;neu=false}if(t>=s.D){if(i==S.length-1)api.stopp(true);else lade(i+1)}}};return api}
