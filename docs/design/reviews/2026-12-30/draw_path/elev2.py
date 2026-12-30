import numpy as np, sonore as so
from sonore_sketch import draw_path as dp
sofa = so.HRIRSet.from_sofa("/usr/share/libmysofa/MIT_KEMAR_normal_pinna.sofa")
cnt=[az for az in range(360) if not __import__('builtins').any([])]
bad=[]
for az in range(360):
    try: sofa.at(np.array(so.hcc_to_rect(140.0,-40.0,float(az))).reshape(1,3))
    except ValueError: bad.append(az)
print("SOFA float64 set, -40 deg, refused azimuths:", bad)
for stroke in ([[0, 1.0, 1.0]], [[0, 1.0, -1.0]], [[t, -2+4*t, 2.0-4*abs(t-0.5)] for t in np.linspace(0,1,61)]):
    s = {"draw_path":1,"sonore":"0.11.0","duration":1.0,"fs":16000,"source":"noise","room":"dry","elevation":-40,"stroke":stroke}
    try: dp.synthesize(s); print("rendered", stroke[:1])
    except ValueError as e: print("REFUSED", stroke[:1], "->", e)
