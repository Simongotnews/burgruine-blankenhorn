// Ich-Perspektive: Augenhöhe 1,65 m, Mauern aus Scan und ergänzten Steinen halten auf, passend zum Jahr.
import * as THREE from 'three';
const Z=.4,X0=-26,Y0=-20,NX=125,NY=100;
/* Drei Laufebenen: Hof und Erdgeschoss, erster Stock (1,70 m), Stube (5,95 m) */
export const EB=[null,1.70,5.95],ebene=h=>h<.9?0:h<4.2?1:2;
/* Türen: x0,x1,y0,y1,Ebene */
const TUER=[[-8.05,-6.35,11,19,0],[-12.2,-8.6,-2.4,-.8,0],[-11.95,-8.9,11.4,12.65,1],[-16.25,-15.15,12.4,16.6,1]];
export function gitter(p,f,L,hL){const s=[0,1,2].map(()=>new Uint8Array(NX*NY));const zu=(x,y)=>{const i=Math.floor((x-X0)/Z),j=Math.floor((y-Y0)/Z);return i<0||j<0||i>=NX||j>=NY?-1:j*NX+i};
for(let k=0;k<f.length;k+=3){const a=f[k]*3,b=f[k+1]*3,c=f[k+2]*3,x=(p[a]+p[b]+p[c])/3,y=(p[a+1]+p[b+1]+p[c+1])/3,z=(p[a+2]+p[b+2]+p[c+2])/3,g=hL(x,y),i=zu(x,y);if(i<0)continue;for(let e=0;e<3;e++){const u=z-(e?EB[e]:g);if(u>.75&&u<1.6&&s[e][i]<9)s[e][i]++}}
const G=[0,1,2].map(()=>new Map);for(let i=0;i<L.length;i+=8){const[x,y,z,a,l,h]=L.subarray(i,i+6),g=hL(x,y);for(let e=0;e<3;e++){const u=z-(e?EB[e]:g);if(u+h/2<.75||u-h/2>1.6)continue;const hz=Math.min(1,Math.max(0,(z+3)/14));for(let t=-l/2;t<=l/2;t+=.2){const j=zu(x+Math.cos(a)*t,y+Math.sin(a)*t);if(j<0)continue;const v=[1221.5+hz*12,z<-.6?1760:1510+(1-hz)*150],o=G[e].get(j);G[e].set(j,o?[Math.min(o[0],v[0]),Math.max(o[1],v[1])]:v)}}}
return(x,y,j,h=-2.4)=>{const e=ebene(h);for(const[a,b,c,d,q]of TUER)if(q==e&&x>a&&x<b&&y>c&&y<d)return false;const i=zu(x,y);if(i<0)return false;if(j>1224&&s[e][i]>1)return true;const v=G[e].get(i);return!!v&&j>v[0]&&j<v[1]}}
const ORT=[[[6,0],[-20,6,2]],[[9,-4],[-16,4,3]],[[10.5,6],[-14,-1,5]],[[-6,31],[-7.5,14,1.5]],[[4,3],[-13,0,5]],[[17,33],[-9,8,4]],[[11,0],[-17,3,6]]];
export function pov({hind,S,cam,O,c,Y,burg,loc,inv,hAt,wand,RM,fuss}){
let stufe=0,hb=0,an=false,ya=0,ni=0,x=0,y=0,h=0,ein=1,weg=null,tasten=new Set,stick=[0,0],zieh=null,gang=0,letzt=0;const q0=new THREE.Quaternion,p0=new THREE.Vector3,ze=new THREE.Vector3,E=new THREE.Euler(0,0,0,'YXZ'),qz=new THREE.Quaternion;
/* Höchste Fläche, auf die man von h aus treten kann */
const boden=(x,y,h=99)=>{const j=Y.value;let g=hAt(...loc(x,y));if(Math.abs(x+7.2)<1.3&&y>12.5&&y<18.5)g=Math.max(-2.5,Math.min(-1.7,g));if(j<1233.5||j>=1480)return g;const nimm=z=>{if(z>g&&z<=h+.62)g=z};
if(x>-19&&x<-9.4&&y>-6.6&&y<12.9){const tuer=y>11.25&&y<12.8;if(x<-11.3||tuer){nimm(1.70);if(x<-11.3&&!(x>-12.55&&y>-2.15&&y<1.3))nimm(5.95)}if(x>-12.5&&x<-11.35&&y>-2.2&&y<3.1)nimm(1.70+(3.05-y)/5.2*4.25)}
if(x>-9.5&&x<-8.4&&y>=5.85&&y<=12.85)nimm(y>11.05?1.70:1.70-(11.1-y)/5.2*4.1);
if(x>-17.1&&x<-14.3&&y>=12.7&&y<17.1)nimm(Math.abs(x+15.7)<.6||y>15.4?2.1:1.7);return g};
const innen=(x,y)=>x>-19&&x<18&&y>-14&&y<14.5;
const blick=(dx,dy,dz)=>{const[e,n]=loc(dx,dy);return[Math.atan2(-e,n),Math.atan2(dz,Math.hypot(dx,dy))]};
const frei=(nx,ny)=>{const j=Y.value;if(j>=1236&&j<1478)for(const[a,b,r,e]of hind.stube||[])if(ebene(hb)==e&&Math.hypot(nx-a,ny-b)<r+.22)return false;if(boden(nx,ny,hb)<hb-1.15)return false;if(ebene(hb)==0&&j>=1236&&j<1478)for(const[a,b,r]of hind)if(Math.hypot(nx-a,ny-b)<r+.25)return false;for(const[a,b]of[[.32,0],[-.32,0],[0,.32],[0,-.32]])if(wand(nx+a*(ebene(hb)?.8:1),ny+b*(ebene(hb)?.8:1),j,hb))return false;return Math.hypot(nx,ny)<320};
const auf=(dx,dy)=>{const fest=!frei(x,y);if(fest||frei(x+dx,y+dy)){x+=dx;y+=dy}else if(frei(x+dx,y))x+=dx;else if(frei(x,y+dy))y+=dy};
c.addEventListener('pointerdown',e=>{if(an&&!zieh)zieh=[e.pointerId,e.clientX,e.clientY]});
addEventListener('pointermove',e=>{if(!an||!zieh||e.pointerId!=zieh[0])return;const k=e.pointerType=='touch'?.0055:.0038;ya+=(e.clientX-zieh[1])*k;ni=Math.max(-1.25,Math.min(1.35,ni+(e.clientY-zieh[2])*k));zieh[1]=e.clientX;zieh[2]=e.clientY;if(weg)weg.frei=true});
for(const n of['pointerup','pointercancel'])addEventListener(n,e=>{if(zieh&&e.pointerId==zieh[0])zieh=null});
const T={KeyW:1,KeyA:1,KeyS:1,KeyD:1,ArrowUp:1,ArrowDown:1,ArrowLeft:1,ArrowRight:1,ShiftLeft:1};
addEventListener('keydown',e=>{if(!an||!T[e.code]||e.metaKey||e.ctrlKey||e.altKey||e.target.id=='zeit')return;tasten.add(e.code);e.preventDefault()});addEventListener('keyup',e=>tasten.delete(e.code));addEventListener('blur',()=>tasten.clear());
const S0=document.getElementById('stick'),K=S0.firstElementChild;let sp=null;const sm=e=>{const r=S0.getBoundingClientRect(),m=r.width/2;let a=(e.clientX-r.left-m)/m,b=(e.clientY-r.top-m)/m;const l=Math.hypot(a,b);if(l>1){a/=l;b/=l}stick=[a,-b];K.style.transform=`translate(${a*m*.6}px,${b*m*.6}px)`};
S0.onpointerdown=e=>{sp=e.pointerId;S0.setPointerCapture(sp);sm(e)};S0.onpointermove=e=>{if(e.pointerId==sp)sm(e)};S0.onpointerup=S0.onpointercancel=()=>{sp=null;stick=[0,0];K.style.transform=''};
const setz=(n,w9)=>{const[[a,b],[u,v,w]]=ORT[n];x=a;y=b;h=hb=boden(x,y,w9??0);[ya,ni]=blick(u-x,v-y,w-h-1.65)};
return{get an(){return an},ort:()=>[x,y,h],blick:()=>[ya,ni],dreh(a,b){ya=a;ni=b},wand,boden,frei:(a,b,c)=>{const o=hb;hb=c;const r=frei(a,b);hb=o;return r},
ein(n,ab){an=true;O.enabled=false;p0.copy(cam.position);q0.copy(cam.quaternion);ein=RM?1:0;setz(n);if(ab){[x,y]=ab;h=hb=boden(x,y,ab[4]??0);[ya,ni]=blick(ab[2]-x,ab[3]-y,-.3)}cam.near=.15;cam.far=9000;weg=null},
aus(){an=false;O.enabled=true;cam.near=1;cam.far=9000;O.target.copy(ze);weg=null;tasten.clear();stick=[0,0];zieh=null},
/* Der Erzähler führt: zu Fuß, bei Bedarf durchs Tor */
geh(n){const[[a,b],[u,v,w]]=ORT[n];if(RM){setz(n);return 600}const P=[[x,y]];if(innen(x,y)!=innen(a,b)){const t=[[-7.2,10.5],[-7.2,20.5]];P.push(...(innen(x,y)?t:t.reverse()))}P.push([a,b]);const L=[0];for(let i=1;i<P.length;i++)L.push(L[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));const l=L[L.length-1],d=Math.max(2.4,l/6.5),hz=boden(a,b,0);weg={P,L,l,d,t:0,z:blick(u-a,v-b,w-hz-1.65)};return d*1000+200},
tick(dt){if(!an)return false;const w0=(z,k)=>{let d=(z-ya)%(2*Math.PI);if(d>Math.PI)d-=2*Math.PI;if(d<-Math.PI)d+=2*Math.PI;ya+=d*Math.min(1,k)};
let v=(tasten.has('KeyW')||tasten.has('ArrowUp')?1:0)-(tasten.has('KeyS')||tasten.has('ArrowDown')?1:0)+stick[1],s=(tasten.has('KeyD')?1:0)-(tasten.has('KeyA')?1:0)+stick[0];ya-=((tasten.has('ArrowRight')?1:0)-(tasten.has('ArrowLeft')?1:0))*dt*1.7;
if(v||s)weg=null;let tempo=0;
if(weg){weg.t+=dt/weg.d;const k=Math.min(1,weg.t),m=k*k*(3-2*k)*weg.l;let i=1;while(i<weg.L.length-1&&weg.L[i]<m)i++;const a=weg.P[i-1],b=weg.P[i],g=weg.L[i]-weg.L[i-1]||1,f=Math.min(1,(m-weg.L[i-1])/g);x=a[0]+(b[0]-a[0])*f;y=a[1]+(b[1]-a[1])*f;tempo=3;if(!weg.frei){const z=k<.72&&weg.l>4?[blick(b[0]-x,b[1]-y,0)[0],.04]:weg.z;w0(z[0],dt*(k<.72?2.6:3.6));ni+=(z[1]-ni)*Math.min(1,dt*3)}if(k>=1&&(weg.nach=(weg.nach||0)+dt)>1.4)weg=null;if(k>=1)tempo=0}
else if(v||s){const l=Math.max(1,Math.hypot(v,s)),g=(tasten.has('ShiftLeft')?7:3.2)*dt/l,e=-Math.sin(ya)*v+Math.cos(ya)*s,n=Math.cos(ya)*v+Math.sin(ya)*s,[dx,dy]=inv(e*g,n*g);auf(dx,dy);tempo=3}
const hz=hb=boden(x,y,Math.max(hb,-9));h+=(hz-h)*Math.min(1,dt*9);if(tempo&&!RM){gang+=dt*8.2;if(Math.floor(gang/Math.PI)!=letzt){letzt=Math.floor(gang/Math.PI);fuss()}}
const[e,n]=loc(x,y);stufe=Math.abs(hz-h);ze.set(e,h+1.65+(RM?0:Math.abs(Math.sin(gang))*.035),-n);E.set(ni,ya,0);qz.setFromEuler(E);if(ein<1){ein=Math.min(1,ein+dt/1.8);const k=ein*ein*(3-2*ein);cam.position.lerpVectors(p0,ze,k);cam.quaternion.slerpQuaternions(q0,qz,k)}else{cam.position.copy(ze);cam.quaternion.copy(qz)}
O.target.set(0,0,-1).applyQuaternion(cam.quaternion).multiplyScalar(60).add(cam.position);return true},ORT}}
