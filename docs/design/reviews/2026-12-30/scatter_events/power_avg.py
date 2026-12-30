import numpy as np, sonore as so
from sonore_sketch import scatter_events as se
def state(**c): return {"scatter_events":1,"duration":2.0,"fs":16000,**se.DEFAULTS,**c}
fs=16000
rng=np.random.default_rng(1)
orig=so.gaussian_noise
def run(changes,cents,trials=200):
    k=se._knobs(state(**changes)); r=2**(cents/1200)
    pm=[];pr=[]
    for i in range(trials):
        seed=int(rng.integers(1e9))
        se._noise=lambda n,fs,seed=seed: orig(n/fs,fs,rng=seed).data
        so_g=lambda d,f,rng=None,seed=seed,**kw: orig(d,f,rng=seed,**kw)
        se.so.gaussian_noise=so_g
        base=se._event_at(k,1.0)
        made=se._event_at(k,r).data[:,0]
        pos=np.arange(int(np.ceil(base.n_samples/r)))*r
        res=so.core.utils._read_between_samples(base.data[:,0],pos,stretch=max(r,1.0))
        pm.append(np.sum(made**2)); pr.append(np.sum(res**2))
        se.so.gaussian_noise=orig
    return 10*np.log10(np.mean(pm)/np.mean(pr))
for ch in [dict(event="noise"),dict(event="noise",noise_low=1000.,noise_high=2000.),dict(event="noise",noise_low=3000.,noise_high=7500.),
           dict(event="impact"),dict(event="impact",cutoff=6000.),dict(event="impact",cutoff=300.,decay=0.002)]:
    print(ch,[round(run(ch,c),2) for c in (-1200,-300,300,700)])
