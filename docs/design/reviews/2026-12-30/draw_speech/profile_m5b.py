import time, statistics, numpy as np, sonore as so
from sonore.sources.klatt import _rgp
FS=16000
def tm(f,n=7):
    f(); r=[]
    for _ in range(n):
        s=time.perf_counter(); f(); r.append(time.perf_counter()-s)
    return statistics.median(r)
for d in (1.0,3.0):
    t=d*np.array([0,.2,.5,.8,1.])
    F0=(t,[110,125,115,100,90]); AV=(t,[0,60,60,60,0])
    fm={"F1":(t,[300,450,650,500,350]),"F2":(t,[800,1200,1700,1500,1100]),"F3":(t,[2300,2400,2600,2500,2400])}
    fc={"F1":500.,"F2":1500.,"F3":2500.}
    cases={"all drawn":{"F0":F0,"AV":AV,**fm},"F0,AV drawn, formants const":{"F0":F0,"AV":AV,**fc},
           "F0,AV const, formants drawn":{"F0":110.,"AV":60.,**fm},"all const":{"F0":110.,"AV":60.,**fc}}
    for k,p in cases.items(): print(d,k,round(tm(lambda: so.klatt_synthesize(d,FS,p)),3))
    print(d,"source only, drawn F0",round(tm(lambda: so.harmonic_complex(d,FS,F0,amplitudes=lambda _,f:_rgp(f,FS))),3))
