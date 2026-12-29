// PAPER CUT kit: every shape is a sheet of paper (gradient, soft shadow, lit edge). Pure function of time, no libraries.
const W=1080,H=1920,cv=document.querySelector('canvas'),g=cv.getContext('2d');
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{const k=cl((x-a)/(b-a));return k*k*(3-2*k)}, mix=(a,b,k)=>a+(b-a)*k, S=Math.sin, C=Math.cos;
const rnd=s=>{let a=s*7919+13;return()=>{a=(a*1664525+1013904223)%4294967296;return a/4294967296}};
const back=k=>{k=cl(k);const c=1.9;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
const hex=(c,k)=>{const n=parseInt(c.slice(1),16),f=v=>cl(Math.round(k>0?v+(255-v)*k:v*(1+k)),0,255);return `rgb(${f(n>>16)},${f(n>>8&255)},${f(n&255)})`};
const at=(x,y,r,s,f)=>{g.save();g.translate(x,y);g.rotate(r);g.scale(s,Array.isArray(s)?s[1]:s);f();g.restore()};
// smooth closed (or open) curve through points
function curve(p,open){const q=new Path2D(),n=p.length,P=i=>open?p[cl(i,0,n-1)]:p[(i+n)%n];q.moveTo(...p[0]);
  for(let i=0;i<(open?n-1:n);i++){const a=P(i-1),b=P(i),c=P(i+1),d=P(i+2),k=1/6;q.bezierCurveTo(b[0]+(c[0]-a[0])*k,b[1]+(c[1]-a[1])*k,c[0]-(d[0]-b[0])*k,c[1]-(d[1]-b[1])*k,c[0],c[1])}
  if(!open)q.closePath();return q}
const poly=p=>{const q=new Path2D();p.forEach((a,i)=>i?q.lineTo(...a):q.moveTo(...a));q.closePath();return q};
const ell=(x,y,a,b=a,r=0)=>{const q=new Path2D();q.ellipse(x,y,a,b,r,0,7);return q};
const rr=(x,y,w,h,r)=>{const q=new Path2D();q.roundRect(x,y,w,h,r);return q};
// a sheet: path, colour, y range of the gradient, shadow depth, brightness top/bottom
function sheet(p,c,y0=-300,y1=300,sh=22,hi=.16,lo=-.28,edge=.35){
  g.save();g.shadowColor='rgba(2,6,18,.62)';g.shadowBlur=sh*1.5;g.shadowOffsetX=sh*.35;g.shadowOffsetY=sh*.7;
  const q=g.createLinearGradient(0,y0,0,y1);q.addColorStop(0,hex(c,hi));q.addColorStop(1,hex(c,lo));g.fillStyle=q;g.fill(p);g.restore();
  if(edge){g.save();g.clip(p);g.translate(2,3);g.lineWidth=5;g.strokeStyle=`rgba(255,240,215,${edge})`;g.globalCompositeOperation='soft-light';g.stroke(p);g.restore()}}
const inside=(p,f)=>{g.save();g.clip(p);f();g.restore()};
const line=(p,c,w)=>{g.save();g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.stroke(p);g.restore()};
const fill=(p,c)=>{g.fillStyle=c;g.fill(p)};
function glow(x,y,r,c,a){g.save();g.globalCompositeOperation='lighter';g.globalAlpha=a;const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,c);q.addColorStop(.35,c.replace(/[\d.]+\)$/,'.28)'));q.addColorStop(1,c.replace(/[\d.]+\)$/,'0)'));g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r);g.restore()}
function star4(x,y,r,k=.12,rot=0){const q=[];for(let i=0;i<8;i++){const a=i*Math.PI/4+rot,e=i%2?r*k:r;q.push([x+C(a)*e,y+S(a)*e])}return poly(q)}
const GRAIN=(()=>{const c=new OffscreenCanvas(540,960),x=c.getContext('2d'),d=x.createImageData(540,960),r=rnd(3);for(let i=0;i<d.data.length;i+=4){const v=128+(r()-.5)*62+(r()-.5)*40;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);return c})();
function finish(){g.save();g.globalCompositeOperation='soft-light';g.globalAlpha=.55;g.drawImage(GRAIN,0,0,W,H);g.restore();
  const q=g.createRadialGradient(W/2,860,500,W/2,900,1250);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,'rgba(2,4,14,.72)');g.fillStyle=q;g.fillRect(0,0,W,H)}
