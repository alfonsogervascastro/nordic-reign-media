import cv2,numpy as np,sys
def grade(a,seed=1):
    """Photographic finish: soft lens, gentle curve, cold shadows, grain that is stronger in the mid tones."""
    a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255; a=np.clip(a,0,1)
    a=a*.8+cv2.GaussianBlur(a,(0,0),1.6)*.2; g=cv2.GaussianBlur(a,(0,0),28); a=a+.10*np.clip(g-.45,0,1)
    a=np.clip((a-.085)/.78,0,1)**1.12; a=a*.72+.28*(a*a*(3-2*a)); y=a.mean(2,keepdims=True); a=y+(a-y)*1.12; t=np.array([.030,.014,-.004],np.float32); a=a+t*(1-y)*np.minimum(1,y*4)
    h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; v=1-.30*np.clip((np.hypot((xx/w-.5)*1.2,(yy/h-.48)*1.5)-.35)/.75,0,1)**1.5; a=a*v[...,None]
    n=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(h,w)).astype(np.float32),(0,0),.9)*.030; return (np.clip(a+n[...,None]*(1-abs(2*y-1)*.6),0,1)*255+.5).astype(np.uint8)
if __name__=='__main__': cv2.imwrite(sys.argv[2],grade(cv2.imread(sys.argv[1])),[1,94])
