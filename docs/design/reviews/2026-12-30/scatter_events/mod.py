import numpy as np, sonore as so
from sonore_sketch import scatter_events as se
from sonore.views.modspectrogram import _kept_bands, _band_widths
def state(**c): return {"scatter_events":1,"duration":2.0,"fs":16000,**se.DEFAULTS,**c}
bank=so.cosine_filterbank(n_bands=16,f_lo=100,f_hi=7000)
keep=_kept_bands(bank)
print("kept cfs",np.round(np.asarray(bank.cfs)[keep][:3],1),"widths",np.round(_band_widths(bank)[keep][:3],1))
for d in (0.05,0.1,0.6,2.0,3.0):
    s=se.synthesize(state(duration=d))
    m=se.modulation(s)["pooled"]
    lv=np.frombuffer(m["data"],np.uint8).reshape(m["n_rates"],m["n_windows"])
    t=m["t_start"]+m["t_step"]*np.arange(m["n_windows"])
    v=t[lv.any(0)]
    print(d, "rates",m["rates"][0],"to",m["rates"][-1], "valid", (v[0],v[-1]) if len(v) else None)
