(()=>{
document.getElementById('introOpts').style.display='none';
document.querySelector('.foot').style.display='none';
const L=document.getElementById('logo'),T=document.getElementById('introLine'),M=document.getElementById('man');
const a=L.getBoundingClientRect(),b=T.getBoundingClientRect(),m=M.getBoundingClientRect();
const top=Math.min(a.top,b.top),bot=Math.max(a.bottom,b.bottom),lf=Math.min(a.left,b.left),rt=Math.max(a.right,b.right);
const manL=m.left+m.width*0.18; /* 偵探可見輪廓左緣 */
const dx=Math.round(manL/2-(lf+rt)/2),dy=Math.round(innerHeight/2-(top+bot)/2);
[L,T].forEach(e=>{e.style.transition='none';e.style.translate=dx+'px '+dy+'px'});
console.log(JSON.stringify({a,b,m,dx,dy}));
return JSON.stringify({dx,dy,manL,mL:m.left,mW:m.width})})()
