import time, numpy as np, sonore as so
from sonore_sketch import scatter_events as se
def state(**c): return {"scatter_events":1,"duration":2.0,"fs":16000,**se.DEFAULTS,**c}
def t(f):
    s=time.perf_counter(); r=f(); return time.perf_counter()-s, r
for dur,ev in [(2.0,"chirp"),(2.0,"noise"),(30.0,"chirp"),(30.0,"noise")]:
    st=state(duration=dur,event=ev,length=0.5,rate=1000,pitch_sd=1200.)
    se._event.cache_clear()
    made,_=t(lambda: se.synthesize(st))
    k=se._knobs(st)
    res,_=t(lambda: se.train(se._event(k),dur,1000.0,pitch_sd=1200.))
    print(f"{ev} {dur} s: made {made:.1f} s, resampled {res:.1f} s",flush=True)
for ev in se.EVENTS:
    st=state(duration=3.0,event=ev,rate=100,pitch_sd=600.)
    a,s=t(lambda: se.synthesize(st)); b,_=t(lambda: se.modulation(s))
    print(f"{ev} 3 s 100/s 600 cents: render {a:.2f} + modspec {b:.2f} = {a+b:.2f}")
