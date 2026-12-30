import sonore as so, numpy as np
ms=so.ModulationSpectrum.from_blobs([so.ModulationBlob(2,0.5)],2.0,f_lo=100,f_hi=6400)
print(len(ms.w_f), ms.w_f.max(), ms.w_t.min(), ms.w_t.max(), ms.w_t[1]-ms.w_t[0])
for dur in (0.5,0.6,1,1.5,2,2.5,3,4,5,6,8,10,15,20,30):
  bad=[]
  for seed in (1,2,3):
    try: so.ModulationSpectrum.from_blobs([so.ModulationBlob(2,0.5)],dur,f_lo=100,f_hi=6400).to_envelopes(rng=seed)
    except ValueError as e: bad.append((seed,str(e)[:60]))
  print(dur,bad)
