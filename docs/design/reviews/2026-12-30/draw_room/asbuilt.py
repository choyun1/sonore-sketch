import numpy as np, sonore as so, json, subprocess
from sonore_sketch import draw_room
F = draw_room.points()
GRID = np.array([63,125,250,500,1000,2000,4000,7000.])
curves = {
 "real 1 s": np.round(so.band_rt60s(1.0, F),3),
 "flat 1": np.full(64,1.0),
 "boomy": np.exp(np.interp(np.log(F), np.log(GRID), np.log([3.0,3.0,2.0,1.2,0.8,0.5,0.35,0.3]))),
 "bright": np.exp(np.interp(np.log(F), np.log(GRID), np.log([0.4,0.4,0.5,0.7,1.0,1.5,2.0,2.0]))),
 "notch": np.exp(np.interp(np.log(F), np.log(GRID), np.log([1,1,1,.5,.2,.5,1,1]))),
 "dead 0.15": np.full(64,0.15),
 "min 0.1": np.full(64,0.1),
 "flat 10": np.full(64,10.0),
}
for name, c in curves.items():
    c = np.round(np.clip(c,0.1,10),3)
    for drr in (0.0, 20.0, -20.0):
        nears=[]; meds=[]
        for seed in (1,2,3):
            st = {"draw_room":1,"duration":2.0,"fs":16000,"source":"clap","rt60":c.tolist(),"drr_db":drr,"seed":seed}
            m = draw_room.measured(draw_room.room(st))
            f = np.array(m["f"]); r = np.array([np.nan if v is None else v for v in m["rt60"]])
            drawn = np.exp(np.interp(np.log(f), np.log(F), np.log(c)))
            e = np.abs(r/drawn-1)
            nears.append(int(np.sum(e<=0.2))); meds.append(np.nanmedian(e))
        print(f"{name:10} drr {drr:+5.0f}: bands within 20%: {nears} of {len(f)}; median err {np.round(meds,3)}; f range {f[0]:.0f}-{f[-1]:.0f}")
