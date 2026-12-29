const SKIN='#e2a27c',RED='#d4472a',ICE='#8fdcf5',TUNIC='#24506e',GOLD='#e9ae45',WICK='#b9803f',HAIR='#6b4326';
// ---------- sky, mountains, water ----------
function sky(t,dx=0,dy=0,z=1){
  let q=g.createLinearGradient(0,0,0,H);q.addColorStop(0,'#0b1338');q.addColorStop(.45,'#15366a');q.addColorStop(.75,'#2a7690');q.addColorStop(1,'#5fb3a8');g.fillStyle=q;g.fillRect(0,0,W,H);
  const r=rnd(5);for(let i=0;i<150;i++){const x=(r()*1400+dx*.2+2800)%1400-160,y=r()*1500-200+dy*.35,s=1+r()*3.4,k=.55+.45*S(t*(1+r()*3)+i);if(i%9==0)fill(star4(x,y,s*5,.16),`rgba(255,246,220,${k})`);else fill(ell(x,y,s),`rgba(255,246,220,${k*.8})`)}
  // aurora: hanging paper ribbons
  [['#2fbf9b',470,.0,.50],['#46d7a8',600,1.7,.42],['#8b6fe0',350,3.1,.34]].forEach(([c,y,p,a],j)=>{const top=[],n=72;for(let i=0;i<=n;i++){const x=-60+i*1200/n;top.push([x,y+dy*.5+90*S(x/210+p+t*.5)+36*S(x/90+p*2-t*.8)])}
    for(let i=0;i<n;i++){const [x,y1]=top[i],[x2,y2]=top[i+1],h=330+60*S(i*.5+t*1.5+j)+30*S(i*1.7+j);const q=g.createLinearGradient(0,y1-h,0,y1);q.addColorStop(0,c+'00');q.addColorStop(.86,c);q.addColorStop(1,c+'00');g.save();g.globalAlpha=a*(.62+.26*S(i*.33+t*1.1+p)+.12*S(i*1.9+p));g.fillStyle=q;g.fillRect(x,Math.min(y1,y2)-h,x2-x+1,h+Math.abs(y2-y1)*0+Math.max(0,y1-Math.min(y1,y2)));g.restore()}})}
function ridge(y,c,seed,amp,dx,sh=26,snow){const r=rnd(seed),p=[[-200,H]],w=130;const o=((dx%w)+w)%w;const pk=[];for(let i=-1;i<13;i++){const k=i-Math.floor(dx/w),q=rnd(seed*31+k+500)();const x=i*w+o-100,yy=y-amp*(k%2?.25+q*.3:.65+q*.5);p.push([x,yy]);pk.push([x,yy,k])}p.push([W+300,H]);const P=poly(p);sheet(P,c,y-amp,y+260,sh,.12,-.2);
  if(snow)inside(P,()=>{for(const [x,yy,k] of pk)if(!(k%2))fill(poly([[x,yy-10],[x+66,yy+amp*.42],[x+30,yy+amp*.30],[x+8,yy+amp*.46],[x-24,yy+amp*.28],[x-60,yy+amp*.44]]),snow)})}
function wave(y,c,ph,amp,len,sh=20,foam=.5){const p=[[-80,H+80]],n=30;for(let i=0;i<=n;i++){const x=-80+i*1240/n;p.push([x,y+amp*S(x/len+ph)+amp*.4*S(x/len*2.3-ph*1.4)])}p.push([W+80,H+80]);const q=new Path2D();q.moveTo(...p[0]);for(const a of p.slice(1))q.lineTo(...a);q.closePath();sheet(q,c,y-amp,y+420,sh,.2,-.4,.2);
  const f=curve(p.slice(1,-1),true);line(f,`rgba(225,250,255,${foam})`,5)}
