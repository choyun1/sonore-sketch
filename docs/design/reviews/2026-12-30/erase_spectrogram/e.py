import numpy as np, math
from sonore_sketch import erase_spectrogram as es
R=C=256
def bw(d,s):
    if d>=1: return 0
    inner=1-min(1,max(0,s))
    if d<=inner: return 1
    return 0.5*(1+math.cos(math.pi*(d-inner)/(1-inner)))
def stroke(cut, pts, rr, cr, soft, target):
    w=np.zeros((R,C))
    for (a,b),(c,d) in zip(pts[:-1],pts[1:]):
        dist=math.hypot((c-a)/rr,(d-b)/cr); n=max(1,math.ceil(dist/0.25))
        for k in range(n+1):
            r0=a+k/n*(c-a); c0=b+k/n*(d-b)
            for r in range(max(0,math.floor(r0-rr)),min(R-1,math.ceil(r0+rr))+1):
                for col in range(max(0,math.floor(c0-cr)),min(C-1,math.ceil(c0+cr))+1):
                    w[r,col]=max(w[r,col],bw(math.hypot((r+.5-r0)/rr,(col+.5-c0)/cr),soft))
    return np.round(cut+w*(target-cut))
# default brush 18 px on an assumed 400 x 700 px plot
rr=9/400*256; cr=9/700*256
rng=np.random.default_rng(0)
cut=np.zeros((R,C)); print("blank",len(es.encode(cut)))
for n in range(1,21):
    pts=[(rng.uniform(0,255),rng.uniform(0,255))]
    for _ in range(6): pts.append((np.clip(pts[-1][0]+rng.normal(0,20),0,255),np.clip(pts[-1][1]+rng.normal(0,30),0,255)))
    depth=60 if n%2 else rng.integers(10,50)
    cut=stroke(cut,pts,rr,cr,0.4,depth)
    if n in (1,3,5,10,20): print(n,"soft strokes:",len(es.encode(cut)),"chars")
