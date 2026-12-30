import numpy as np
from sonore_sketch import scatter_events as se
def state(**c): return {"scatter_events":1,"duration":2.0,"fs":16000,**se.DEFAULTS,**c}
ev=lambda **c: se.event(state(**c)).data[:,0]
print("impact 7200 vs 8000 identical:", np.array_equal(ev(event="impact",cutoff=7200.),ev(event="impact",cutoff=8000.)))
print("noise high 7200 vs 7500 identical:", np.array_equal(ev(event="noise",noise_high=7200.),ev(event="noise",noise_high=7500.)))
x=ev(event="noise",noise_low=7300.,noise_high=7500.); print("noise 7300-7500 max abs:", np.abs(x).max())
s=se.synthesize(state(event="noise",noise_low=7300.,noise_high=7500.)); print("synth rms", s.rms)
p=ev(event="pip",tone="harmonic",frequency=7400.,harmonics=1); print("harmonic F0 7400 rms",np.sqrt(np.mean(p**2)))
