"""One stepped iteration's time vs duration (tab's rain, all classes, one core), 2 repeats each."""
import time, sys
import numpy as np
import sonore as so
so.set_fft_workers(1)
from sonore.texture.stats import TextureStats
from sonore.texture.synth import synthesize
from sonore_sketch import sources
for d in map(float, sys.argv[1:]):
    target = TextureStats.measure(sources.rain(d, 16000))
    made, times = None, []
    for i in range(2):
        t = time.perf_counter(); made, _ = synthesize(target, duration=d, max_iter=1, rng=1, init=made); times.append(time.perf_counter() - t)
    print(f"{d:g} s: {[round(x,2) for x in times]} s per iteration, {min(times)/d:.3f} s per second of sound", flush=True)
