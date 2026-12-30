import json, numpy as np, sonore as so
from sonore.frames.filterbank import cosine_filterbank
from sonore_sketch import draw_room
F = draw_room.points()
cfs = cosine_filterbank(32, 20.0, 8000.0).cfs
sel = cfs >= 50
for line in open("/tmp/review_draw_room/inv.jsonl"):
    d = json.loads(line); r = d["r"]
    for kind, prof in (("inv","inverted"),("real","ecological")):
        page = so.band_rt60s((F, np.array(d[kind])), cfs)
        son = so.band_rt60s(r, cfs, profile=prof); son = son * r / np.median(son)
        ratio = (page / son)[sel]
        k = np.argmax(np.abs(np.log(ratio)))
        print(f"RT60 {r} {kind}: page/sonore on bands >=50 Hz: {ratio.min():.3f}..{ratio.max():.3f}, worst at {cfs[sel][k]:.0f} Hz; page median {np.median(d[kind]):.3f}")
    son = so.band_rt60s(r, cfs, profile="inverted")
    print("   sonore inverted unscaled: min", son.min().round(3), "at", cfs[np.argmin(son)].round(0), "max", son.max().round(3), "at", cfs[np.argmax(son)].round(0), " ; real at 20 Hz", so.band_rt60s(r, cfs)[0].round(3))
