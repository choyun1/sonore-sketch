# Rejection of the built tab, static band at 1 kHz, measured by Welch PSD (Hann 4096), power summed per 1/12-oct slot.
import sys
import numpy as np
from scipy.signal import welch
sys.path.insert(0, "/home/user/sonore-sketch/src")
from sonore_sketch import draw_modulation as tab
def state(**c):
    s = {"draw_modulation": 1, "duration": 3.0, "fs": 16000, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
         "carrier": "tones", "iterations": 0, "rms_depth": 0.2, "seed": 1, "items": tab.B9_ITEMS}
    s.update(c); return s
def profile(x):
    f, P = welch(x, 16000, window="hann", nperseg=4096)
    edges = 100 * 2 ** (np.arange(0, 73) / 12); c = np.sqrt(edges[:-1] * edges[1:])
    return c, np.array([P[(f >= a) & (f < b)].sum() + 1e-30 for a, b in zip(edges[:-1], edges[1:])])
for it in (0, 5):
  for carrier in ("tones", "harmonic", "noise"):
    for width in (2.0, 1.0, 1/3):
        if it and carrier == "harmonic": continue
        x = tab.synthesize(state(carrier=carrier, iterations=it, bands=[{"points": [[0, 1000]], "width": width, "level": 0}])).data.ravel()
        c, p = profile(x); d = np.abs(np.log2(c / 1000))
        out = d >= width / 2 + 0.5
        print(f"iter {it} {carrier:8s} {width:.2f} oct: rejection {10*np.log10(p[d <= width/2].mean()/p[out].mean()):5.1f} dB")
