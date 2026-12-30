import numpy as np, sonore as so
from sonore_sketch import draw_path as dp
h = dp.hrirs()
az = np.arange(44.0, 46.0, 0.001)
pts = np.column_stack(so.hcc_to_rect(np.full(len(az),140.0), np.full(len(az),-40.0), az))
bad=[]
for a,p in zip(az,pts):
    try: h.at(p.reshape(1,3))
    except ValueError: bad.append(a)
print(f"refused azimuths near 45 at -40 deg: {len(bad)} of {len(az)} in 0.001 deg steps, from {min(bad):.4f} to {max(bad):.4f}" if bad else "none")
