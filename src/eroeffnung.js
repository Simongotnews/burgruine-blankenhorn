// Eröffnung wie im Kino: Schwarz, die Lichtung blendet auf, Nebel um die alte Eiche, zum Schlag der Musik (10 s) der Schriftzug, bei 13,2 s beginnt die Erzählung.
// Vorher braucht der Browser einen Klick, sonst bleibt der Ton stumm.
export const SCHLAG=10,BEGINN=13.2;
export function eroeffnung({kamera,musik,zeit,spielen,frei,RM,stand,weiter,vorn}){const $=i=>document.getElementById(i),e=$('auftakt'),B=document.body;let an=true,los=false,t=0,titel=false;e.hidden=false;B.classList.add('auftakt');
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
const schluss=()=>{an=false;e.classList.add('fort');B.classList.remove('auftakt');$('schwarz').style.opacity='';setTimeout(()=>{e.hidden=true},2600)};
const ende=()=>{if(!an)return false;schluss();e.hidden=true;return true};
$('abeginn').onclick=()=>{if(los)return;los=true;document.title='Die Geschichte der Burg Blankenhorn';t=0;e.classList.add('los');musik()};
if(stand){/* Wiederkehrer: weitermachen oder von vorn */$('abeginn').style.display='none';$('awt').textContent=stand;$('aw').hidden=false;$('awei').onclick=()=>{if(los)return;los=true;document.title='Die Geschichte der Burg Blankenhorn';$('aw').hidden=true;an=false;weiter();/* aus dem Schwarz einblenden, sobald das neue Bild steht */setTimeout(schluss,900)};$('avorn').onclick=()=>{vorn();$('abeginn').onclick()};$('awei').focus({preventScroll:true})}else $('abeginn').focus({preventScroll:true});
return{ende,get an(){return an},tick(dt){if(!an)return;if(!los){kamera(0);return}const z=zeit();t=z>=0&&Math.abs(z-t)<3?z:t+dt;
$('schwarz').style.opacity=1-ss(1.2,8.2,t);kamera(RM?.6:t/BEGINN);if(t>=SCHLAG-.12&&!titel){titel=true;e.classList.add('titel')}if(t>=BEGINN){schluss();spielen()}}}}