function floe(x,y,s,seed){const r=rnd(seed),a=[];for(let i=0;i<9;i++){const k=i/9*6.283;a.push([C(k)*(95+r()*35),S(k)*(20+r()*9)])}at(x,y,.03*S(x/60),s,()=>{sheet(poly(a.map(([p,q])=>[p,q+22])),'#5aa3bf',-20,60,14);sheet(poly(a),'#e6f7fb',-30,30,4)})}
function snow(t,n,wind,seed=9,big=1){const r=rnd(seed);for(let i=0;i<n;i++){const s=2+r()*6*big,x=((r()*1300+t*wind*(.5+s/6))%1300+1300)%1300-110,y=(r()*2000+t*(150+s*45))%2000-40;fill(ell(x+14*S(t*2+i),y,s),`rgba(240,250,255,${.35+r()*.5})`)}}
// ---------- foot ----------
function toe(L,w,col,nail,k){ // capsule pointing up, base at 0,0
  const p=curve([[-w*.86,30],[-w*.92,-L*.35],[-w*1.02,-L*.68],[-w*.72,-L*.97],[0,-L*1.07],[w*.72,-L*.97],[w*1.02,-L*.68],[w*.92,-L*.35],[w*.86,30]]);sheet(p,col,-L*1.1,40,16,.18,-.2);
  const n=curve([[-w*.52,-L*.62],[-w*.56,-L*.86],[0,-L*.97],[w*.56,-L*.86],[w*.52,-L*.62],[0,-L*.55]]);sheet(n,nail,-L,-L*.5,5,.25,-.08);
  for(const y of [.30,.38])line(curve([[-w*.45,-L*y],[0,-L*y-7],[w*.45,-L*y]],true),hex(col,-.28),5);return p}
function frost(p,L,w,a,t){inside(p,()=>{const r=rnd(8);g.globalAlpha=a;for(let i=0;i<26;i++){const x=(r()*2-1)*w,y=-r()*L*1.1,s=10+r()*26,k=r()*6;for(let j=0;j<3;j++){const q=new Path2D();q.moveTo(x-C(k+j*1.047)*s,y-S(k+j*1.047)*s);q.lineTo(x+C(k+j*1.047)*s,y+S(k+j*1.047)*s);line(q,'rgba(255,255,255,.75)',3)}}
    fill(poly([[-w*.8,-L*.2],[-w*.45,-L*1.0],[-w*.2,-L*1.05],[-w*.55,-L*.2]]),'rgba(255,255,255,.4)');g.globalAlpha=1})}
function iceToe(L,w,fr,t){const mixc=k=>{const a=[226,162,124],b=[120,208,240];return '#'+a.map((v,i)=>Math.round(mix(v,b[i],k)).toString(16).padStart(2,'0')).join('')};
  if(fr>0)glow(0,-L*.6,L*1.9,'rgba(110,215,255,1)',.5*fr*(1+.12*S(t*7)));const p=toe(L,w,mixc(fr),fr>.5?'#e4fbff':'#f3cdb5',0);if(fr>0)frost(p,L,w,fr,t);
  if(fr>.6)for(const [x,l] of [[-w*.7,60],[-w*.25,96],[w*.3,72],[w*.72,50]]){const k=ss(.6,1,fr);sheet(poly([[x-13,-L*.02-60],[x+13,-L*.02-60],[x,-60+l*k]]),'#c8f2ff',-60,40,6,.3,-.1)}}
function foot(t,fr,gone,wig){ // sole towards the basket, toes up. big toe on the left
  sheet(curve([[-150,560],[-140,300],[-185,90],[-215,-60],[-190,-150],[-60,-165],[100,-120],[205,-50],[215,40],[170,220],[130,400],[140,560]]),SKIN,-170,520,30,.12,-.34);
  line(curve([[-60,300],[-75,120],[-100,-30]],true),hex(SKIN,-.2),7);line(curve([[20,320],[20,140],[10,0]],true),hex(SKIN,-.17),6);line(curve([[80,320],[95,170],[95,40]],true),hex(SKIN,-.15),5);
  [[186,-22,70,37,.34],[124,-74,88,41,.20],[46,-110,104,45,.09],[-42,-132,122,49,.0]].forEach(([x,y,L,w,r],i)=>at(x,y,r+wig*.10*S(t*17+i*1.3),1,()=>toe(L,w,SKIN,'#f3cdb5')));
  at(-146,-116,-.10,1,()=>{if(!gone)iceToe(214,82,fr,t);else{sheet(ell(0,-6,62,22),'#8fdcf5',-30,20,6);fill(ell(0,-8,44,13),'#5fb4d6');fill(ell(0,-9,15,6),'#eefaff')}});
  // rag around the ankle
  for(const [y,c,k] of [[330,'#7d4a35',.04],[400,'#96593d',-.05],[474,'#7d4a35',.05]])at(0,y,k,1,()=>sheet(rr(-172,-44,344,92,30),c,-50,60,14))}
