# A narrow band low down, between STFT bins (50 Hz apart): where does the sound go?
import sys
import numpy as np
from scipy.signal import welch
sys.path.insert(0, "/home/user/sonore-sketch/src")
from sonore_sketch import draw_modulation as tab
def state(**c):
    s = {"draw_modulation": 1, "duration": 3.0, "fs": 16000, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
         "carrier": "tones", "iterations": 0, "rms_depth": 0.2, "seed": 1, "items": tab.B9_ITEMS}
    s.update(c); return s
for center, width in ((125, 1/6), (125, 1/3), (175, 1/6), (300, 1/6), (300, 1/3), (1000, 1/6)):
    bands = [{"points": [[0, center]], "width": width, "level": 0}]
    stf = np.arange(0, 8001, 50.0)
    print(f"band {center} Hz, {width:.3f} oct: largest gain on the 50 Hz bin grid {20*np.log10(tab.band_gain(bands, stf, np.array([0.0])).max()):6.1f} dB", end="; ")
    x = tab.synthesize(state(bands=bands)).data.ravel()
    f, P = welch(x, 16000, nperseg=4096)
    near = np.abs(np.log2(np.maximum(f, 1) / center)) <= width / 2 + 1 / 6
    print(f"share of output power within the band and its skirts: {100 * P[near].sum() / P[(f>=90)&(f<=7000)].sum():5.1f}%")
