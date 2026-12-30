import sys; sys.path.insert(0,'src')
import numpy as np, sonore as so
from sonore_sketch.sources import syllables
fs=16000
s=syllables(3.0, fs); x=s.data[:,0].astype('<f4').astype(float)
def f(y, d): return np.asarray(so.f0_track(so.Sound(y,fs), delay=d).f0).reshape(-1)
base=f(x,0.05)
def cmp(name, o):
    n=min(base.size,o.size); a,b=base[:n],o[:n]
    print(f"{name}: voicing differs {100*np.mean((a>0)!=(b>0)):.2f}% ({np.sum((a>0)!=(b>0))} of {n})")
cmp("delay None, same samples", f(x,None))
k=0.97/np.abs(x).max(); print("peak", np.abs(x).max(), "scale", k)
cmp("scaled only", f(x*k,0.05))
cmp("pcm16 at own scale", f(np.round(x*32767)/32767,0.05))
pcm=np.round(x*k*32767)/32767
cmp("scaled + pcm16", f(pcm,0.05))
# where differ
o=f(pcm,0.05); idx=np.nonzero((base>0)!=(o>0))[0]; print("differing times s:", (idx*0.005)[:20], "rms there", [float(np.sqrt(np.mean(x[int(i*80):int(i*80)+400]**2))) for i in idx[:5]])
