"""Time per stepped iteration (as the tab steps) at 2 s and 30 s on the tab's rain, all classes, one core."""
import time
import numpy as np
import sonore as so
so.set_fft_workers(1)
from sonore.texture.stats import TextureStats
from sonore.texture.synth import synthesize
from sonore_sketch import sources
for d in (2.0, 30.0):
    src = sources.rain(d, 16000)
    t = time.perf_counter(); target = TextureStats.measure(src); tm = time.perf_counter() - t
    made, times = None, []
    for i in range(3 if d == 2 else 2):
        t = time.perf_counter()
        made, _ = synthesize(target, duration=d, max_iter=1, rng=1, init=made)
        times.append(time.perf_counter() - t)
    print(f"{d:g} s: measure {tm:.2f} s, stepped iterations {[round(x,2) for x in times]} s, per second of sound {np.median(times)/d:.3f}", flush=True)
