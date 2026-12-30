import numpy as np, sonore as so
src=open('/home/user/sonore-sketch/tools/measure_paint_grid.py').read().split('print(f"sonore')[0]
ns={};exec(src,ns)
FS=16000
def lvl(d,a,b,t0,t1):
    s=d[int(t0*FS):int(t1*FS)]; sp=np.abs(np.fft.rfft(s*np.hanning(len(s))))**2
    f=np.fft.rfftfreq(len(s),1/FS); band=(f>=100*2**a)&(f<100*2**b); return 10*np.log10(sp[band].mean())
for octave in (0,1,5):
  for carrier,f0 in (("tones",100),("harmonic",50),("harmonic",100),("noise",100)):
    g=np.zeros((72,256)); g[12*octave:12*octave+12,102:154]=-20
    s=so.ripple_sound(ns['pattern_from_grid'](g,2.0),2.0,FS,f_lo=100,f_hi=6400,carrier=carrier,f0=f0,rng=1).mono().data[:,0]
    a,b=octave+.25,octave+.75
    print(f"octave {octave} ({100*2**octave}-{100*2**(octave+1)} Hz) {carrier:9s} f0={f0}: depth {lvl(s,a,b,.85,1.15)-lvl(s,a,b,.25,.55):6.1f} dB")
