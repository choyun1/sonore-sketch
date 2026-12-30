import numpy as np, math
from sonore_sketch import draw_spectrogram as ds
L=ds.example_levels(); amp=np.where(np.isneginf(L),0,10**(L/20))
nr,nc=L.shape; xc=(np.arange(nr)+.5)/nr*6
h=np.arange(2,129); x=np.log2(h*50/100)
# envelope at each harmonic per column (bilinear in rows)
i=np.clip(np.searchsorted(xc,x)-1,0,nr-2); w=np.clip((x-xc[i])/(xc[i+1]-xc[i]),0,1)
env=amp[i]*(1-w)[:,None]+amp[i+1]*w[:,None]   # harmonics x columns
# for each painted cell at 0 dB (stroke center), the strongest harmonic envelope within +-1 row band... simpler: per stroke-center cell (level 0), the envelope at the nearest harmonic
centers=np.argwhere(L==0)
worst=[]
for r,c in centers:
    f=100*2**xc[r]; k=np.argmin(abs(h*50-f)); worst.append((20*np.log10(max(env[k,c],1e-12)), r, c, f))
worst.sort()
vals=np.array([v[0] for v in worst])
print("0 dB cells:",len(vals),"; nearest harmonic's envelope there: min %.1f dB, 10th pct %.1f, median %.1f"%(vals.min(),np.percentile(vals,10),np.median(vals)))
print("worst five (dB,row,col,Hz):",[(round(a,1),b,cc,round(d)) for a,b,cc,d in worst[:5]])
# per column: max over harmonics of envelope, vs painted max
colmax=20*np.log10(np.maximum(env.max(0),1e-12)); painted=L.max(0)
m=np.isfinite(painted)&(painted==0)
print("columns with a 0 dB cell:",m.sum(),"; columns whose loudest harmonic is below -20 dB:",(colmax[m]<-20).sum(), "below -10:",(colmax[m]<-10).sum())
