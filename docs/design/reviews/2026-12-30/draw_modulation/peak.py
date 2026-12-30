import numpy as np
from sonore_sketch import draw_modulation as dm
for carrier in ("tones","harmonic","noise"):
  for items,name in ((dm.EXAMPLE_ITEMS,"example"),(dm.B9_ITEMS,"B9")):
    st={"draw_modulation":1,"duration":3.0,"fs":16000,"f_lo":100,"f_hi":6400,"bands_per_octave":12,"carrier":carrier,"f0":100,"iterations":0,"rms_depth":0.2,"seed":1,"items":items,"bands":[{"points":[[0,500]],"width":2,"level":0}]}
    m=dm.measured(dm.synthesize(st),st)
    rs=(np.abs(m.w_t)<=64)&(m.w_t!=0); ds=m.w_f<=6+1e-9
    L=m.level[np.ix_(ds,rs)]; r=m.w_t[rs]
    i,j=np.unravel_index(np.argmax(L),L.shape)
    vis=np.abs(r)>=1
    print(carrier,name,"peak at rate %.2f dens %.2f"%(r[j],m.w_f[ds][i]),"; best visible cell is %.1f dB below it"%(L.max()-L[:,vis].max()))
