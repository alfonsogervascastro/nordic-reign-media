// timings come from the voice (TM.S line starts, TM.W word times)
const L=TM.S,w=TM.W,DUR=TM.dur,A=L[1]-.12,B=L[2]-.10,CC=L[3]-.05,SNAP=w[3][2]+.12,D=w[3][5]-.12,THROW=w[3][6]+.05,HIT=w[3][10]+.18,Z=L[4]-.02;
function shot(T){
  if(T<A){const k=T/A;sky(T,0,0);at(790,300,0,1,()=>{const p=.75+.25*S(T*8);glow(0,0,260,'rgba(170,235,255,1)',.8*p);fill(star4(0,0,120*p,.09),'#f4fdff')});snow(T,40,-60,9,1);shotFoot(T,T,{z:1.02+.16*ss(0,.5,T)+.10*k,fr:1,wig:.8,oy:20,ox:40})}
  else if(T<B){const t=T-A,k=t/(B-A),x=t*150;g.save();const z=mix(1.0,1.2,ss(.45,1,k));g.translate(W/2,1000);g.scale(z,z);g.translate(-W/2+mix(0,70,ss(.45,1,k)),-1000+mix(0,60,ss(.45,1,k)));
    sky(T,-x*.3);ridge(1010,'#2b5f86',3,330,-x*.15,20,'#cfe9f2');ridge(1100,'#1d4668',7,210,-x*.35,24,'#a9d3e2');river(T,x);
    at(590,1390,0,1.06,()=>thor(T,{arms:'walk',look:2.6,frost:0}));
    wave(1330,'#1c5c78',T*1.8,20,95,30,.75);floe((1000-x*1.5+6000)%1700-300,1420,1.4,11);wave(1470,'#164a66',-T*1.6+2,24,120,30,.55);wave(1640,'#103a54',T*1.4,26,150,34,.4);
    g.restore();snow(T,90,-330,9,1.2)}
  else if(T<CC){const t=T-B,fr=ss(w[2][4]-.35,w[2][6]+.35,T);sky(T,0,0);snow(T,120,-520,12,1.6);shotFoot(t,T,{z:1.12+.12*ss(0,2.2,t),fr,wig:1.6*(1-fr)+.2,shake:3*ss(.3,1,fr),oy:40,ox:40})}
  else if(T<D){const t=T-CC,g2=T>SNAP;const k=g2?1-ss(SNAP+.05,SNAP+.5,T):ss(0,.42,t);sky(T,0,0);snow(T,60,-300,12,1.4);
    const sh=g2?26*Math.exp(-(T-SNAP)*7):4*ss(.4,SNAP-CC,t);g.save();shotFoot(t,T,{z:1.24+(g2?.10*Math.exp(-(T-SNAP)*5):0),fr:1,gone:g2,wig:g2?3:.2,shake:sh,hand:k,oy:40,ox:40});
    g.restore();shards(T-SNAP,330,560);if(g2){fill(rr(0,0,W,H,0),`rgba(235,252,255,${.9*Math.exp(-(T-SNAP)*11)})`)}}
  else {// throw, then the star
    const t=T-D,pan=ss(THROW-.05,HIT-.05,T),dn=ss(Z-.1,Z+.9,T),cam=mix(0,700,pan)-dn*250,burst=T-HIT;g.save();
    sky(T,0,cam*.7);const SX=690,SY=-130;                         // star, in world coordinates
    g.translate(0,cam);ridge(1010-cam*.45,'#2b5f86',3,330,0,20,'#cfe9f2');ridge(1100-cam*.3,'#1d4668',7,210,0,24,'#a9d3e2');wave(1130,'#2c7f96',T*1.1,12,120,26,.35);floe(900,1180,.8,4);wave(1210,'#23708b',-T*1.3,14,100,20,.4);floe(170,1260,1.1,6);
    const k=back(ss(THROW-.28,THROW+.12,T));at(500,1400,0,.88,()=>thor(T,{arms:'throw',k:cl(k,0,1.1),look:-1.2,look2:-1.1,up:.30,mouth:T<HIT?1:.4,lean:mix(-.12,.10,cl(k)),frost:0,gone:1,toe:T<THROW}));
    wave(1340,'#1c5c78',T*1.8,20,95,30,.75);wave(1480,'#164a66',-T*1.6+2,24,120,30,.55);wave(1650,'#103a54',T*1.4,26,150,34,.4);
    if(T>THROW&&T<HIT){const q=ss(-.15,1,(T-THROW)/(HIT-THROW)),pos=q=>[mix(760,SX,q)+90*S(q*3.14),mix(700,SY,Math.pow(q,.8))];const [x,y]=pos(q);
      g.save();g.globalCompositeOperation='lighter';for(let i=0;i<34;i++){const [a,b]=pos(Math.max(0,q-i*.012));fill(ell(a,b,34*(1-i/34)),`rgba(110,215,255,.16)`)}g.restore();smallToe(T,x,y,mix(.75,.35,q),T*16)}
    if(burst>0){const f=Math.exp(-burst*3.2),p=.85+.15*S(T*6);glow(SX,SY,mix(330,900,f),'rgba(170,235,255,1)',.75*p+.25*f);fill(star4(SX,SY,mix(150,520,f)*p,.07),'#f4fdff');fill(star4(SX,SY,70*p,.2,.785),'#f4fdff');
      const r=rnd(4);for(let i=0;i<40;i++){const a=r()*6.28,v=200+r()*620,q=1-Math.exp(-burst*3);fill(star4(SX+C(a)*v*q,SY+S(a)*v*q+90*burst*burst,(6+r()*14)*(1-ss(.6,1.6,burst)),.2),'#dff7ff')}}
    g.restore();if(T>HIT)fill(rr(0,0,W,H,0),`rgba(235,252,255,${.75*Math.exp(-(T-HIT)*9)})`);snow(T,50,-90,9,1);
    if(T>Z){const a=ss(Z+.45,Z+.9,T),y=SY+cam;g.globalAlpha=a;line(poly([[SX-30,y+70],[SX-150,y+150]]),'rgba(255,246,220,.9)',3);txt("Aurvandil's Toe",SX-190,y+196,66,'#fff3d2',600);g.globalAlpha=1}}
}
function txt(s,x,y,z,c,wt=800,al='center'){g.font=`${wt} ${z}px Cz`;g.textAlign=al;g.textBaseline='middle';g.lineJoin='round';g.strokeStyle='rgba(4,8,22,.92)';g.lineWidth=z*.2;g.save();g.shadowColor='rgba(2,4,14,.9)';g.shadowBlur=22;g.strokeText(s,x,y);g.restore();g.fillStyle=c;g.fillText(s,x,y)}
function captions(T){for(const c of TM.caps){if(T<c.a||T>=c.b)continue;const z=c.big?98:82,k=back((T-c.a)/.16);g.save();const Y=c.big?1330:c.a>Z-.1?860:1400;g.translate(W/2,Y);const s=c.a<.2?1:mix(.86,1,k);g.scale(s,s);
    c.rows.forEach((row,r)=>{g.font=`800 ${z}px Cz`;const sp=z*.28,ws=row.map(q=>g.measureText(q[0]).width);let x=-(ws.reduce((a,b)=>a+b,0)+sp*(row.length-1))/2;row.forEach((q,i)=>{txt(q[0],x,r*z*1.12,z,T>=q[1]&&T<q[2]?'#ffc65a':'#fffaf0',800,'left');x+=ws[i]+sp})});g.restore()}}
function frame(T){g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.clearRect(0,0,W,H);shot(T);const e=DUR-T;if(e<.22){const c=new OffscreenCanvas(W,H);c.getContext('2d').drawImage(cv,0,0);g.save();shot(0);g.restore();g.setTransform(1,0,0,1,0,0);g.globalAlpha=e/.22;g.drawImage(c,0,0);g.globalAlpha=1}finish();captions(T)}
