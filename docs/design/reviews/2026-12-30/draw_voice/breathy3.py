import json, numpy as np
from sonore_sketch import draw_voice, page
ex = json.loads(open("/home/user/sonore-sketch/app/examples/draw_voice.json").read())["state"]
for src in ("draw_speech",):
    st = {**ex, "source": src, "draw_speech": json.loads(open("/home/user/sonore-sketch/app/examples/draw_speech.json").read())["state"]}
    try:
        r = page.handle({"tab": "draw_voice", "state": st, "measure": True})
    except Exception as e:
        print("err", e); 
        st = {**ex, "source": src}
        r = page.handle({"tab": "draw_voice", "state": st, "measure": True})
    v = r["voice"]; f0 = np.array(v["f0"]); b = np.array(v["breathiness"])
    print(src, "voiced windows", (f0>0).sum(), "breathiness max", b[f0>0].max(), "median", np.median(b[f0>0]))
