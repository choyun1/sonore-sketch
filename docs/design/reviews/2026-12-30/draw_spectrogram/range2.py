import numpy as np, sonore as so
src=open('/home/user/sonore-sketch/tools/measure_paint_grid.py').read().split('print(f"sonore')[0]
ns={};exec(src,ns)
FS=16000
def lvl(d,a,b,t0,t1):
    s=d[int(t0*FS):int(t1*FS)]; sp=np.abs(np.fft.rfft(s*np.hanning(len(s))))**2
    f=np.fft.rfftfreq(len(s),1/FS); band=(f>=100*2**a)&(f<100*2**b); return sp[band].mean()
for octave in (0,1,2):
  for carrier in ("tones","noise"):
    ins=[];outs=[];per=[]
    for seed in range(1,13):
      g=np.zeros((72,256)); g[12*octave:12*octave+12,102:154]=-20
      s=so.ripple_sound(ns['pattern_from_grid'](g,2.0),2.0,FS,f_lo=100,f_hi=6400,carrier=carrier,rng=seed).mono().data[:,0]
      a,b=octave+.25,octave+.75; i=lvl(s,a,b,.85,1.15); o=lvl(s,a,b,.25,.55); ins.append(i); outs.append(o); per.append(10*np.log10(i/o))
    print(f"octave {octave} {carrier}: per-seed depth min {min(per):.1f} max {max(per):.1f}; depth of power averaged over 12 seeds {10*np.log10(np.mean(ins)/np.mean(outs)):.2f} dB")
