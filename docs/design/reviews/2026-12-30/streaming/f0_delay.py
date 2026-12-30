import sys; sys.path.insert(0,'src')
import numpy as np, sonore as so
from sonore_sketch.sources import syllables
fs=16000
rng=np.random.default_rng(0)
for dur in (3.0, 10.0):
  s=syllables(dur, fs)
  x=s.data[:,0]
  for snr_noise in (0.0, 0.05, 0.2):
    y = x + snr_noise*np.std(x)*rng.standard_normal(x.size)*3
    live = so.f0_track(so.Sound(y.astype('<f4').astype(float), fs), delay=0.05)
    pcm = np.round(y/np.abs(y).max()*32000).astype('<i2')  # as saved: peak just under full scale
    fresh = so.f0_track(so.Sound(pcm.astype(float)/32768, fs))  # what draw_voice runs when not given pitch
    a=np.asarray(live.f0).reshape(-1); b=np.asarray(fresh.f0).reshape(-1)
    n=min(a.size,b.size); a,b=a[:n],b[:n]
    vd=np.mean((a>0)!=(b>0)); both=(a>0)&(b>0)
    rel=np.abs(a[both]/b[both]-1)
    print(f"dur {dur} noise {snr_noise}: windows {n}, voicing differs {100*vd:.2f}%, both voiced {both.sum()}, >1% apart {100*np.mean(rel>0.01):.2f}%, max rel {rel.max() if rel.size else 0:.3g}")
    fresh05 = so.f0_track(so.Sound(pcm.astype(float)/32768, fs), delay=0.05)
    c=np.asarray(fresh05.f0).reshape(-1)[:n]
    print(f"   same delay, scaled+pcm16: voicing differs {100*np.mean((a>0)!=(c>0)):.2f}%, max abs diff {np.abs(a-c).max():.3g}")