function weave(x0,y0,x1,y1,s=58){for(let j=0,y=y0;y<y1;j++,y+=s)for(let i=0,x=x0-(j%2)*s;x<x1;i++,x+=s*2){const c=['#b9803f','#a56f33','#c48d4b'][(i*7+j*3)%3];sheet(rr(x,y,s*1.86,s*.94,s*.34),c,y,y+s,s*.17,.18,-.25)}}
function rim(y,x0,x1,s=1){for(let x=x0;x<x1;x+=64*s)at(x,y,-.55,s,()=>sheet(rr(-24,-52,50,104,24),'#d29a55',-50,60,10,.2,-.25))}
// ---------- Thor (waist at 0,0, looking right) ----------
function face(t,look,mouth,blink){
  // hair behind
  sheet(curve([[-120,-40],[-105,-150],[0,-196],[96,-160],[70,-60],[40,60],[-60,170+10*S(t*3)],[-150,150+12*S(t*3+1)],[-128,50]]),hex2(RED,-.25),-190,170,18);
  sheet(curve([[-70,-110],[20,-140],[88,-110],[98,-30],[92,60],[20,90],[-60,60]]),SKIN,-140,90,8);
  sheet(ell(-62,-14,20,30,-.15),SKIN,-40,20,5,.05,-.25);
  // eye, brow, nose
  const e=ell(50,-32,17,blink?3:19);fill(e,'#fff8ea');if(!blink)fill(ell(50+7*C(look),-32+8*S(look),8.5),'#173049');
  sheet(curve([[74,-34],[122,2+S(t)*1],[128,24],[96,34],[72,20]]),hex2(SKIN,.05),-40,40,8);
  sheet(curve([[14,-66],[46,-84],[88,-66],[90,-48],[48,-62],[18,-48]]),hex2(RED,-.15),-90,-40,6);
  fill(ell(20,18,24,15),'rgba(214,80,50,.35)');
  // beard, in three overlapping locks
  const s=i=>12*S(t*3.4+i);
  sheet(curve([[-62,10],[-30,40],[60,44],[112,52],[128,110],[150+s(0),190],[176+s(1),290],[104+s(2),266],[70+s(1),338],[16+s(0),262],[-46+s(2),272],[-60,170],[-84,80]]),RED,10,330,20,.1,-.35);
  for(const [a,b,c] of [[-30,70,-24],[20,80,24],[72,80,92],[108,90,138]])line(curve([[a,b],[(a+c)/2+6,b+80],[c+s(a)*.7,b+165]],true),hex(RED,-.32),6);
  sheet(curve([[44,44],[86,30],[128,40],[150,74+s(3)*.4],[112,74],[84,62],[50,78],[14,82+s(4)*.4],[20,58]]),hex2(RED,.12),30,80,8);
  if(mouth)fill(ell(88,84,20,14*mouth),'#5a1418');
  // iron cap (no horns) 
  sheet(curve([[-112,-92],[-92,-170],[0,-226],[86,-186],[104,-98],[0,-116]]),'#7f93a6',-230,-90,14,.3,-.35);
  sheet(curve([[-120,-84],[-6,-114],[110,-92],[108,-66],[-6,-88],[-116,-56]]),GOLD,-115,-56,8,.2,-.25);
  for(let i=-2;i<3;i++)fill(ell(i*42,-94+Math.abs(i)*6,6),'#fbe6b0')}
