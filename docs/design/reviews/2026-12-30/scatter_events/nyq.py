import numpy as np, sonore as so
from sonore_sketch import scatter_events as se
def state(**c): return {"scatter_events":1,"duration":2.0,"fs":16000,**se.DEFAULTS,**c}
for f,c in [(5000,500),(6000,300),(7000,100),(7000,300),(7000,500),(7400,100),(7400,-100),(7400,-1200)]:
    k=se._knobs(state(event="pip",frequency=float(f))); r=2**(c/1200)
    base=se._event(k).data[:,0]
    made=se._event_at(k,r).data[:,0]
    pos=np.arange(int(np.ceil(len(base)/r)))*r
    res=so.core.utils._read_between_samples(base,pos,stretch=max(r,1.0))
    db=lambda x: 10*np.log10(np.sum(x**2)/len(x)+1e-30)
    print(f"{f} Hz {c:+d} cents -> {f*r:.0f} Hz: made {db(made)-db(base):+.1f} dB, resampled {db(res)-db(base):+.1f} dB (re the unshifted event's mean power)")
