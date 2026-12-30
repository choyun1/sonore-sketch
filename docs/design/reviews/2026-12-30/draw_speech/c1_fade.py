# Is sonore's SS=1 voiced source |RGP(kF0)| times first difference at every harmonic, or is it band-limited?
import numpy as np, sonore as so
from sonore.sources.klatt import _rgp
for fs in (8000,16000):
    d=1.0; f0=100.0
    x=so.harmonic_complex(d,fs,([0.],[f0]),amplitudes=lambda _,f:_rgp(f,fs)).data[:,0]
    X=np.abs(np.fft.rfft(x)); bins=np.fft.rfftfreq(len(x),1/fs)
    def lvl(f): return X[np.argmin(np.abs(bins-f))]
    ref=lvl(1000)/_rgp(1000.,fs)
    print("fs",fs)
    for f in (1000,3000,3200,3300,3400,3500,3600,3700,3900, 6500,7000,7200,7300,7900):
        if f< fs/2:
            print(f"  {f} Hz: level re |RGP| model {20*np.log10(lvl(f)/_rgp(float(f),fs)/ref):8.2f} dB")
    # whole klatt output: harmonic at 3500 Hz with F4=3500 at 8 kHz
