import json, time
from sonore_sketch import page
for tab in ["draw_speech","draw_spectrogram","erase_spectrogram","draw_modulation"]:
    doc = json.load(open(f"/home/user/sonore-sketch/app/examples/{tab}.json"))["state"]
    doc = dict(doc, duration=10)
    req = {"tab": tab, "state": doc}
    page.handle(req)
    t=time.perf_counter(); r=page.handle(req); h=time.perf_counter()-t
    print(tab, f"handle {h:.2f}s", {k:v for k,v in r.items() if 'second' in k.lower()})
