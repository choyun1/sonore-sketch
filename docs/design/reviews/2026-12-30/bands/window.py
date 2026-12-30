# Is K-M1's rejection set by the -60 dB floor or by the 20 ms window? Own STFT mask (scipy), own gain, on the tab's unbanded tones sound.
import sys, math
import numpy as np
from scipy.signal import stft, istft
sys.path.insert(0, "/home/user/sonore-sketch/src")
from sonore_sketch import draw_modulation as tab
sys.path.insert(0, "/tmp/review_bands"); 
FS = 16000
def g(f, width, floor_db):
    floor = 10 ** (floor_db / 20)
    d = np.abs(np.log2(np.maximum(f, 1e-3) / 1000)) - width / 2
    e = np.clip(d / (1/6), 0, 1)
    return floor + (1 - floor) * 0.5 * (1 + np.cos(np.pi * e))
def profile(x):
    spec = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / FS)
    edges = 100 * 2 ** (np.arange(0, 73) / 12); c = np.sqrt(edges[:-1] * edges[1:])
    return c, np.array([spec[(f >= a) & (f < b)].sum() for a, b in zip(edges[:-1], edges[1:])])
s = {"draw_modulation": 1, "duration": 3.0, "fs": FS, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
     "carrier": "tones", "iterations": 0, "rms_depth": 0.2, "seed": 1, "items": tab.B9_ITEMS, "bands": []}
x = tab.synthesize(s).data.ravel()
for width in (2.0, 1.0):
    for win_s in (0.02, 0.08):
        for floor_db in (-60, -120):
            n = int(win_s * FS)
            f, t, Z = stft(x, FS, window="hann", nperseg=n, noverlap=3 * n // 4)
            _, y = istft(Z * g(f, width, floor_db)[:, None], FS, window="hann", nperseg=n, noverlap=3 * n // 4)
            c, p = profile(y[: len(x)]); d = np.abs(np.log2(c / 1000))
            print(f"{width:.0f} oct, window {1000*win_s:.0f} ms, floor {floor_db} dB: rejection {10*np.log10(p[d<=width/2].mean()/p[d>=width/2+0.5].mean()):5.1f} dB")
print("--- per-slot attenuation, 2 oct, 20 ms, floor -60, own STFT")
n = 320
f, t, Z = stft(x, FS, window="hann", nperseg=n, noverlap=3 * n // 4)
_, y = istft(Z * g(f, 2.0, -60)[:, None], FS, window="hann", nperseg=n, noverlap=3 * n // 4)
c, px = profile(x); _, py = profile(y[:len(x)])
for hz in (150, 250, 300, 346, 400, 1000, 2500, 3000, 4000, 6000):
    i = np.argmin(np.abs(c - hz)); print(f"{c[i]:6.0f} Hz: input {10*np.log10(px[i]/px.max()):6.1f} dB, output/input {10*np.log10(py[i]/px[i]):6.1f} dB, gain^2 at slot {20*np.log10(g(np.array([c[i]]),2.0,-60)[0]):6.1f} dB")
