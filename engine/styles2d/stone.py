"""Carved and painted picture stone.  python3 stone.py <folder>/P out.png 380 1010 85   (centre and radius of the shoulder spiral)
The figures come from CC BY models: credit both, see scene3d/assets/CREDITS.md."""
import sys,time; from com import *
t0=time.time(); b=buf(sys.argv[1]); out=sys.argv[2]; rng=np.random.default_rng(9); H,W=b.h,b.w; ss=2
up=lambda m:cv2.resize(m.astype(np.float32),(W*ss,H*ss),interpolation=cv2.INTER_CUBIC); G=lambda f,s:cv2.GaussianBlur(f.astype(np.float32),(0,0),s)
Q=lambda p:(np.asarray(p,float)*ss*16).round().astype(np.int32)
blank=lambda:np.zeros((H*ss,W*ss),np.uint8)
raised=blank(); groove=blank(); red=blank()                       # relief, cut lines, paint
def line(I,p,w,c=255): cv2.polylines(I,[Q(p)],False,c,max(1,int(round(w*ss))),cv2.LINE_AA,4)
# frame: picture-stone outline with a band of runes
def outline(o):
    t=np.linspace(0,1,200); xl=22+o; xr=W-22-o; y0=H-30-o; yn=520; top=34+o
    left=np.stack([np.full(80,xl)+0*np.linspace(0,np.pi,80),np.linspace(y0,yn,80)],-1); a=np.linspace(np.pi,2*np.pi,200); cx=(xl+xr)/2; arch=np.stack([cx+(xr-xl)/2*np.cos(a),yn+(yn-top)*np.sin(a)],-1); right=left[::-1]*[-1,1]+[xl+xr,0]; bot=np.stack([np.linspace(xr,xl,120),np.full(120,y0)],-1); return np.concatenate([left,arch,right,bot[1:]])
o0,o1=outline(0),outline(84)
band=blank(); cv2.fillPoly(band,[Q(np.concatenate([o0,o1[::-1]]))],255,cv2.LINE_AA,4); raised|=band
for o in(o0,o1): line(groove,o,7)
RUN={"t":[[(.5,0),(.5,1)],[(.5,0),(.12,.3)],[(.5,0),(.88,.3)]],"u":[[(.2,1),(.2,0)],[(.2,0),(.8,.35),(.8,1)]],"R":[[(.5,0),(.5,1)],[(.5,.65),(.1,1)],[(.5,.65),(.9,1)]],"a":[[(.5,0),(.5,1)],[(.18,.6),(.82,.36)]],"k":[[(.3,0),(.3,1)],[(.3,.55),(.85,.1)]],"f":[[(.25,0),(.25,1)],[(.25,.6),(.9,.25)],[(.25,.35),(.75,0)]],"i":[[(.5,0),(.5,1)]],"n":[[(.5,0),(.5,1)],[(.18,.36),(.82,.6)]],"r":[[(.2,1),(.2,0)],[(.2,0),(.8,.22),(.25,.5),(.85,1)]],"l":[[(.4,0),(.4,1)],[(.4,0),(.85,.32)]],"b":[[(.2,0),(.2,1)],[(.2,0),(.8,.25),(.2,.5),(.8,.75),(.2,1)]],"h":[[(.5,0),(.5,1)],[(.18,.32),(.82,.68)],[(.82,.32),(.18,.68)]],"th":[[(.25,0),(.25,1)],[(.25,.22),(.8,.5),(.25,.78)]],":":[[(.5,.28),(.5,.33)],[(.5,.67),(.5,.72)]]}
mid=(o0+o1)/2; seg=np.linalg.norm(np.diff(mid,axis=0),axis=1); cum=np.concatenate([[0],np.cumsum(seg)])
txt=(list("tuR:auk:finriR:auk:klaibniR:")*9); s=20.0; adv=dict(zip(["i",":"],[34,34])); rp=[]
while s<cum[-1]-60:
    c=txt[len(rp)]; w=adv.get(c,49); m=s+w/2; at=lambda q:np.array([np.interp(q,cum,mid[:,k]) for k in(0,1)]); d=at(m+3)-at(m-3); d/=np.linalg.norm(d); n=np.array([-d[1],d[0]])   # n points inwards: foot of the rune
    P0=at(m); rp.append(c); ww=34
    for st in RUN[c]: q=[P0+d*(x-.5)*ww+n*(y-.5)*58 for x,y in st]; line(groove,q,5.5); line(red,q,6.5)
    s+=w
