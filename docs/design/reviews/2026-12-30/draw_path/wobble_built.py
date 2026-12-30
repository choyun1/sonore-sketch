import sys, numpy as np
sys.path.insert(0, "/home/user/sonore-sketch/tools")
import measure_draw_path as m
import sonore as so
from sonore_sketch import draw_path as dp
hr = dp.hrirs()
wp = [(-3.0, 1.5), (-1.0, 3.0), (0.5, 1.5), (2.0, 3.0), (3.0, 1.5)]; du = [1.0]*4
fine = np.arange(0, 4, 1e-3); true_pts, total = m.minimum_jerk(wp, du, fine)
t, p = m.as_events(wp, du)
stroke = [[float(a), float(x), float(y)] for a, (x, y) in zip(t, p)]
print("built pipeline at 16 kHz (as the script), same events:")
for shape in [0.0, 0.15, 0.5]:
    tt, pp = dp.smoothed(stroke, shape)
    rms, peak = m.wobble_cents(tt, pp, hr, total)
    print(f"  shape {shape} m: peak speed {m.peak_speed(tt, pp):.2f} m/s, wobble RMS {rms:.2f} c, peak {peak:.2f} c")
dev = lambda pp: np.max(np.min(np.linalg.norm(pp[:,None,:]-true_pts[None,::10,:],axis=2),axis=1))
for shape in [0.0, 0.15, 0.5]:
    tt, pp = dp.smoothed(stroke, shape); print(f"  shape {shape} m: max distance from the hand's true path {100*dev(pp):.1f} cm")