const hex2=(c,k)=>'#'+hex(c,k).match(/\d+/g).map(v=>(+v).toString(16).padStart(2,'0')).join('');
function arm(x,y,a1,L1,a2,L2,w,fist=1,fr=0){ // shoulder, upper arm, forearm (angles, 0 = right, positive = down)
  const ex=x+C(a1)*L1,ey=y+S(a1)*L1,hx=ex+C(a2)*L2,hy=ey+S(a2)*L2;
  at(ex,ey,a2,1,()=>{sheet(rr(-w*.45,-w*.46,L2+w*.45,w*.92,w*.42),SKIN,-w*.5,w*.5,14);sheet(rr(L2*.30,-w*.53,L2*.44,w*1.06,14),'#7b4a2c',-w*.5,w*.5,8);for(const k of [.33,.66])sheet(rr(L2*k,-w*.55,13,w*1.1,5),GOLD,-w*.5,w*.5,3)});
  at(x,y,a1,1,()=>sheet(rr(-w*.6,-w*.62,L1+w*.95,w*1.24,w*.6),hex2(TUNIC,.1),-w*.6,w*.6,16));
  if(fist)at(hx,hy,a2,1,()=>{sheet(rr(-34,-44,88,88,30),SKIN,-46,46,10);for(let i=0;i<4;i++)sheet(rr(8,-44+i*22,52,24,11),hex2(SKIN,.06),-46,46,4,.1,-.1)});return [hx,hy]}
function man(t,look,o){ // Aurvandil: head over the rim
  sheet(curve([[-150,190],[-128,40],[-50,-6],[50,-6],[128,40],[150,190]]),'#5c7a4a',-20,190,16);
  at(-10,-70+5*S(t*6),.04*S(t*5),1,()=>{
    sheet(curve([[-78,30],[-84,-50],[-40,-100],[30,-104],[80,-50],[76,30],[0,70]]),HAIR,-110,60,14);
    sheet(curve([[-54,40],[-58,-36],[0,-62],[58,-36],[56,40],[0,76]]),'#eebb95',-60,70,6);
    for(const s of [-1,1]){fill(ell(s*24+6,-6,14,17*o),'#fff8ea');fill(ell(s*24+6+5*C(look),-6+7*S(look),6.5),'#1c2430');line(curve([[s*24-10,-34-(s>0?6:0)],[s*24+6,-42],[s*24+22,-34-(s<0?6:0)]],true),hex(HAIR,-.2),7)}
    sheet(ell(7,18,12,10),'#d99373',5,30,3);fill(ell(6,46,15,9*o),'#5a1f1c');sheet(curve([[-34,42],[-10,30],[6,34],[24,30],[48,42],[24,42],[6,40],[-12,42]]),HAIR,28,44,4)})}
function thor(t,o){ // o: {arms:'walk'|'throw', k, look, open, frost}
  const bob=6*S(t*4.4);at(0,bob,.03*S(t*2.2)+(o.lean??.05),1,()=>{
    // basket on the back
    at(-265,-330,-.10,1,()=>{
      at(18,-236,0,1.12,()=>man(t,o.look??.2,1));
      const b=curve([[-176,-214],[180,-214],[172,-40],[128,250],[-112,250],[-168,-40]]);sheet(b,'#7a4f22',-220,260,30);inside(b,()=>weave(-190,-200,200,280,46));
      rim(-216,-168,196,.86);for(const x of [-84,102])at(x,-226,0,1,()=>{for(let i=0;i<4;i++)sheet(rr(-34+i*17,-22,18,48,9),'#eebb95',-20,26,4)});
      // the foot that sticks out
      at(-150,40,-1.02,.40,()=>foot(t,o.frost??0,o.gone,o.wig??1))});
    // far arm
    if(o.arms=='walk')arm(150,-440,.95+.10*S(t*4.4),150,-.25+.12*S(t*4.4),165,82);
    // body
    const b=curve([[-190,40],[-196,-160],[-184,-380],[-120,-500],[20,-536],[150,-500],[214,-370],[222,-160],[232,40]]);sheet(b,TUNIC,-540,60,34);
    inside(b,()=>{for(let i=0;i<7;i++)line(curve([[-150+i*62,60],[-140+i*56,-120],[-120+i*46,-330]],true),hex(TUNIC,-.3),5);
      sheet(rr(-240,-150,520,66,6),'#6d3f24',-150,-84,14);for(let i=0;i<9;i++)sheet(rr(-206+i*56,-136,30,38,8),GOLD,-136,-98,4)});
    sheet(rr(-8,-166,92,98,18),GOLD,-166,-68,10);sheet(star4(38,-117,34,.38),'#8a4b20',-150,-84,2);
    // strap and fur collar
    sheet(poly([[-150,-480],[-96,-510],[214,-190],[214,-120]]),'#8b5630',-500,-150,12);
    for(let i=0;i<11;i++){const a=i/10,x=mix(-212,226,a),y=-478+96*S(a*3.1416);sheet(curve([[x-44,y-56],[x+40,y-60],[x+34,y+20],[x+8+6*S(t*4+i),y+64],[x-18,y+24]]),i%2?'#d8cdb9':'#c3b6a0',y-60,y+64,9)}
    at(40,-590,.05*S(t*2.2)-(o.up??0),1.06,()=>face(t,o.look2??.15,o.mouth??0,(t*.6%1)>.965));
    if(o.arms=='walk'){arm(-60,-420,1.05-.12*S(t*4.4),165,-.55-.10*S(t*4.4),170,92)}
    if(o.arms=='throw'){const h=arm(-40,-420,mix(-2.5,-.50,o.k),175,mix(-1.5,-.80,o.k),190,96);if(o.toe){smallToe(t,h[0]+16,h[1]-34,.62,.3)}}})}
