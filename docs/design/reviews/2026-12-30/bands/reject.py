# Rejection of the built tab (static band at 1 kHz), measured by FFT power summed per 1/12-octave slot.
import sys
import numpy as np
sys.path.insert(0, "/home/user/sonore-sketch/src")
from sonore_sketch import draw_modulation as tab

def state(**c):
    s = {"draw_modulation": 1, "duration": 3.0, "fs": 16000, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
         "carrier": "tones", "iterations": 0, "rms_depth": 0.2, "seed": 1, "items": tab.B9_ITEMS}
    s.update(c); return s

def profile(x, fs=16000):
    spec = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / fs)
    edges = 100 * 2 ** (np.arange(0, 6 * 12 + 1) / 12)
    centers = np.sqrt(edges[:-1] * edges[1:])
    p = np.array([spec[(f >= a) & (f < b)].sum() for a, b in zip(edges[:-1], edges[1:])])
    return centers, p

for carrier in ("tones", "harmonic", "noise"):
    for width in (2.0, 1.0, 1/3):
        x = tab.synthesize(state(carrier=carrier, bands=[{"points": [[0, 1000]], "width": width, "level": 0}])).data.ravel()
        c, p = profile(x)
        d = np.abs(np.log2(c / 1000))
        inside, outside = p[d <= width / 2].mean(), p[d >= width / 2 + 0.5].mean()
        worst = c[d >= width / 2 + 0.5][np.argmax(p[d >= width / 2 + 0.5])]
        print(f"{carrier:8s} {width:.2f} oct: rejection {10*np.log10(inside/outside):5.1f} dB; loudest outside slot at {worst:6.0f} Hz, {10*np.log10(p[d >= width/2+0.5].max()/inside):6.1f} dB re inside mean")
