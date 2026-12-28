// Durchgehende Kameraflüge: Schlüsselpunkte in Zylinderkoordinaten um die Burg, über Kapitelgrenzen hinweg eine einzige Kurve.
// Schlüssel: [Zeit im Kapitel, Winkel in Grad (0 Nord, 90 West, 180 Süd; läuft stetig weiter), Abstand, Höhe, Blick x, y, z]
export const MITTE=[-4,1];
const kurve=P=>{const n=P.length,T=P.map(p=>p[0]),m=P.map((p,i)=>p.slice(1).map((_,j)=>{const a=P[Math.max(0,i-1)],b=P[i],c=P[Math.min(n-1,i+1)],l=(b[j+1]-a[j+1])/(b[0]-a[0]||1),r=(c[j+1]-b[j+1])/(c[0]-b[0]||1);if(!i)return r*.6;if(i==n-1)return l*.6;
/* gewichtete Steigung; bei Umkehr null, sonst höchstens das Dreifache der flacheren Seite, damit nichts überschwingt */
if(l*r<=0)return 0;const ha=b[0]-a[0],hc=c[0]-b[0],s=(l*hc+r*ha)/(ha+hc),g=3*Math.min(Math.abs(l),Math.abs(r));return Math.sign(s)*Math.min(Math.abs(s),g)}));
return t=>{if(t<=T[0])return P[0].slice(1);if(t>=T[n-1])return P[n-1].slice(1);let i=1;while(T[i]<t)i++;const h=T[i]-T[i-1],u=(t-T[i-1])/h,u2=u*u,u3=u2*u;return m[i].map((_,j)=>(2*u3-3*u2+1)*P[i-1][j+1]+(u3-2*u2+u)*h*m[i-1][j]+(3*u2-2*u3)*P[i][j+1]+(u3-u2)*h*m[i][j])}};
/* Hängt aufeinanderfolgende Kapitel mit „zug" zu einem Flug zusammen. flug(k) liefert [x,y,z,bx,by,bz] in Burgmetern */
export const fluege=S=>{let G=[],t0=0;const zu=()=>{if(!G.length)return;const P=[];for(const[s,a]of G)for(const z of s.zug){const t=a+z[0]*s.D;if(P.length&&t-P[P.length-1][0]<.02)continue;/* Abstand und Höhe logarithmisch: der Bildausschnitt wächst dadurch gleichmäßig statt ruckartig */P.push([t,z[1],Math.log(z[2]),Math.log(z[3]),...z.slice(4)])}const f=kurve(P);G.forEach(([s,a],i)=>{s.flugAn=k=>{const[w,lr,lh,x,y,z]=f(a+k*s.D),r=Math.exp(lr),h=Math.exp(lh),q=w*Math.PI/180;return[MITTE[0]+r*Math.cos(q),MITTE[1]+r*Math.sin(q),h,x,y,z]};s.anschluss=i>0});G=[];t0=0};
for(const s of S){if(!s.zug){zu();continue}if(s.neu)zu();G.push([s,t0]);t0+=s.D;if(s.ende)zu()}zu()};
