# D4(b) at its strongest: keep 5 ms time windows, but stretch them by linear interpolation
# (MATLAB interp1) instead of a cubic spline. How far is that from the stretched line?
import numpy as np
from scipy.interpolate import CubicSpline
hop=0.005
wt=np.arange(0,0.2+hop/2,hop)
bt=np.array([0,0.05,0.09,0.2]); bv=np.array([1200.,1200,1700,1700])
wv=np.interp(wt,bt,bv)
for s in (1.5,1.3,0.7,2.0):
    new=np.arange(0,0.2*s+hop/2,hop)           # the stretched track's own 5 ms windows
    lin=np.interp(new/s,wt,wv)                 # linear resampling of the windows
    spl=CubicSpline(wt*s,wv)(new)
    target=np.interp(new,bt*s,bv)
    print(f"x{s}: at the new 5 ms windows, max|linear-resampled windows - stretched line| = {np.max(np.abs(lin-target)):.3g} Hz;"
          f" spline {np.max(np.abs(spl-target)):.3g} Hz; overshoot linear {lin.max()-1700:.3g}")
print("between windows (sample level, 16 kHz):")
for s in (1.5,1.3):
    new=np.arange(0,0.2*s+hop/2,hop); lin=np.interp(new/s,wt,wv)
    fine=np.arange(0,0.2*s,1/16000)
    print(f"x{s}: max|linear windows interpolated to samples - stretched line| = {np.max(np.abs(np.interp(fine,new,lin)-np.interp(fine,bt*s,bv))):.3g} Hz")
