# Independent band gain from bands.md's words; no import of sonore_sketch for the formula.
import math, random, sys
import numpy as np
sys.path.insert(0, "/home/user/sonore-sketch/src")
from sonore_sketch import draw_modulation as tab

FLOOR = 10 ** (-60 / 20)
def center(points, t):
    if t <= points[0][0]: return points[0][1]
    if t >= points[-1][0]: return points[-1][1]
    for (t0, f0), (t1, f1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            a = (t - t0) / (t1 - t0)
            return math.exp((1 - a) * math.log(f0) + a * math.log(f1))
def one(band, f, t):
    d = abs(math.log2(f / center(band["points"], t)))
    peak = 10 ** (band.get("level", 0) / 20)
    half = band["width"] / 2
    if d <= half: return peak
    if d >= half + 1 / 6: return FLOOR
    x = (d - half) / (1 / 6)
    return FLOOR + (peak - FLOOR) * 0.5 * (1 + math.cos(math.pi * x))
def gain(bands, f, t):
    return max([FLOOR] + [one(b, f, t) for b in bands])

rng = random.Random(0); worst = 0
for trial in range(300):
    bands = []
    for _ in range(rng.randint(1, 5)):
        n = rng.randint(1, 4); times = sorted(rng.uniform(0, 3) for _ in range(n))
        times = [t for i, t in enumerate(times) if i == 0 or t > times[i-1] + 1e-6]
        bands.append({"points": [[t, rng.uniform(100, 6400)] for t in times], "width": rng.uniform(1/6, 4), "level": rng.uniform(-40, 0)})
    f = np.array([rng.uniform(20, 8000) for _ in range(40)]); t = np.array([rng.uniform(-0.5, 3.5) for _ in range(30)])
    ours = np.array([[gain(bands, fi, ti) for fi in f] for ti in t])
    theirs = tab.band_gain(bands, f, t)
    worst = max(worst, np.max(np.abs(20*np.log10(ours) - 20*np.log10(theirs))))
print("max |dB difference| independent vs band_gain over 300 random cases:", worst)
# Skirt numbers
b = [{"points": [[0, 1000]], "width": 1, "level": 0}]
for d in (0.5, 0.5 + 1/12, 0.5 + 1/6):
    print(f"gain {d:.3f} oct from center: {20*math.log10(gain(b, 1000*2**d, 0)):.2f} dB")
# K5: two bands whose skirts meet (flat tops 1/3 oct apart), max vs power sum at the crossing
b2 = [{"points": [[0, 1000]], "width": 1, "level": 0}, {"points": [[0, 1000*2**(1+1/6)]], "width": 1, "level": 0}]
fx = 1000 * 2 ** (0.5 + 1/12)
g1, g2 = one(b2[0], fx, 0), one(b2[1], fx, 0)
print(f"abutting skirts at crossing: max {20*math.log10(max(g1,g2)):.2f} dB, power sum {10*math.log10(g1**2+g2**2):.2f} dB")
