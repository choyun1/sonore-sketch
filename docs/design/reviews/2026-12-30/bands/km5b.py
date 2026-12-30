# Reproduce K-M5b (harmonic) and one row of K-M5a (50 rounds) with the tab's own code; no script in tools/ prints these.
import sys
import numpy as np
sys.path.insert(0, "/home/user/sonore-sketch/src")
from sonore_sketch import draw_modulation as tab
def state(**c):
    s = {"draw_modulation": 1, "duration": 3.0, "fs": 16000, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
         "carrier": "tones", "iterations": 0, "rms_depth": 0.2, "seed": 1, "items": tab.B9_ITEMS, "bands": []}
    s.update(c); return s
def contrast(sound, s):
    drawn = tab.target(s)
    near = ((np.abs(drawn.w_t) <= 32) & (np.abs(drawn.w_t) >= 1))[None, :] & (drawn.w_f <= 4)[:, None]
    inside = near & (drawn.level >= drawn.level[near].max() - 6)
    outside = near & (drawn.level <= drawn.level[near].max() - 30)
    p = 10 ** (tab.measured(sound, s).level / 10)
    return 10 * np.log10(p[inside].mean() / p[outside].mean())
glide = [{"points": [[0, 500], [3, 4000]], "width": 1, "level": 0}]
# harmonic, no bands: to_sound's step (iterate) on the harmonic result
s = state(carrier="harmonic"); drawn = tab.target(s); x = tab.synthesize(s); out = [contrast(x, s)]
for i in range(10):
    x = drawn.iterate(x).normalize()
    if i + 1 in (1, 2, 5, 10): out.append(contrast(x, s))
print("harmonic, no bands, iterate:", " ".join(f"{v:.1f}" for v in out), "(doc: 23.0, 15.9, 17.1, 19.6, 21.9)")
s = state(carrier="harmonic", bands=glide)
print("harmonic, glide, tab:", " ".join(f"{contrast(tab.synthesize({**s, 'iterations': n}), s):.1f}" for n in (0, 1, 2, 5, 10)), "(doc: 18.8, 22.7, 23.9, 26.0, 26.8)")
s = state(bands=glide); drawn = tab.target(s); x = tab.synthesize(s); vals = {0: contrast(x, s)}
for i in range(50):
    x = tab.band_limit(tab._toward_blobs(x, drawn, glide), glide)
    if i + 1 in (10, 20, 50): vals[i + 1] = contrast(x, s)
print("tones, 1 oct glide, rounds 0/10/20/50:", vals, "(doc: 22.5, 26.9, 27.5, 27.9)")
