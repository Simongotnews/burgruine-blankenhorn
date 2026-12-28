// Das Innere des Palas: Vorratskeller, Wohnstube mit Herd und Schlafkammer. Einrichtung angenommen, Bodenhöhen gemessen.
import * as THREE from 'three';
const H1=1.70,H2=5.95;
export function stube({S,W,ei,zy,kb,M,mensch,richt,feuer}){const alle=[],stell=(g,x,y,z,rx,ry)=>{g.position.copy(W(x,y,z));if(rx!==undefined)richt(g,rx-x,ry-y);S.add(g);alle.push(g);return g};
const h='#6b4a2b',d='#4a3119',st='#857a68';
/* Herd an der Schildmauer mit Rauchhaube */
const FX=-18.15,FY=1.75;stell(M([kb(st,0,.18,0,1.7,.36,1.15),kb('#6c6253',0,.40,0,1.5,.08,1.0),kb('#2a231d',0,1.2,-.55,1.5,2.0,.12),kb(st,-.82,1.0,-.28,.18,1.4,.6),kb(st,.82,1.0,-.28,.18,1.4,.6),kb('#94866f',0,1.95,-.12,2.0,.26,1.0),kb('#8a7d68',0,2.35,-.24,1.7,.6,.74),kb('#7d725f',0,3.0,-.32,1.3,.9,.56),...[-.25,0,.25].map((x,i)=>zy('#2b1c12',x,.52,.05,.06,.05,.62,1.57,.5-i*.5))]),FX,FY,H1,-14,FY);
/* Tisch, Bänke, Truhe, Regal */
const bank=(x,y,rx,ry,l=1.9)=>stell(M([kb(h,0,.44,0,l,.06,.34),...[-l/2+.15,l/2-.15].map(q=>kb(d,q,.21,0,.08,.42,.3))]),x,y,H1,rx,ry);
stell(M([kb(h,0,.78,0,2.6,.07,.85),...[[-1.1,-.3],[1.1,-.3],[-1.1,.3],[1.1,.3]].map(([x,z])=>kb(d,x,.39,z,.1,.78,.1)),...[-.8,-.2,.5,1.0].map((x,i)=>zy(i%2?'#8a5136':'#7a5a34',x,.86,(i%2?.18:-.2),.09,.06,.07)),ei('#b67c3e',.15,.87,0,.17,.09,.12),zy('#d8cfb8',-.45,.92,0,.028,.028,.2),ei('#ffcf70',-.45,1.05,0,.018,.04,.018)]),-14.0,-3.6,H1,-14,0);bank(-14.0,-2.75,-14,-5);bank(-14.0,-4.45,-14,0);
bank(-16.75,.55,-18,1.3,1.5);bank(-16.6,2.95,-18,2.2,1.5);stell(M([kb('#7a3b28',0,.30,0,1.2,.5,.55),kb('#8a4a32',0,.60,0,1.24,.1,.6),kb('#2f2a26',0,.45,.29,.12,.16,.02)]),-18.2,6.0,H1,-14,6.0);stell(M([kb(h,0,.5,0,1.6,.05,.35),kb(h,0,1.0,0,1.6,.05,.35),kb(h,0,1.5,0,1.6,.05,.35),kb(d,-.8,.8,0,.05,1.6,.35),kb(d,.8,.8,0,.05,1.6,.35),...Array.from({length:12},(_,i)=>zy(['#8a5136','#6d4a2a','#a98a55'][i%3],-.6+(i%4)*.38,.60+Math.floor(i/4)*.5,0,.10,.08,.17))]),-18.4,9.0,H1,-14,9);
/* Wandbehang im Manesse-Muster gegen die Kälte */
{const c=document.createElement('canvas');c.width=256;c.height=192;const g=c.getContext('2d');g.fillStyle='#8f2a20';g.fillRect(0,0,256,192);for(let y=0;y<6;y++)for(let x=0;x<8;x++){g.save();g.translate(x*32+16,y*32+16);g.rotate(.785);g.fillStyle=(x+y)%2?'#d8a426':'#2c5596';g.fillRect(-9,-9,18,18);g.restore()}g.strokeStyle='#24150e';g.lineWidth=8;g.strokeRect(4,4,248,184);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;const m=new THREE.Mesh(new THREE.PlaneGeometry(2.8,2.0),new THREE.MeshStandardMaterial({map:t,roughness:1,side:THREE.DoubleSide}));stell(m,-18.55,3.9,H1+2.1,-14,3.9)}
/* Keller: Fässer, Säcke, Kisten */
const fass=(x,y,z)=>stell(M([zy('#6d4a2a',0,.25,0,.29,.36,.5),zy('#6d4a2a',0,.75,0,.36,.29,.5),zy('#2f2a26',0,.22,0,.335,.35,.05),zy('#2f2a26',0,.8,0,.36,.345,.05),zy('#7d5a35',0,.99,0,.26,.26,.02)]),x,y,z);
const kz=(x,y)=>W(x,y).y;for(const[x,y]of[[-17.6,10.8],[-17.6,9.9],[-17.6,9.0],[-16.7,10.9],[-13.2,-4.6],[-14,-4.8]])fass(x,y,kz(x,y));for(const[x,y]of[[-17.2,4.2],[-17.4,5.0],[-16.6,4.7]])stell(M([ei('#a8906a',0,.32,0,.36,.36,.32),zy('#8d7550',0,.68,0,.08,.06,.12)]),x,y,kz(x,y));
/* Schlafkammer: Kastenbett, Wiege, Truhe */
const bett=(x,y,c)=>stell(M([kb(d,0,.28,0,1.5,.36,2.1),kb('#e4d6b4',0,.52,0,1.38,.16,1.96),kb(c,0,.62,.28,1.44,.08,1.4),ei('#efe6cf',0,.68,-.75,.45,.10,.2),kb(h,0,.75,-1.05,1.6,1.1,.08),kb(h,0,.45,1.05,1.6,.5,.08)]),x,y,H2,-10,y);bett(-17.2,-4.2,'#2c5596');bett(-17.2,-1.4,'#8f2a20');bett(-17.2,8.6,'#47793a');
const wiege=stell(M([kb(h,0,.34,0,.42,.24,.75),kb('#e4d6b4',0,.46,0,.36,.06,.68),ei('#efc9a4',0,.52,-.2,.07,.06,.08),kb('#c9706a',0,.50,.12,.34,.06,.4),...[-.3,.3].map(z=>kb(d,0,.17,z,.6,.05,.05))]),-15.2,.6,H2,-13,.6);stell(M([kb('#6b4a2b',0,.30,0,1.2,.5,.55),kb(h,0,.60,0,1.24,.1,.6)]),-17.9,4.0,H2,-13,4.0);
/* Leute am Feuer */
const L={erzaehlerin:stell(mensch('lila',{frau:1,clip:'Sitting_Talking_Loop',saat:3}),-16.75,.62,H1,-17.9,1.6),zuhoerer:stell(mensch('blau',{clip:'Sitting_Idle_Loop',saat:9}),-16.6,2.8,H1,-17.9,1.9),
magd:stell(mensch('ocker',{frau:1,clip:'Sitting_Idle_Loop',saat:21}),-16.2,2.95,H1,-18,1.9)};
const kd=[stell(mensch('rot',{kind:1,clip:'Sitting_Idle_Loop',saat:5}),-17.0,1.15,H1-.18,-18.1,1.7),stell(mensch('gruen',{kind:1,clip:'Sitting_Talking_Loop',saat:8}),-16.95,2.2,H1-.18,-18.1,1.8)];
stell(mensch('rot',{edel:1,zwei:'blau',clip:'Idle_Talking_Loop',saat:31}),-14.6,-1.7,H1,-13,-1);stell(mensch('blau',{frau:1,edel:1,zwei:'gold',clip:'Idle_Loop',saat:33}),-13.5,-1.2,H1,-14.6,-1.7);
const amme=stell(mensch('rosa',{frau:1,clip:'Idle_Loop',saat:41}),-14.5,.6,H2,-15.2,.6);
const li=feuer(FX+.1,FY,H1+.42,.62,1);let t=0;
return{alle,leute:{erzaehlerin:L.erzaehlerin,amme},hind:[[FX,FY,1.0,1],[-14.6,-3.6,.75,1],[-13.4,-3.6,.75,1],[-16.7,.6,.45,1],[-16.5,2.9,.5,1],[-18.2,6,.6,1],[-18.4,9,.7,1],[-14.6,-1.7,.3,1],[-13.5,-1.2,.3,1],[-17.1,1.6,.5,1],[-17.2,-4.2,1.0,2],[-17.2,-1.4,1.0,2],[-17.2,8.6,1.0,2],[-15.2,.6,.4,2],[-14.5,.6,.3,2],[-17.9,4,.6,2]],
sicht(v){for(const o of alle)o.visible=v;if(!v)li.intensity=0},tick(dt){t+=dt;li.intensity=15*(.8+.2*Math.sin(t*10)+.13*Math.sin(t*21.3));wiege.rotation.z=.10*Math.sin(t*1.7)}}}
