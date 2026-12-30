import numpy as np, sonore as so
from scipy.signal import windows
FS=16000; F_LO,F_HI=100.,6400.; NR,NC=72,256; OCT=6.0
def pat(grid,dur):
    tc=(np.arange(NC)+.5)/NC*dur; xc=(np.arange(NR)+.5)/NR*OCT
    amp=np.where(grid<=-60,0.,10**(grid/20))
    def p(t,x):
        t=np.ravel(t).astype(float); x=np.ravel(x).astype(float)
        at=np.stack([np.interp(t,tc,r) for r in amp])
        i=np.clip(np.searchsorted(xc,x)-1,0,NR-2); w=np.clip((x-xc[i])/(xc[i+1]-xc[i]),0,1)
        return at[i]*(1-w)[:,None]+at[i+1]*w[:,None]
    return p
def lvl(d,a,b,t0,t1,win):
    s=d[int(t0*FS):int(t1*FS)]; sp=np.abs(np.fft.rfft(s*win(len(s))))**2
    f=np.fft.rfftfreq(len(s),1/FS); band=(f>=F_LO*2**a)&(f<F_LO*2**b); return 10*np.log10(sp[band].mean())
bh=lambda n: windows.blackmanharris(n)
for carrier in ("tones","noise"):
  for hole in (-20.,-60.):
    out=[]
    for seed in range(1,9):
        g=np.zeros((NR,NC)); g[24:36,int(.4*NC):int(.6*NC)]=hole
        s=so.ripple_sound(pat(g,2.0),2.0,FS,f_lo=F_LO,f_hi=F_HI,carrier=carrier,rng=seed).mono().data[:,0]
        out.append((lvl(s,2.25,2.75,.85,1.15,np.hanning)-lvl(s,2.25,2.75,.25,.55,np.hanning),
                    lvl(s,2.25,2.75,.85,1.15,bh)-lvl(s,2.25,2.75,.25,.55,bh)))
    out=np.array(out)
    print(carrier,hole,"hann per seed",np.round(out[:,0],2),"BH per seed",np.round(out[:,1],1))
