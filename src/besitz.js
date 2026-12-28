// Tafel „Zwei Hälften“: zeigt im Stil des Stammbaums, wem die Burg gehörte. Wird beim Start gezeichnet und wie ein Originalbild eingeblendet.
const L=[['Rudolf',''],['Gerlach von Breuberg','1296 gekauft'],['Konrad von Flügelau','zurückgekauft'],['Grafen von Eberstein','um 1313']],
R=[['Maria','mit Ulrich von Magenheim'],['Maria die Jüngere','mit Otto von Hohenberg'],['Burkhard von Hohenberg','']];
export function besitz(){for(const teil of[1,2]){const W=1000,H=teil==1?700:930,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
g.fillStyle='#ecd5ad';g.fillRect(0,0,W,H);g.textAlign='center';g.textBaseline='middle';
const xl=265,xr=735,y0=80,y1=225,d=125,yw=H-95;
const weg=(p,f)=>{g.lineCap='round';g.lineJoin='round';for(const[b,s]of[[17,'#3b2a18'],[11,f]]){g.lineWidth=b;g.strokeStyle=s;g.beginPath();g.moveTo(...p[0]);for(const q of p.slice(1))q.length==2?g.lineTo(...q):g.bezierCurveTo(...q);g.stroke()}};
const ast=(x,f,n)=>{const e=teil==1?y1+(n-1)*d:y1+(n-1)*d;const p=[[W/2,y0],[W/2,y0+75,x,y0+60,x,y1],[x,e]];if(teil==2)p.push([x,yw-60,W/2,yw-70,W/2,yw]);weg(p,f)};
const nl=teil==1?2:4;ast(xl,'#a3392c',nl);ast(xr,'#6f8a4a',3);
const schild=(x,y,b,t,u,voll)=>{const h=u?82:62;g.fillStyle='#0003';g.fillRect(x-b/2+5,y-h/2+6,b,h);g.fillStyle=voll||'#f8edd2';g.strokeStyle='#3b2a18';g.lineWidth=3;g.beginPath();g.rect(x-b/2,y-h/2,b,h);g.fill();g.stroke();g.lineWidth=1.2;g.strokeRect(x-b/2+6,y-h/2+6,b-12,h-12);g.fillStyle=voll?'#fff6dd':'#2b1d10';g.font='33px Fondamento';g.fillText(t,x,u?y-13:y+1);if(u){g.font='25px "IM Fell DW Pica"';g.fillText(u,x,y+20)}};
schild(W/2,y0,520,'Gottfried von Neuffen','');L.slice(0,nl).forEach(([t,u],i)=>schild(xl,y1+i*d,420,t,u));R.forEach(([t,u],i)=>schild(xr,y1+i*d,420,t,u));
if(teil==2)schild(W/2,yw,640,'Grafen von Württemberg','1321 die eine, spätestens 1327 auch die andere Hälfte','#7d2a20');
window.BELEGE['besitz'+teil]=c.toDataURL('image/webp',.9)}}