# whirl disc of the old Gotland stones
cx,cy,R=W*.55,560,300
cv2.circle(raised,tuple(Q((cx,cy))),int(R*ss*16),255,-1,cv2.LINE_AA,4)
for q,wd in((R,6),(R-24,5),(34,5)): cv2.circle(groove,tuple(Q((cx,cy))),int(q*ss*16),255,int(wd*ss),cv2.LINE_AA,4)
for i in range(16):
    a0=i*2*np.pi/16; t=np.linspace(0,1,40); rr=34+(R-24-34)*t; a=a0+1.25*t**.8; p=np.stack([cx+rr*np.cos(a),cy+rr*np.sin(a)],-1); line(groove,p,7)
    line(red,p,7.5)
cv2.circle(red,tuple(Q((cx,cy))),int((R-12)*ss*16),255,int(20*ss),cv2.LINE_AA,4)
# figures
fig=up(b.on)>.5
inn=blank(); cv2.fillPoly(inn,[Q(o1)],255,cv2.LINE_AA,4); fig&=inn>0; b.on&=cv2.resize(inn,(W,H))>127; b.wolf&=b.on
for n in('tyr','cloak','rib','stone','eye','teeth','claw','mouth'): setattr(b,n,getattr(b,n)&b.on)
b.wet*=b.on
keep_=cv2.dilate(fig.astype(np.uint8),cv2.getStructuringElement(2,(25,25)))>0; keep_&=inn>0; groove[keep_]=0; red[keep_]=0; raised[keep_]=0; raised[fig]=255
line(groove,o1,7)
Lh=np.where(b.P[...,2]<1.35,.16,.30); hd=np.linalg.norm(b.P-b.P[b.teeth].mean(0),axis=-1); Lh=np.where(hd<1.0,.10,Lh)
# hair as rows of curved cuts: evenly spread roots
ys,xs=np.nonzero(b.wolf&(b.wet<.3)); pick=[]; occ=np.zeros((H,W),bool); od=rng.permutation(len(ys)); yy_=ys[od]; xx_=xs[od]
fine=hd<1.05
for y,x in zip(yy_[:60000],xx_[:60000]):
    q=7 if fine[y,x] else 13
    if not occ[max(0,y-q):y+q+1,max(0,x-q):x+q+1].any(): occ[y,x]=True; pick.append((y,x))
pk=np.array(pick); P=strokes(b,pk[:,0],pk[:,1],Lh[pk[:,0],pk[:,1]]*rng.uniform(.8,1.15,len(pk)),rng,jit=.05,drop=.15); keep=b.wolf[np.clip(P[:,-1,1].astype(int),0,H-1),np.clip(P[:,-1,0].astype(int),0,W-1)]; P=P[keep]; pk=pk[keep]
taper(groove,P,np.where(fine[pk[:,0],pk[:,1]],2.6,4.2),np.full((len(P),1),200),ss)
# spirals of the animal style at shoulder and hip
def spiral(c,r,turn,a0,sg): t=np.linspace(0,1,160); a=a0+sg*turn*2*np.pi*t; q=r*(1-t)**.85; p=np.stack([c[0]+q*np.cos(a),c[1]+q*np.sin(a)],-1); return p
wy=b.P[...,2]
def body(fx,fy):                                                # a point by fractions of the wolf's box
    yy,xx=np.nonzero(b.wolf); return np.array([xx.min()+(xx.max()-xx.min())*fx,yy.min()+(yy.max()-yy.min())*fy])
