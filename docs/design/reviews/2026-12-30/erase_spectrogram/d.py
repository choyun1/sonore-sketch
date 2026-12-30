import numpy as np
from sonore_sketch import sources
FS=16000
def f0(x,t0,t1):
    d=x.data[int(t0*FS):int(t1*FS),0]; d=d-d.mean()
    ac=np.correlate(d,d,'full')[d.size-1:]; lo,hi=int(FS/200),int(FS/70)
    return FS/(lo+np.argmax(ac[lo:hi]))
for dur in (1.0,2.0,4.0):
    s=sources.syllables(dur,FS)
    print(dur,"s train: F0 near 0.5-0.6 s =",round(f0(s,0.5,0.6),1),"Hz; 10th harmonic",round(10*f0(s,0.5,0.6)),"Hz")
