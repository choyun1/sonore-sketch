import numpy as np, sonore as so
from sonore_sketch import draw_modulation as dm
drawn=so.ModulationSpectrum.from_blobs([so.ModulationBlob(4.0,0.0),so.ModulationBlob(8.0,1.0,level=-3.0)],3.0,f_lo=100,f_hi=6400)
near=(np.abs(drawn.w_t)<=32)&(np.abs(drawn.w_t)>=1)[None,:]&(drawn.w_f<=4)[:,None]
inside=near&(drawn.level>=drawn.level[near].max()-6)
outside=near&(drawn.level<=drawn.level[near].max()-30)&(np.abs(drawn.w_t)>=1)[None,:]
for carrier,f0 in (("tones",100),("noise",100),("harmonic",100),("harmonic",150),("harmonic",200)):
  st={"draw_modulation":1,"duration":3.0,"fs":16000,"f_lo":100,"f_hi":6400,"bands_per_octave":12,"carrier":carrier,"f0":f0,"iterations":0,"rms_depth":0.2,"seed":1,"items":dm.B9_ITEMS}
  s=dm.synthesize(st)
  m=so.ModulationSpectrum.octave(s,f_lo=100,f_hi=6400); p=10**(m.level/10)
  print(carrier,f0,"%.1f dB"%(10*np.log10(p[inside].mean()/p[outside].mean())))
