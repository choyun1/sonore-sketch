import time, numpy as np, sonore as so
from sonore_sketch import draw_path as dp

def st(stroke, **kw):
    return {"draw_path":1,"sonore":"0.11.0","duration":1.0,"fs":16000,"source":"noise","room":"dry",
            "stroke":stroke,"elevation":0,**kw}

def try_render(name, s):
    try:
        dp.synthesize(s); print(f"  {name}: rendered")
    except ValueError as e:
        print(f"  {name}: REFUSED ({e})")

print("C. faster than sound through the duration stretch / speed track")
# The doc's own default starting stroke (model.js startingStroke): 6 m pass over 2 s of drawing
start = [[round(2*f,3), round(-3+6*f,2), round(1.2+0.6*(2*f-1)**2,2)] for f in np.linspace(0,1,61)]
for d in [0.5, 0.2, 0.1, 0.05]:
    try_render(f"default stroke, duration {d} s", st(start, duration=d))
# a radial stroke toward the head and back, drawn over 2 s
radial = [[t, 0.0, 3.8 - 3.4*abs(np.sin(np.pi*t/2))] for t in np.linspace(0,2,121)]
for d in [1.0, 0.5, 0.2]:
    try_render(f"radial in-and-out stroke drawn in 2 s, duration {d} s", st([list(map(float,p)) for p in radial], duration=d))
# speed track concentrated: slow most of the path, 8x on the inbound part
for d in [3.0, 2.0, 1.0]:
    try_render(f"radial stroke, duration {d} s, speed track [1/8 .. 8]",
               st([list(map(float,p)) for p in radial], duration=d, speed=[[0,0.3,0.3,0.5,0.5,1],[0.125,0.125,8,8,0.125,0.125]]))

print("\nD. elevation sweep (doc: -40..90 renders, -41 refused)")
h = dp.hrirs()
for el in [-40, -40.5, -41, -45, 90]:
    pts = np.column_stack(so.hcc_to_rect(np.full(360,140.0), np.full(360,float(el)), np.arange(360.0)))
    try:
        h.at(pts); print(f"  elevation {el}: all 360 azimuths ok")
    except ValueError as e:
        print(f"  elevation {el}: refused ({str(e)[:60]})")

print("\nE. a stroke through the head's center")
line = [[t, -1+2*t, 0.0] for t in np.linspace(0,1,101)]
t, p = dp.trajectory(st(line))
step = np.linalg.norm(np.diff(p,axis=0),axis=1)
i = np.argmax(step)
print(f"  largest step {step[i]:.3f} m between t={t[i]:.3f} and {t[i+1]:.3f} s ({step[i]/(t[i+1]-t[i]):.0f} m/s); median step {np.median(step):.4f} m")
print(f"  points around it: {np.round(p[i-1:i+3,:2],3).tolist()}")
for d in [1.0, 0.3, 0.1]:
    try_render(f"through-center line drawn in 1 s, duration {d}", st(line, duration=d))

print("\nB. the speed track moves where on the path the elevation happens")
straightline = [[t, -3+6*t, 1.0] for t in np.linspace(0,1,101)]
elev = [[0,0.5,0.5001,1],[0,0,60,60]]  # rises to 60 deg at page time 0.5 s
for sp in [None, [[0,1],[1,1]], [[0,0.5,0.5,1],[4,4,0.5,0.5]]]:
    t, p = dp.trajectory(st(straightline, duration=1.0, elevation=elev, speed=sp))
    _, e, az = so.rect_to_hcc(*p.T)
    k = np.argmax(e > 30)
    x_at = np.degrees(np.arctan2(p[k,0], p[k,1]))
    print(f"  speed {sp}: elevation jumps at azimuth {az[k]:.0f} deg (horizontal x={p[k,0]*np.cos(0):.2f}..)")

print("\nF. render time at 32 kHz, native")
s = st(start, duration=3.0)
for room in ["dry", "room"]:
    for d in [3.0, 10.0, 30.0]:
        runs=[]
        for _ in range(2):
            t0=time.perf_counter(); dp.synthesize({**s,"duration":d,"room":room}); runs.append(time.perf_counter()-t0)
        print(f"  {room} {d:.0f} s: {min(runs):.2f} s")
