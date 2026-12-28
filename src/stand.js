// Merkt sich im Browser, wo man im Film oder in der Burg war und was schon gefunden wurde. Nichts davon verlässt das Gerät.
const N='bh_stand';
export const stand={lies(){try{const s=JSON.parse(localStorage.getItem(N));return s&&(s.w=='film'||s.w=='burg')?s:null}catch(e){return null}},
schreib(s){try{localStorage.setItem(N,JSON.stringify(s))}catch(e){}},weg(){try{localStorage.removeItem(N)}catch(e){}}};
