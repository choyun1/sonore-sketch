import numpy as np, sonore as so
from sonore_sketch import erase_spectrogram as es
FS=16000
def lvl(x,flo,fhi,tlo,thi):
    d=x.data[int(tlo*FS):int(thi*FS),0]; s=np.abs(np.fft.rfft(d*np.hanning(d.size)))**2; f=np.fft.rfftfreq(d.size,1/FS)
    return 10*np.log10(max(s[(f>=flo)&(f<fhi)].mean(),1e-30))
def run(sound,cut,win):
    an=so.GaborFrame(win,win/4).analyze(sound)
    g=es.gains(cut,an.f,an.t,sound.duration,FS)
    return (an*g).to_sound()
fc=es.row_frequencies(FS)
tone=so.harmonic_complex(1.0,FS,100.0)
print("B: harmonic removal vs stroke width, 32 ms")
for half in (30,45,60,80):
    cut=np.zeros((256,256)); cut[(fc>=1000-half)&(fc<1000+half)]=60
    out=run(tone,cut,0.032)
    t=lvl(out,990,1010,.2,.8); n=(lvl(out,890,910,.2,.8)+lvl(out,1090,1110,.2,.8))/2
    print(f"  {1000-half}-{1000+half} Hz ({int(((fc>=1000-half)&(fc<1000+half)).sum())} rows): 10th harmonic {t-n:6.1f} dB vs neighbors")
print("F: 5 ms, 1-2 kHz removed for the WHOLE sound (no time edges)")
noise=so.gaussian_noise(2.0,FS,rng=1)
for win in (0.005,0.032):
    cut=np.zeros((256,256)); cut[(fc>=1000)&(fc<2000)]=60
    out=run(noise,cut,win)
    print(f"  {win*1e3:.0f} ms: 1.2-1.8 kHz {lvl(out,1200,1800,.5,1.5)-lvl(out,2500,3500,.5,1.5):6.1f} dB vs 2.5-3.5 kHz")
print("C: a moment removed (all frequencies), noise 2 s, gap centered at 1 s; level in middle of gap vs 0.2-0.6 s")
for gap in (0.010,0.020,0.040,0.080):
    for win in (0.005,0.032):
        cols=(np.arange(256)+.5)/256*2.0
        cut=np.zeros((256,256)); cut[:,np.abs(cols-1.0)<gap/2]=60
        ncol=int((np.abs(cols-1.0)<gap/2).sum())
        out=run(noise,cut,win)
        d=out.data[:,0]; mid=d[int((1-0.002)*FS):int((1+0.002)*FS)]; ref=d[int(.2*FS):int(.6*FS)]
        print(f"  gap {gap*1e3:3.0f} ms ({ncol} cols), {win*1e3:2.0f} ms window: centre 4 ms {10*np.log10(np.mean(mid**2)/np.mean(ref**2)):6.1f} dB")
