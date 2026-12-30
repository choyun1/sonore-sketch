import numpy as np, sonore as so
from sonore_sketch import scatter_events as se
def state(**c): return {"scatter_events":1,"duration":2.0,"fs":16000,**se.DEFAULTS,**c}
class Once:
    def rvs(self,size=None,random_state=None):
        x=np.full(size,1e6); x.flat[0]=0.05; return x
def cmp(changes,cents):
    k=se._knobs(state(**changes))
    r=so.event_train(se._event(k),2.5,Once(),pitch_cents=cents,rng=0).data[:,0]
    m=so.event_train(lambda q: se._event_at(k,q),2.5,Once(),pitch_cents=cents,rng=0).data[:,0]
    return 10*np.log10(np.sum(m**2)/np.sum(r**2))
for ch in [dict(event="noise"),dict(event="noise",noise_low=1000.,noise_high=2000.),dict(event="impact"),dict(event="impact",cutoff=6000.),
           dict(event="pip",frequency=7000.),dict(event="pip",frequency=7400.),dict(event="chirp",f_low=6000.,f_high=7400.),
           dict(event="pip",tone="harmonic",frequency=1000.,harmonics=30)]:
    print(ch,[round(cmp(ch,c),2) for c in (-2400,-700,-100,100,500)])
