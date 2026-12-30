import numpy as np
from sonore_sketch import draw_path as dp
def st(stroke, **kw):
    return {"draw_path":1,"sonore":"0.11.0","duration":1.0,"fs":16000,"source":"noise","room":"dry","stroke":stroke,"elevation":0,**kw}
# five in-and-out scribbles toward the head, 3.5 m each way, drawn over 5 s (a 1.4 m/s hand)
t = np.linspace(0, 5, 301)
y = 0.4 + 3.5*np.abs(np.sin(np.pi*t))  # 5 round trips
radial = [[float(a), 0.0, float(b)] for a,b in zip(t,y)]
for d in [1.0, 0.5, 0.3, 0.2, 0.1, 0.05]:
    try:
        tt, p = dp.trajectory(st(radial, duration=d))
        r = np.linalg.norm(p,axis=1); v = np.diff(r)/np.diff(tt)
        dp.synthesize(st(radial, duration=d)); print(f"duration {d}: rendered (peak radial speed toward head {-v.min():.0f} m/s)")
    except ValueError as e:
        print(f"duration {d}: REFUSED (peak radial speed {-v.min():.0f} m/s): {e}")
