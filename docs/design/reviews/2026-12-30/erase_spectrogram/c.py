import numpy as np, sonore as so
from sonore_sketch import erase_spectrogram as es
FS=16000
noise=so.gaussian_noise(2.0,FS,rng=1)
for ncol in (2,3,4,5):
  for win in (0.005,0.032):
    cut=np.zeros((256,256)); cut[:,128-ncol//2:128-ncol//2+ncol]=60
    an=so.GaborFrame(win,win/4).analyze(noise); out=(an*es.gains(cut,an.f,an.t,2.0,FS)).to_sound()
    d=out.data[:,0]; c=(128-ncol//2+ncol/2)/256*2.0
    mid=d[int((c-0.002)*FS):int((c+0.002)*FS)]; ref=d[int(.2*FS):int(.6*FS)]
    e=np.mean(mid**2)/np.mean(ref**2)
    print(f"{ncol} cols ({ncol*2/256*1e3:.1f} ms), {win*1e3:.0f} ms window: centre 4 ms {10*np.log10(e) if e>0 else -np.inf:6.1f} dB")
