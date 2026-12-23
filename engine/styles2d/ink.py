"""Black, white and red engraving.  python3 ink.py <folder>/A out.png
The figures come from CC BY models: credit both, see scene3d/assets/CREDITS.md."""
import sys,time; from com import *
t0=time.time(); b=buf(sys.argv[1]); out=sys.argv[2]; rng=np.random.default_rng(2); H,W=b.h,b.w; ss=2
RED=(38,30,196); BONE=(214,228,236); INK=(16,13,14)      # BGR
S=np.zeros((H*ss,W*ss,3),np.uint8); S[:]=INK
up=lambda m:cv2.resize(m.astype(np.uint8)*255,(W*ss,H*ss),interpolation=cv2.INTER_LINEAR)>127
def put(m,c): S[m]=c
big=lambda f:cv2.resize(f.astype(np.float32),(W*ss,H*ss),interpolation=cv2.INTER_CUBIC)
Y2,X2=np.mgrid[0:H*ss,0:W*ss].astype(np.float32)/ss
def hatch(mask,f,lo,hi,ax,ay,fr,c): put(up(mask)&(big(cv2.GaussianBlur(np.where(mask,f,0).astype(np.float32),(0,0),.8))>lo+hi*(np.sin((X2*ax+Y2*ay)*fr)*.5+.5)),c)
# sky: red sun, engraved lines that open around it
hz=int(H*.775); sx,sy,sr=int(W*.55),int(H*.30),int(W*.375)
nz=noise(H//4,W//4,60,5)
x=np.arange(0,W+2,2.)
for i,y in enumerate(np.arange(8,hz,8.5)):
    wob=np.array([nz[min(int(y)//4,H//4-1),min(int(v)//4,W//4-1)] for v in x])*2.2; r=np.hypot(x-sx,y-sy); k=np.clip((r-sr-14)/(W*.75),0,1); wd=np.where(r<sr+2,0,6.0*np.clip(1-k*1.25,0,1)**1.3)*(.75+.25*np.sin(x*.05+i*2.1)); p=np.stack([x,y+wob],-1)
    q=np.concatenate([p+np.stack([0*x,wd/2],-1),(p-np.stack([0*x,wd/2],-1))[::-1]])
    # split where the width is zero
    on=wd>.45; e=np.flatnonzero(np.diff(np.concatenate([[0],on,[0]])))
    for a,c in zip(e[::2],e[1::2]):
        if c-a<3: continue
        q=np.concatenate([p[a:c]+np.stack([0*x[a:c],wd[a:c]/2],-1),(p[a:c]-np.stack([0*x[a:c],wd[a:c]/2],-1))[::-1]]); cv2.fillPoly(S,[(q*ss*16).astype(np.int32)],BONE,cv2.LINE_AA,4)
cv2.circle(S,(sx*ss,sy*ss),(sr+15)*ss,INK,-1,cv2.LINE_AA); cv2.circle(S,(sx*ss,sy*ss),sr*ss,RED,-1,cv2.LINE_AA)
# mountains
for base,amp,sd,step in((hz-40,120,3,9),(hz-8,70,8,7)):
    r=np.random.default_rng(sd); xs=np.linspace(0,W,12); m=np.interp(np.arange(W),xs,r.uniform(.2,1,12))*amp+noise(1,W,30,sd,3)[0]*5; top=base-m
    cv2.fillPoly(S,[(np.concatenate([np.stack([np.arange(W),top],-1),[[W,hz+20],[0,hz+20]]])*ss).astype(np.int32)],INK)
    sl=np.gradient(cv2.GaussianBlur(top.astype(np.float32)[None],(0,0),4)[0])
    for x0 in np.arange(0,W,step*.8):
        i=int(x0); l=(hz-top[i])*r.uniform(.3,.8)*(1 if sl[i]>0 else .22); cv2.line(S,(int(i*ss),int(top[i]*ss)),(int((i+l*.45)*ss),int((top[i]+l)*ss)),BONE,3 if sl[i]>0 else 2,cv2.LINE_AA)
# snow
S[hz*ss:]=BONE
for i in range(520):
    v=rng.random()**1.5; y=hz+4+v*(H-hz); l=rng.uniform(20,150)*(.4+v); x0=rng.uniform(-50,W); s=np.stack([x0+np.linspace(0,l,8),y+3*np.sin(np.linspace(0,3,8)+i)],-1)[None]; taper(S,s,np.array([1.0+2.4*v]),[INK],ss)
# cast shadow on the snow, hatched
feet=cv2.GaussianBlur((b.on).astype(np.float32),(0,0),3); sh=np.zeros((H,W),np.float32)
ys,xs=np.nonzero(b.on&(np.arange(H)[:,None]>H*.80)); 
M=np.float32([[1,-.9,.9*H*.865],[0,-.22,H*.865*1.22]]); sh=cv2.warpAffine(b.on.astype(np.uint8)*255,M,(W,H)); sh=cv2.GaussianBlur(sh,(0,0),4)>110
for y in np.arange(hz,H,6.5):
    row=sh[int(y)]; e=np.flatnonzero(np.diff(np.concatenate([[0],row,[0]])))
    for a,c in zip(e[::2],e[1::2]):
        if c-a>8: xs_=np.linspace(a,c,10); taper(S,np.stack([xs_,y+1.5*np.sin(xs_*.03)],-1)[None],np.array([4.6]),[INK],ss)
# figures: black ground with a black halo
halo=cv2.dilate(b.on.astype(np.uint8),cv2.getStructuringElement(2,(11,11)))>0; put(up(halo)&(np.arange(H*ss)[:,None]<hz*ss*1.0),INK); put(up(b.on),INK)
key=light(b,(.75,-.62,.55)); rim=light(b,(.25,.9,.75)); ao=ssao(b); fres=1-np.clip((b.N*b.V).sum(-1),0,1)
curv=lambda s:0
tone=np.clip(key**1.5*1.0*ao+.9*rim*fres**1.2,0,1)
det=b.N[...,2]-cv2.GaussianBlur(b.N[...,2].astype(np.float32),(0,0),14); tone=np.clip(tone+det*.9*b.wolf,0,1)
b.tone=tone
# fur
z=b.P[...,2]; px=b.f/b.Z                                            # px per metre
ey,ex=np.nonzero(b.eye); ec=np.array([np.median(ex),np.median(ey)]) if len(ey) else np.array([0,0])
yy,xx=np.mgrid[0:H,0:W]
dn=b.P[b.teeth].mean(0); hd=np.linalg.norm(b.P-dn,axis=-1)                # distance to the mouth
L=.05+.20*np.clip((hd-.35)/1.2,0,1); L=np.where(z<1.35,np.minimum(L,.10),L)
L=np.where(b.fl[...,1]<-60000,L,L); up_=b.wolf&(b.fl[...,1]<-.75*np.linalg.norm(b.fl,axis=-1))&(z>2.6); up_=cv2.GaussianBlur(up_.astype(np.float32),(0,0),8); L=L*(1-.55*up_); wet=cv2.GaussianBlur(b.wet,(0,0),1); tone=tone*(1-np.clip(wet*2,0,1)); n=int(b.wolf.sum()/ (13 if sys.argv[1]!="head" else 22)); ys,xs=samples(b,b.wolf,n,rng); T=tone[ys,xs]; k=(rng.random(n)<np.clip(T*1.35-.03,0.0,1))&(wet[ys,xs]<.3); ys,xs,T=ys[k],xs[k],T[k]
ln=L[ys,xs]*rng.uniform(.6,1.25,len(ys)); P=strokes(b,ys,xs,ln,rng); wd=np.clip(1.1+3.0*T,1,4.2)*np.clip(px[ys,xs]*L[ys,xs]/40,.55,1.25)*rng.uniform(.7,1.2,len(ys))
o=np.argsort(-b.Z[ys,xs]); 
black=rng.random(len(ys))<.33
col=np.where(black[:,None],np.array(INK),np.array(BONE)); wd=np.where(black,wd*1.25,wd); taper(S,P,wd,col,ss,o)
# fur over the outline
e=edges(b,.12)&b.wolf; ys,xs=samples(b,e,9000,rng); ln=L[ys,xs]*rng.uniform(.4,.9,len(ys)); P=strokes(b,ys,xs,ln,rng,jit=.25); lit=(rim*1.2+key*.6)[ys,xs]>rng.random(len(ys)); taper(S,P,np.full(len(ys),2.4),np.where(lit[:,None],np.array(BONE),np.array(INK)),ss)
# parts that are not fur: crisp shapes
hard=b.on&~b.wolf; put(up(hard),INK)
put(up(b.teeth),BONE); put(up(b.claw&(key>.45)),BONE); put(up(b.mouth&(light(b,(.6,-.8,.5),.3)>.45)),RED)
ws=big(wet)>.5; put(ws&up(b.wolf),INK); sp=light(b,(.55,-.55,.75))**14*(b.wet>.5)*(hd<1.1); put(big(cv2.GaussianBlur(sp.astype(np.float32),(0,0),1.2))>.42,BONE)
put(up(b.rib),BONE)
# Tyr: hatching across the form; cloak red with black folds
kt=np.clip(light(b,(.65,-.5,.6),.1)*ao*1.1+.7*rim*fres,0,1); w1=np.sin((xx*.55+yy*.85)*.95)*.5+.5; w2=np.sin((xx*-.8+yy*.6)*1.0)*.5+.5
hatch(b.tyr,kt+(b.N[...,2]-cv2.GaussianBlur(b.N[...,2].astype(np.float32),(0,0),6))*.5-.26*np.clip((b.P[...,2]-1.62)/.05,0,1)*(b.N@unit(b.C-b.P[b.tyr].mean(0))<2),.26,.42,.55,.85,1.25,BONE)
put(up(b.cloak),RED); kc=light(b,(.8,-.45,.35),.05); w3=np.sin((yy+xx*.35)*.9)*.5+.5; kc=np.where(b.cloak,kc,1); hatch(b.cloak,1-kc,.50,.45,.35,1,.95,INK)
hatch(b.stone,key*ao,.15,.6,.55,.85,.8,BONE)
ed=cv2.dilate((edges(b,.03)&~b.wolf).astype(np.uint8),np.ones((2,2)))>0; put(up(ed),INK)
# eye
put(up(b.eye),(60,60,250))
S=cv2.resize(S,(W,H),interpolation=cv2.INTER_AREA)
g=cv2.GaussianBlur(np.where(b.eye[...,None],np.uint8([40,40,255]),0).astype(np.uint8),(0,0),16); S=cv2.add(S,cv2.convertScaleAbs(g,alpha=1.6))
for ey_ in(1,): 
    if len(ey): 
        n_,lab,st,ce=cv2.connectedComponentsWithStats(b.eye.astype(np.uint8)); 
        for j in range(1,n_):
            if st[j,4]>40: r=math.sqrt(st[j,4]/3.14); cv2.ellipse(S,(int(ce[j,0]),int(ce[j,1])),(max(2,int(r*.30)),max(2,int(r*.62))),0,0,360,INK,-1,cv2.LINE_AA)
pap=noise(H,W,5,1,2); S=np.clip(S.astype(np.int16)+(pap*3)[...,None].astype(np.int16),0,255).astype(np.uint8)
cv2.imwrite(out,S); print("s",time.time()-t0)
