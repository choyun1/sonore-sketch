"""The tab's own pipeline (match_texture.steps) on the tab's own rain and on the
Scatter events default, at 2 s, 10 iterations, seed 1: SNR per class for each keep."""
import sys, json
import numpy as np
import sonore as so
so.set_fft_workers(1)
from sonore_sketch import match_texture, shared, page
STATE = {"match_texture": 1, "sonore": "0.11.0", "duration": 2.0, "fs": 16000, "source": "rain",
         "keep": ["marginals", "modulation", "correlations"], "iterations": 10, "seed": 1}
keeps = [[], ["marginals"], ["marginals", "modulation"], ["marginals", "modulation", "correlations"],
         ["modulation"], ["correlations"]]
print(" ".join(f"{b[:8]:>8}" for b in match_texture.BARS), " keep")
for keep in keeps:
    _, _, m = shared.finish(match_texture.steps({**STATE, "keep": keep}))
    n20 = sum(v >= 20 for v in m.values())
    print(" ".join(f"{m[b]:8.1f}" for b in match_texture.BARS), keep, f"  >=20 dB: {n20}/9")
    sys.stdout.flush()
