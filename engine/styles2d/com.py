"""Shared tools of the 2D styles: geometry buffers in, strokes out. pip install bpy opencv-python-headless scipy OpenEXR"""
import numpy as np, cv2, math
import OpenEXR
def load(n):
    f=OpenEXR.File(n+'.exr',separate_channels=True); c={k:v.pixels for p in f.parts for k,v in p.channels.items()}
    return c
class B: pass
def unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def buf(n):
    c=load(n); g=lambda s:np.stack([next(v for k,v in c.items() if k.endswith(s+"."+a)) for a in "XYZ"],-1)
    b=B(); b.P=g("Position"); b.N=unit(g("Normal")); I=next(v for k,v in c.items() if "Index" in k); b.I=I.round().astype(int)
    b.F=np.stack([c["ViewLayer.Combined."+a] for a in "RGB"],-1)
    z=np.load(n+"_cam.npz"); b.ids={k:int(v) for k,v in z["ids"]}; M=z["M"]; b.R=M[:3,:3]; b.C=M[:3,3]
    b.h,b.w=b.I.shape; b.f=b.h/2/math.tan(math.radians(float(z["fov"]))/2)
    b.Z=(b.C-b.P)@b.R[:,2]; b.Z[b.I==0]=1e3; b.V=unit(b.C-b.P); b.on=b.I>0
    b.N=np.where(((b.N*b.V).sum(-1)<0)[...,None],-b.N,b.N)
    b.wolf=b.I==b.ids["wolfskin"]; b.tyr=b.I==b.ids["tyrbody"]; b.cloak=b.I==b.ids["cloak"]; b.rib=b.I==b.ids["ribbon"]; b.stone=b.I==b.ids["gjoll"]
    b.eye=(b.I==b.ids["eye1"])|(b.I==b.ids["eye-1"]); b.teeth=b.I==b.ids["teeth"]; b.claw=b.I==b.ids["claws"]; b.mouth=(b.I==b.ids["gums"])|(b.I==b.ids["tongue"])
    ln=np.linalg.norm(b.F,axis=-1); b.wet=np.where(b.wolf,np.clip(1/np.maximum(ln,.3)-1,0,1),0).astype(np.float32); d=b.F/(ln+1e-9)[...,None]; x,y=proj(b,b.P+d*.02); yy,xx=np.mgrid[0:b.h,0:b.w]; v=np.stack([x-xx-.5,y-yy-.5],-1); b.fl=np.where(b.wolf[...,None],v/.02,0)   # px per metre of hair
    return b
def proj(b,P): q=(P-b.C)@b.R; return b.w/2+b.f*q[...,0]/-q[...,2], b.h/2-b.f*q[...,1]/-q[...,2]
def light(b,d,wrap=0): return np.clip(((b.N*unit(np.array(d,float))).sum(-1)+wrap)/(1+wrap),0,1)
def ssao(b,r=60):
    """soft dark where something nearer hangs over"""
    z=np.where(b.on,b.Z,b.Z[b.on].max()+1).astype(np.float32); o=0
    for s in(r//4,r,): o=o+np.clip((z-cv2.GaussianBlur(z,(0,0),s))/(.004*s),0,1)
    return np.clip(1-o*.5,0,1)
def edges(b,k=.05):
    z=b.Z.astype(np.float32); d=cv2.dilate(z,np.ones((3,3)))-z; return ((d>k*1.0)&b.on)
def noise(h,w,s,seed=0,oct=4):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1
    for i in range(oct):
        n=max(2,int(h/s*2**i)),max(2,int(w/s*2**i)); o+=a*cv2.resize(r.standard_normal(n).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); a*=.5
    return o
def samples(b,mask,n,rng):
    ys,xs=np.nonzero(mask); i=rng.choice(len(ys),n); return ys[i],xs[i]
def strokes(b,ys,xs,L,rng,steps=7,jit=.12,drop=.15):
    """polylines that follow the coat from each root; L in metres"""
    p=np.stack([xs+rng.random(len(xs)),ys+rng.random(len(ys))],-1); out=[p]; v0=b.fl[ys,xs]; a=rng.normal(0,jit,len(xs)); c,s=np.cos(a),np.sin(a); rot=lambda v:np.stack([v[:,0]*c-v[:,1]*s,v[:,0]*s+v[:,1]*c],-1); v=v0
    for k in range(steps):
        yi=np.clip(p[:,1].astype(int),0,b.h-1); xi=np.clip(p[:,0].astype(int),0,b.w-1); nv=b.fl[yi,xi]; ok=b.wolf[yi,xi]&((nv*v).sum(1)>0); v=np.where(ok[:,None],.6*v+.4*nv,v); st=rot(v)*(L/steps)[:,None]; st[:,1]+=drop*np.linalg.norm(st,axis=1)*k/steps; p=p+st; out.append(p)
    return np.stack(out,1)
def taper(img,S,wd,col,ss,order=None):
    """draws tapered strokes, thick at the root"""
    n=S.shape[1]; t=np.linspace(0,1,n); prof=np.sin(np.pi*np.clip(t*.85+.15,0,1))**.7; d=np.gradient(S,axis=1); nn=np.stack([-d[...,1],d[...,0]],-1); nn/=np.linalg.norm(nn,axis=-1,keepdims=True)+1e-6
    o=nn*(wd[:,None]*prof)[...,None]*.5; q=(np.concatenate([S+o,(S-o)[:,::-1]],1)*ss*16).round().astype(np.int32)
    for i in (range(len(q)) if order is None else order): cv2.fillPoly(img,[q[i]],tuple(int(v) for v in np.atleast_1d(col[i])),cv2.LINE_AA,4)
