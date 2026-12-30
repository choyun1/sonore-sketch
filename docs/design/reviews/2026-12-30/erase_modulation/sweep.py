import numpy as np, sonore as so
FS=16000; t=np.arange(int(2*FS))/FS
def train(direction):
    period=0.25; ph=(t%period)/period
    lf = np.log2(500)+ (np.log2(3000)-np.log2(500))*(1-ph if direction=="down" else ph)
    f = 2**lf; x = np.sin(2*np.pi*np.cumsum(f)/FS)
    return so.Sound(x[:,None], FS)
for d in ("down","up"):
    ms = so.ModulationSpectrum.octave(train(d), f_lo=100, f_hi=6400)
    r=(np.abs(ms.w_t)>=2)&(np.abs(ms.w_t)<=16); dd=(ms.w_f>=0.5)&(ms.w_f<=4)
    p=lambda m: 10*np.log10(np.mean(10**(ms.level[np.ix_(dd,r&m)]/10)))
    print(d, "positive-rate minus negative-rate power", round(p(ms.w_t>0)-p(ms.w_t<0),1), "dB")
