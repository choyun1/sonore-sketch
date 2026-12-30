"""Stepped (max_iter=1, init=last) against one call, at N iterations, the tab's rain 2 s, all classes.
Reports average SNR over the paper's classes and per-class, measured as the tab measures (uniform)."""
import sys, time
import numpy as np
import sonore as so
so.set_fft_workers(1)
from sonore.texture.stats import PAPER_CLASSES, TextureStats
from sonore.texture.synth import synthesize
from sonore_sketch import sources
N = int(sys.argv[1]) if len(sys.argv) > 1 else 30
src = sources.rain(2.0, 16000)
target = TextureStats.measure(src)
def snr(x):
    return target.snr(TextureStats.measure(x, model=target.model, window="uniform"), classes=PAPER_CLASSES)
t = time.perf_counter()
whole, rep = synthesize(target, duration=2.0, max_iter=N, stop_db=np.inf, rng=1)
tw = time.perf_counter() - t
t = time.perf_counter(); made = None; curve = []
for i in range(N):
    made, _ = synthesize(target, duration=2.0, max_iter=1, rng=1, init=made)
    s = snr(made); curve.append(np.mean(list(s.values())))
ts = time.perf_counter() - t
sw, ss = snr(whole), snr(made)
print(f"N={N} one call: {tw:.1f} s avg {np.mean(list(sw.values())):.1f} dB (best iteration {rep['best_iteration']}); stepped: {ts:.1f} s (incl. per-step measuring) avg {np.mean(list(ss.values())):.1f} dB")
print("one call per class:", {k: round(v, 1) for k, v in sw.items()})
print("stepped per class: ", {k: round(v, 1) for k, v in ss.items()})
print("one call curve at 1,2,5,10,15,20,30:", [round(np.mean(list(rep['snr'][i-1].values())),1) for i in (1,2,5,10,15,20,30) if i <= N])
print("stepped curve at   1,2,5,10,15,20,30:", [round(curve[i-1],1) for i in (1,2,5,10,15,20,30) if i <= N])