// ---------- shots ----------
function shotFoot(t,T,o){const z=o.z,sx=o.shake?S(T*90)*o.shake:0;g.save();g.translate(W/2+sx,980+(o.oy||0));g.scale(z,z);g.rotate(o.r||0);g.translate(-W/2+(o.ox||0),-980);
  at(560,1010,.03*S(T*2),1.42,()=>foot(T,o.fr,o.gone,o.wig));
  sheet(rr(-200,1560,1500,900,40),'#7a4f22',1500,2300,40);weave(-200,1600,1300,2300,118);rim(1580,-160,1300,1.9);
  if(o.hand!=null)hand(T,o.hand,o.gone);g.restore()}
function hand(T,k,held){ // Thor's hand comes in from the right and pinches the toe
  const x=mix(1500,262,ss(0,1,k)),y=mix(560,872,ss(0,1,k));at(x,y,-.10,1.35,()=>{
    if(held)at(20,-60,.25,.98,()=>{iceToe(214,82,1,T);sheet(ell(0,14,64,24),'#5fb4d6',-10,36,4);fill(ell(0,14,18,8),'#eefaff')});
    sheet(rr(330,-190,900,330,90),hex2(TUNIC,.08),-190,140,40);for(let i=0;i<5;i++)sheet(curve([[330,-190+i*66],[410,-196+i*66],[420,-120+i*66],[300+10*S(T*4+i),-130+i*66]]),'#d8cdb9',-190,140,8);
    sheet(rr(150,-160,300,270,100),SKIN,-170,120,26);
    for(let i=2;i>=0;i--)at(190,-90+i*66,.10+i*.08,1,()=>sheet(rr(-110,-34,280,72,36),hex2(SKIN,-.05*i),-36,40,12));
    at(210,-150,-.03,1,()=>{sheet(rr(-215,-46,320,88,44),SKIN,-46,46,16);sheet(rr(-206,-34,56,44,20),'#f3cdb5',-36,14,4);line(curve([[-60,-34],[-66,0],[-58,30]],true),hex(SKIN,-.25),5)});
    })}
function river(T,x,front){ // far water, floes
  wave(1130,'#2c7f96',T*1.1+x/200,12,120,26,.35);floe((820-x*.5+4000)%1400-160,1178,.8,4);wave(1210,'#23708b',-T*1.3+x/160,14,100,20,.4);floe((250-x*.8+4000)%1500-200,1262,1.1,6)}
function shards(t,x,y,n=34){if(t<0||t>1.1)return;const r=rnd(21);for(let i=0;i<n;i++){const a=-r()*3.6+.2,v=500+r()*1300,s=8+r()*26,px=x+C(a)*v*t,py=y+S(a)*v*t+1500*t*t;at(px,py,r()*6+t*9,1,()=>fill(poly([[-s*.4,0],[0,-s],[s*.5,s*.2]]),`rgba(200,243,255,${1-t})`))}}
function smallToe(t,x,y,s,r){at(x,y,r,s,()=>{iceToe(200,66,1,t);sheet(ell(0,14,58,22),'#5fb4d6',-10,36,4);fill(ell(0,14,18,8),'#eefaff')})}
