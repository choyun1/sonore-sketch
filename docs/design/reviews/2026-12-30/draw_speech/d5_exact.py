# D5: "so.klatt_synthesize(duration, fs, params) in Python reproduces the app's samples exactly".
import numpy as np, sonore as so
from sonore_sketch import draw_speech, page
doc = {"trackdraw": 1, "sonore": "0.11.0", "duration": 0.6, "fs": 16000, "mode": "klatt",
       "params": {"F0": [[0, 0.2, 0.2001, 0.4, 0.4001, 0.6], [120, 120, 0, 0, 110, 100]],   # a voicing gap drawn as zeros in F0 (data model)
                  "AV": [[0, 0.03, 0.55, 0.6], [0, 60, 60, 0]]}}
p = {k: tuple(v) for k, v in doc["params"].items()}
direct = so.klatt_synthesize(0.6, 16000, p, rng=0).data[:, 0]
app = draw_speech.synthesize(doc).data[:, 0]
gap = slice(int(0.25*16000), int(0.35*16000))
print("direct call, RMS in the F0=0 gap:", np.sqrt(np.mean(direct[gap]**2)))
print("app (F0 floored to 20 Hz), RMS in the gap:", np.sqrt(np.mean(app[gap]**2)))
print("max |app - direct| over the sound:", np.max(np.abs(app - direct)))
# The page's samples are float32
res = page.handle({"tab": "draw_speech", "state": {**doc, "params": {"AV": doc["params"]["AV"]}}})
s = np.frombuffer(res["samples"], dtype="<f4")
ref = draw_speech.synthesize({**doc, "params": {"AV": doc["params"]["AV"]}}).data[:, 0]
print("page samples dtype", s.dtype, " max |page - float64 synth|:", np.max(np.abs(s - ref)), " exactly equal:", np.array_equal(s, ref))
