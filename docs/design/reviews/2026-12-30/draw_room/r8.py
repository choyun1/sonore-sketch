import numpy as np, sonore as so, sys
sys.path.insert(0, "/home/user/sonore-sketch/tools")
from sonore_sketch import draw_room
from measure_draw_room import drawn_ir, GRID, CURVES
st = {"draw_room":1,"duration":30.0,"fs":16000,"source":"clap","rt60":[10.0]*64,"drr_db":0.0,"seed":1}
s = draw_room.synthesize(st); print("longest possible result, s:", s.duration)
rt = CURVES["bright (0.4 s low, 2 s high)"]
for seed in (1,2,3):
    f, m = so.measure_rt60(drawn_ir(GRID, rt, 16000, rng=seed), f_hi=7000.0)
    w = np.exp(np.interp(np.log(f), np.log(GRID), np.log(rt)))
    k = np.argmin(np.abs(f-195)); e = m/w-1
    print(seed, f"band {f[k]:.0f} Hz err {e[k]:+.0%}; worst {f[np.nanargmax(np.abs(e))]:.0f} Hz {e[np.nanargmax(np.abs(e))]:+.0%}")
