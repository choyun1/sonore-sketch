import numpy as np, sonore as so
from sonore_sketch import draw_path as dp
h = dp.hrirs()
hcc = np.array(so.rect_to_hcc(*h.positions.T)).T
print("min measured elevation (float):", repr(hcc[:,1].min()), "count at min:", np.sum(np.isclose(hcc[:,1], hcc[:,1].min())))
for el in [-40.0, -39.999, -39.99, -39.9, -39.5, -39.0]:
    bad = []
    for az in np.arange(0, 360, 1.0):
        p = np.array(so.hcc_to_rect(140.0, el, az)).reshape(1,3)
        try: h.at(p)
        except ValueError: bad.append(az)
    print(f"elevation {el}: {len(bad)} of 360 azimuths refused; first few {bad[:8]}")
# also with the as-distributed npz set (no padding) to rule out the padding
d = np.load(dp.HRIR_FILE)
raw = so.HRIRSet(d["irs"].astype(float), d["positions"].astype(float), float(d["fs"]))
bad=[az for az in range(360) if not (lambda a: (lambda: (raw.at(np.array(so.hcc_to_rect(140.0,-40.0,float(a))).reshape(1,3)), True))())() ] if False else None
cnt=0
for az in range(360):
    try: raw.at(np.array(so.hcc_to_rect(140.0,-40.0,float(az))).reshape(1,3))
    except ValueError: cnt+=1
print("unpadded set, -40 deg:", cnt, "of 360 refused")
s = {"draw_path":1,"sonore":"0.11.0","duration":1.0,"fs":16000,"source":"noise","room":"dry","elevation":-40,
     "stroke":[[t,-2+4*t,1.0] for t in np.linspace(0,1,61)]}
try: dp.synthesize(s); print("synthesize at elevation -40: rendered")
except ValueError as e: print("synthesize at elevation -40: REFUSED:", e)
s["elevation"]=[[0,1],[0,-40]]
try: dp.synthesize(s); print("synthesize with track 0 -> -40: rendered")
except ValueError as e: print("synthesize with track 0 -> -40: REFUSED:", e)
for sweep in [-39.0]:
    s["elevation"]=sweep
    try: dp.synthesize(s); print(f"synthesize at {sweep}: rendered")
    except ValueError as e: print(f"synthesize at {sweep}: REFUSED")