for c,r,sg in(((float(sys.argv[3]),float(sys.argv[4])),float(sys.argv[5]),1),):
    cv2.circle(groove,tuple(Q(c)),int((r+9)*ss*16),0,-1,cv2.LINE_AA,4); p=spiral(c,r,2.6,-.5 if sg>0 else 3.6,sg); line(groove,p,8); line(red,p,8)
# outlines, inner edges, folds
ed=(edges(b,.10)|edges(b,.03)&~b.wolf); E_=up(cv2.dilate(ed.astype(np.uint8),np.ones((2,2)))); groove=np.maximum(groove,(np.clip(G(E_,1.2)*1.5,0,1)*255).astype(np.uint8)); ol=cv2.morphologyEx(up(b.on).__gt__(.5).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3))); ol=cv2.dilate(ol,cv2.getStructuringElement(2,(9,9))); groove=np.maximum(groove,(G(ol*255,1)).astype(np.uint8))
wetm=up(G(b.wet,1))>.5; groove[wetm&fig]=130
red[up(b.cloak)>.5]=255; red[up(b.mouth)>.5]=255; red[cv2.dilate((up(b.rib)>.45).astype(np.uint8),np.ones((3,3)))>0]=255
det=b.N[...,2]-G(b.N[...,2],5); det=up(np.where(b.tyr|b.cloak|b.stone,det,0))
# ground line and Gleipnir as a plait under the scene
# height field
hgt=G(raised/255.,5)*13+G(raised/255.,1.6)*4-G(groove/255.,1.3)*13+det*13
form=up(np.where(b.on,G(b.N[...,0],3),0)); fz=up(np.where(b.on,G(b.N[...,2],3),0))
rough=noise(H*ss,W*ss,900,1,3)*9+noise(H*ss,W*ss,60,2,4)*1.5+rng.standard_normal((H*ss,W*ss)).astype(np.float32)*.55; pits=np.clip(noise(H*ss,W*ss,16,3,2)-2.2,0,1)*5
hh=G(hgt+rough-pits,.9); gx=cv2.Sobel(hh,cv2.CV_32F,1,0,scale=.125)*1.0; gy=cv2.Sobel(hh,cv2.CV_32F,0,1,scale=.125)
l=unit(np.array([-.62,-.55,.56])); inv=1/np.sqrt(gx*gx+gy*gy+1); lam=np.clip((-gx*l[0]-gy*l[1]+l[2])*inv,0,1.4)/l[2]
view_=b.R.T; swell=up(np.where(b.on,.30*np.clip((b.N@b.R[:,1]),-1,1)-.16*(b.N@b.R[:,0]),0)); lam=lam*(1+G(swell,2))
cav=np.clip(1-(G(hh,9)-hh)*.05,.35,1.12); shade=lam*cav
Y,X=np.mgrid[0:H*ss,0:W*ss].astype(np.float32)/ss; pool=np.exp(-(((X-W*.46)/(W*.62))**2+((Y-H*.42)/(H*.52))**2)); shade*=.34+.95*pool
base=np.array([118,122,128],np.float32)+noise(H*ss,W*ss,500,5,5)[...,None]*np.array([5,6,8])+(rng.standard_normal((H*ss,W*ss,1))*5).astype(np.float32)
lich=np.clip(noise(H*ss,W*ss,220,8,5)-1.5,0,1)[...,None]; base=base*(1-.35*lich)+np.array([88,128,132])*.35*lich; base*=np.where(raised>127,1.10,.74)[...,None].astype(np.float32)
wear=np.clip(.92-.28*np.clip(noise(H*ss,W*ss,40,11,4),0,2),.25,1); pa=(G(red/255.,.8)*wear)[...,None]; base=base*(1-pa)+np.array([24,27,140],np.float32)*pa
img=cv2.resize(np.clip(base*shade[...,None]*np.array([.90,.99,1.10],np.float32),0,255).astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
e=b.eye; img[e]=(70,120,255); gl=G(e,22)*7+G(e,6)*1.6; img+=gl[...,None]*np.array([14,45,235]); 
cv2.imwrite(out,np.clip(img,0,255).astype(np.uint8)); print("s",time.time()-t0,"runes","".join(rp))
