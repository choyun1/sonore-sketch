# M5/M6 time F0 tracks from 90 to 125 Hz. The page lets F0 go down to 20 Hz (model.js, F0 floor),
# and harmonic_complex makes as many harmonics as fit below f_max at the LOWEST voiced F0.
import time, statistics, numpy as np, sonore as so
FS=16000
def tm(f,n=9):
    f(); r=[]
    for _ in range(n):
        s=time.perf_counter(); f(); r.append(time.perf_counter()-s)
    return statistics.median(r)
for low in (90, 50, 20):
    for d in (1.0, 3.0):
        t=d*np.array([0,.2,.5,.8,1.])
        p={"F0":(t,[110,125,115,100,low]),"AV":(t,[0,60,60,60,0]),"F1":(t,[300,450,650,500,350]),"F2":(t,[800,1200,1700,1500,1100]),"F3":(t,[2300,2400,2600,2500,2400])}
        print(f"lowest F0 {low:3d} Hz, {d:g} s: warm {tm(lambda: so.klatt_synthesize(d,FS,p)):.3f} s")
