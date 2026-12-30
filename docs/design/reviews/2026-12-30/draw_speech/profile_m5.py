import time, statistics, numpy as np, sonore as so
from sonore.sources.klatt import _rgp
FS=16000
def drawn(d):
    t=d*np.array([0,.2,.5,.8,1.])
    return {"F0":(t,[110,125,115,100,90]),"AV":(t,[0,60,60,60,0]),"F1":(t,[300,450,650,500,350]),"F2":(t,[800,1200,1700,1500,1100]),"F3":(t,[2300,2400,2600,2500,2400])}
def tm(f,n=4):
    f(); return statistics.median([(lambda s:(f(),time.perf_counter()-s)[1])(time.perf_counter()) for _ in range(n)])
for d in (1.0,3.0):
    tr=drawn(d)
    full=tm(lambda: so.klatt_synthesize(d,FS,tr))
    const=tm(lambda: so.klatt_synthesize(d,FS,{"F0":110.,"AV":60.,"F1":500.,"F2":1500.,"F3":2500.}))
    src=tm(lambda: so.harmonic_complex(d,FS,tr["F0"],amplitudes=lambda _,f:_rgp(f,FS)))
    srcc=tm(lambda: so.harmonic_complex(d,FS,([0.],[110.]),amplitudes=lambda _,f:_rgp(f,FS)))
    print(f"{d}s drawn {full:.3f} const {const:.3f} | source alone drawn F0 {src:.3f} const F0 {srcc:.3f}")
