import json, numpy as np, sonore as so
from sonore.frames.filterbank import cosine_filterbank
from sonore_sketch import draw_room
F = draw_room.points()
cfs = cosine_filterbank(32, 20.0, 8000.0).cfs
for line in open("/tmp/review_draw_room/inv.jsonl"):
    d = json.loads(line); r = d["r"]
    page_inv = so.band_rt60s((F, np.array(d["inv"])), cfs)   # what synth_ir uses from the page's curve
    son = so.band_rt60s(r, cfs, profile="inverted")
    son = son * r / np.median(son)
    ratio = page_inv / son
    print(f"RT60 {r}: page inverted / sonore inverted (median-scaled) on synth_ir bands: min {ratio.min():.2f} max {ratio.max():.2f} at {cfs[np.argmax(np.abs(np.log(ratio)))]:.0f} Hz")
    real = np.array(d["real"]); print("   real curve max", real.max(), "IR length s", draw_room.room({**{"rt60": d["real"], "fs":16000, "drr_db":0.0, "seed":1}}).duration)
