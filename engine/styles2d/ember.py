"""Wolf of embers.  python3 ember.py <folder>/A out.png
The figures come from CC BY models: credit both, see scene3d/assets/CREDITS.md."""
import sys,time; from com import *
t0=time.time(); b=buf(sys.argv[1]); out=sys.argv[2]; rng=np.random.default_rng(5); H,W=b.h,b.w
key=light(b,(.75,-.62,.55)); rim=light(b,(-.35,.8,.7)); ao=ssao(b); fres=1-np.clip((b.N*b.V).sum(-1),0,1); wet=cv2.GaussianBlur(b.wet,(0,0),1)
sm=lambda f,s:cv2.GaussianBlur(f.astype(np.float32),(0,0),s); hd=np.linalg.norm(b.P-b.P[b.teeth].mean(0),axis=-1); z=b.P[...,2]
nz=noise(H,W,260,3,4); nz=(nz-nz.mean())/nz.std()
A_=np.zeros((H,W),np.float32)                                    # heat, drawn additively in layers
det=b.N[...,2]-sm(b.N[...,2],16); heat=np.clip(.62*key**2.6*ao**1.5+.75*fres**2.6+.16*np.clip(nz,0,2)*ao+.9*np.clip(det,0,1)+.035,0,1.2)*(1-np.clip(wet*2,0,1)); heat*=np.clip(.55+.75*np.exp(-hd/2.2),0,1.2)
L=np.where(z<1.35,.14,.07+.30*np.clip((hd-.35)/1.2,0,1)); ears=sm(b.wolf&(b.fl[...,1]<-.75*np.linalg.norm(b.fl,axis=-1))&(z>2.6),8); L=L*(1-.80*ears); heat*=1-.35*ears
def layer(mask,n,wd,jit,gain,lift=0):
    ys,xs=samples(b,mask,n,rng); T=heat[ys,xs]; k=rng.random(n)<T*1.2; ys,xs,T=ys[k],xs[k],T[k]; P=strokes(b,ys,xs,L[ys,xs]*rng.uniform(.5,1.4,len(ys)),rng,jit=jit,drop=-.1-lift); I=np.zeros((H,W),np.uint8)
    o=np.argsort(T); taper(I,P,wd*rng.uniform(.7,1.3,len(ys)),(np.clip(T*rng.uniform(.5,1.35,len(ys)),0,1)*255)[:,None],1,o); return I.astype(np.float32)/255*gain
F=np.zeros((H,W),np.float32)
for i in range(5): F+=layer(b.wolf,17000,1.25,.07+.04*i,.21)
F+=layer(edges(b,.12)&b.wolf,4200,1.3,.28,.55,.25)
F[wet>.45]*=.15
hard=b.tyr|b.cloak; F[hard]=0
ty=np.clip(light(b,(-.80,-.25,.45))**1.5*.9*ao+fres**3*.6,0,1); fold=b.N[...,2]-sm(b.N[...,2],7); F+=np.where(b.tyr,np.clip(ty*.55+fold*.35,0,1)*.62,0)+np.where(b.cloak,np.clip(ty*.42+fres**3*.4,0,1)*.5,0)
F+=b.teeth*(.35+.5*key)+b.mouth*.28+b.claw*.5*key
spec=light(b,(.55,-.55,.75))**14*(b.wet>.5); F+=sm(spec,1)*.7
F+=sm(b.rib,.6)*1.1
# sparks torn from the back
n=2600; ys,xs=samples(b,(edges(b,.12)|(rng.random((H,W))<.02))&b.wolf,n,rng); age=rng.random(n)**1.7; X=xs+np.cumsum(np.zeros(n))*0-(age*330)*(0.55+.45*rng.random(n))+60*np.sin(age*7+ys*.01)*age; Y=ys-age*760*(.4+.6*rng.random(n)); r=np.clip(2.6*(1-age)*rng.random(n)**.8+.5,.5,3)
sp=np.zeros((H,W),np.uint8)
for x,y,q,a in zip(X,Y,r,age):
    if y<H*.80: dx=-3*q; cv2.line(sp,(int(x*16),int(y*16)),(int((x+dx)*16),int((y-4.5*q)*16)),int(255*(1-a)**.6),max(1,int(q)),cv2.LINE_AA,4)
hid=(b.on)&~edges(b,.12); F+=sp/255.*np.where(hard,0,np.where(b.wolf,.35,1))
# floor: black ice that mirrors the fire
hz=int(H*.865); g=np.zeros((H,W),np.float32); src=F[:hz][::-1]; hh=min(H-hz,hz); g[hz:hz+hh]=src[:hh]; g=cv2.GaussianBlur(g,(0,0),sigmaX=7,sigmaY=16); rip=np.sin(np.arange(H)[:,None]*.8+noise(H,W,90,7,3)*3); g*=.55*(1+.4*rip)*np.clip(1-(np.arange(H)[:,None]-hz)/(H-hz)*.8,0,1); F=np.where(b.on,F,np.maximum(F,0)+g)
glow=lambda s:cv2.resize(cv2.GaussianBlur(cv2.resize(F,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),s/4),(W,H))
occ=np.where(hard,.25,1)
T=F*1.15+occ*(.22*glow(8)+.26*glow(40)+.42*glow(150))
T=T*(1+.0*nz)
e=b.eye; eg=sm(e,16)*3.2+sm(e,5)*1.0; T=T+eg*.9
T=T*(1-.45*np.clip(sm(np.where(b.wolf,(1-key*ao),0),6),0,1)); R=1-np.exp(-T*2.35); G=1-np.exp(-np.maximum(T-.12,0)**1.6*.95); B_=1-np.exp(-np.maximum(T-.55,0)**2*.55)
img=np.stack([B_*.85+.012,G*.86+.008,R+.012],-1)
ce=cv2.connectedComponentsWithStats(e.astype(np.uint8)); img[e]=(.45,.86,1.0)
img=(np.clip(img,0,1)**.92*255).astype(np.uint8)
for j in range(1,ce[0]):
    if ce[2][j,4]>40: rr=math.sqrt(ce[2][j,4]/3.14); cv2.ellipse(img,tuple(int(v) for v in ce[3][j]),(max(2,int(rr*.28)),max(2,int(rr*.7))),0,0,360,(5,8,25),-1,cv2.LINE_AA)
cv2.imwrite(out,img); print("s",time.time()-t0)
