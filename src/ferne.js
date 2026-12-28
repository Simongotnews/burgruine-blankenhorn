// Weites Land um die Burg, 14 mal 14 km bis Brackenheim und Neipperg. Höhen: Terrain Tiles, Karte: OpenStreetMap (werkzeuge/gelaende/fern.py).
// Außerhalb des genauen Geländemodells. Häuser stehen auf heutigen Grundrissen (Brackenheim, Güglingen) oder sind schematisch gestreut.
import * as THREE from 'three';
const TY={f4:Float32Array,i2:Int16Array,u1:Uint8Array};
export async function ferneLaden(){const F=window.FERN,b=Uint8Array.from(atob(F.d),c=>c.charCodeAt(0));F.d='';F.buf=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}
/* x0..x1, y0..y1: Kasten des genauen Geländes, nah(e,n): dessen Höhe */
export function ferne({S,U,std,nah,x0,x1,y0,y1}){
const F=window.FERN,M=F.m,A=n=>{const[o,l,t]=M[n];return new TY[t](F.buf,o,l)},H=A('fh'),K=A('fk'),nh=(M.a1-M.a0)/100+1,cl=(v,a,b)=>Math.min(b,Math.max(a,v));
const roh=(e,n)=>{const x=cl((e-M.a0)/100,0,nh-1.001),y=cl((n-M.a0)/100,0,nh-1.001),i=x|0,j=y|0,u=x-i,v=y-j,k=j*nh+i;return((H[k]*(1-u)+H[k+1]*u)*(1-v)+(H[k+nh]*(1-u)+H[k+nh+1]*u)*v)/10};
/* Am Rand geht die grobe Höhe auf 600 m in die genaue über */
const hoehe=(e,n)=>{const a=cl(e,x0,x1),b=cl(n,y0,y1),d=Math.hypot(e-a,n-b),h=roh(e,n);if(d>=600)return h;const w=1-d/600;return h+(nah(a,b)-roh(a,b))*w*w*(3-2*w)};
const R=M.r,T=new Uint8Array(R*R*4),zb=Math.ceil(R/8);for(let j=0;j<R;j++)for(let i=0;i<R;i++)for(let c=0;c<3;c++)T[(j*R+i)*4+c]=K[(j*zb+(i>>3))*3+c]>>(7-(i&7))&1?255:0;
for(const[,e,n,g]of M.orte){const r=g?11:6,x=Math.round((e-M.a0)/20),y=Math.round((M.a1-n)/20);for(let j=-r;j<=r;j++)for(let i=-r;i<=r;i++){const q=Math.hypot(i,j)/r,X=x+i,Y=y+j;if(q<1&&X>=0&&Y>=0&&X<R&&Y<R)T[(Y*R+X)*4+3]=255*Math.min(1,(1-q)*3)}}
const tx=new THREE.DataTexture(T,R,R,THREE.RGBAFormat);tx.magFilter=tx.minFilter=THREE.LinearFilter;tx.needsUpdate=true;U.uFern={value:tx};
const wald=(e,n)=>{const i=((e-M.a0)/20)|0,j=((M.a1-n)/20)|0;return i>=0&&j>=0&&i<R&&j<R&&T[(j*R+i)*4]>127};
/* Netz mit 50 m Weite, ausgespart über dem genauen Gelände, innen mit einem abgesenkten Saum gegen Spalten */
const achse=(a,b)=>{const L=[],teil=(p,q)=>{const n=Math.max(1,Math.round((q-p)/50));for(let i=0;i<n;i++)L.push(p+(q-p)*i/n)};teil(M.a0,a);const i0=L.length;teil(a,b);const i1=L.length;teil(b,M.a1);L.push(M.a1);return[L,i0,i1]};
const[X,ia,ib]=achse(x0,x1),[Y,ja,jb]=achse(y0,y1),nx=X.length,ny=Y.length,P=new Float32Array(nx*ny*3),I=[];
for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const k=j*nx+i,e=X[i],n=Y[j],inn=i>ia&&i<ib&&j>ja&&j<jb,rand=i>=ia&&i<=ib&&j>=ja&&j<=jb;let h=rand?nah(e,n)-(inn?14:.5):hoehe(e,n);if(!rand&&wald(e,n))h+=11+5*Math.sin(e*.061+n*.047)*Math.cos(n*.083-e*.029)+4*Math.sin(e*.21)*Math.sin(n*.17);P.set([e,h,-n],k*3);if(i<nx-1&&j<ny-1&&!(i>ia&&i<ib-1&&j>ja&&j<jb-1))I.push(k,k+1,k+nx+1,k,k+nx+1,k+nx)}
const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();
const m=new THREE.Mesh(g,std({},{k:'fern',fa:'uniform sampler2D uFern;',fs:`vec2 w=vL.xz;vec4 K=texture2D(uFern,vec2((w.x-(${M.a0}.))/${M.a1-M.a0}.,(w.y+${M.a1}.)/${M.a1-M.a0}.));float n=fb(w*.02),nf=fb(w*.11);
vec3 g=mix(vec3(.105,.135,.045),vec3(.185,.205,.080),n);vec2 fc=floor(w*mat2(.92,.39,-.39,.92)/vec2(58.,140.));float fh=h1(fc);vec3 acker=(fh<.35?vec3(.38,.29,.15):fh<.6?vec3(.45,.41,.17):vec3(.25,.30,.10))*(.86+.28*nf);g=mix(g,acker,K.g*.9);
g=mix(g,mix(vec3(.30,.24,.13),vec3(.21,.28,.08),.45+.35*sin(dot(w,vec2(.6,.8))*.5)),K.b);float wa=smoothstep(.35,.65,K.r+(nf-.5)*.35);g=mix(g,mix(mix(vec3(.050,.078,.030),vec3(.125,.150,.052),smoothstep(.25,.75,fb(w*.045))),vec3(.33,.19,.055),uHe*.6),wa);
g=mix(g,vec3(.36,.29,.19)*(.8+.4*nf),K.a*(1.-wa)*.8);g=mix(g,vec3(.60,.64,.70),uSn*(1.-wa*.45));diffuseColor.rgb=g*1.2;`}));m.receiveShadow=false;m.frustumCulled=false;S.add(m);
/* Häuser im Format der Dörfer: Ost, Nord, Drehung, Länge, Breite, Boden, Art (1 alter Kern) */
const B=A('fb'),haus=[];const kern=Object.fromEntries(M.orte.map(o=>[o[0],o]));for(let i=0;i<B.length;i+=6){const e=B[i],n=B[i+1],o=[kern.Brackenheim,kern['Güglingen']].find(o=>Math.hypot(o[1]-e,o[2]-n)<230);if(e>x0&&e<x1&&n>y0&&n<y1)continue;haus.push([e,n,B[i+2],B[i+3],B[i+4],hoehe(e,n),o?1:0])}
let sd=4711;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};for(const[t,e,n]of M.orte){if(t=='Brackenheim'||t=='Güglingen'||(e>x0&&e<x1&&n>y0&&n<y1))continue;for(let i=0;i<34;i++){const a=rnd()*6.283,r=22+95*Math.sqrt(rnd()),q=e+r*Math.cos(a),s=n+r*Math.sin(a);haus.push([q,s,rnd()*3.14,9+8*rnd(),7+4*rnd(),hoehe(q,s),1])}}
return{hoehe,haus,orte:M.orte}}
