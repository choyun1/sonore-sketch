import time, statistics, numpy as np, sonore as so
from sonore_sketch import draw_path as dp
start = [[round(2*f,3), round(-3+6*f,2), round(1.2+0.6*(2*f-1)**2,2)] for f in np.linspace(0,1,61)]
s = {"draw_path":1,"sonore":"0.11.0","duration":3.0,"fs":16000,"source":"noise","room":"dry","stroke":start,"elevation":0}
dp.synthesize(s)
for room in ["dry","room"]:
    for d in [3.0, 30.0]:
        runs=[]
        for _ in range(3):
            t0=time.perf_counter(); dp.synthesize({**s,"duration":d,"room":room}); runs.append(time.perf_counter()-t0)
        print(f"synthesize, {room}, {d:.0f} s at 32 kHz: median {statistics.median(runs):.2f} s")
tone = so.pure_tone(3.0, 32000, 1000.0)
path = (np.array([0.0, 3.0]), np.array([[-3.0,1.0,0],[3.0,1.0,0]]))
runs=[]
for _ in range(3):
    t0=time.perf_counter(); so.move_sound(tone, path, dp.hrirs()); runs.append(time.perf_counter()-t0)
print(f"the doc's W-M5 case (straight pass, tone, padded set) 3 s at 32 kHz: median {statistics.median(runs):.2f} s")
