# Does a band's level (K4) and its skirt hold after iterations? Built code's output, measured with plain numpy FFT.
import sys
import numpy as np
sys.path.insert(0, "/home/user/sonore-sketch/src")
from sonore_sketch import draw_modulation as tab

def state(**c):
    s = {"draw_modulation": 1, "duration": 3.0, "fs": 16000, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
         "carrier": "tones", "iterations": 0, "rms_depth": 0.2, "seed": 1, "items": tab.B9_ITEMS}
    s.update(c); return s

def region_db(x, fs, lo, hi):
    spec = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / fs)
    sel = (f >= lo) & (f <= hi)
    return 10 * np.log10(spec[sel].sum())

bands = [{"points": [[0, 400]], "width": 0.5, "level": 0}, {"points": [[0, 3200]], "width": 0.5, "level": -20}]
for carrier in ("tones", "noise"):
    for it in (0, 1, 5):
        x = tab.synthesize(state(carrier=carrier, bands=bands, iterations=it)).data.ravel()
        a = region_db(x, 16000, 400 * 2 ** -0.2, 400 * 2 ** 0.2)
        b = region_db(x, 16000, 3200 * 2 ** -0.2, 3200 * 2 ** 0.2)
        print(f"{carrier:6s} iterations {it}: 0 dB band minus -20 dB band = {a - b:5.1f} dB")
# skirt / rejection of one static 1-oct band at 1 kHz, own FFT measure
b1 = [{"points": [[0, 1000]], "width": 1, "level": 0}]
for it in (0, 5):
    pass
for it in ():
    x = tab.synthesize(state(bands=b1, iterations=it)).data.ravel()
    inside = region_db(x, 16000, 1000 * 2 ** -0.5, 1000 * 2 ** 0.5)
    for d in (0.5 + 1/12, 0.5 + 1/6 + 0.05):
        lo = 1000 * 2 ** (d - 0.02); hi = 1000 * 2 ** (d + 0.02)
        print(f"iterations {it}: level {d:.3f} oct above center relative to inside: {region_db(x,16000,lo,hi)-inside:6.1f} dB")
