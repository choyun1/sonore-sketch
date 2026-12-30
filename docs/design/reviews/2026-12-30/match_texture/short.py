"""The tab at short page durations: what happens with each keep."""
import numpy as np
import sonore as so
from sonore_sketch import match_texture, shared
base = {"match_texture": 1, "sonore": "0.11.0", "fs": 16000, "source": "rain", "iterations": 1, "seed": 1}
for d in (0.05, 0.2, 0.3, 0.5, 1.0):
    for keep in ([], ["marginals", "modulation"], ["correlations"]):
        try:
            s, o, m = shared.finish(match_texture.steps({**base, "duration": d, "keep": keep}))
            print(d, keep, "ok", s.n_samples, o.n_samples, "finite", bool(np.isfinite(s.data).all()), "bars", [round(v,1) for v in m.values()])
        except Exception as e:
            print(d, keep, type(e).__name__, str(e)[:160])
