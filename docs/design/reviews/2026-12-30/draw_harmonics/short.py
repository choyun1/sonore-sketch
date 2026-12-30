import warnings, numpy as np
from sonore_sketch import draw_harmonics as dh
base={"draw_harmonics":1,"sonore":"0.11.0","fs":16000,"seed":1}
worst=(-99,None)
for f0 in [50.0,51.3,55.0,62.5,80.0,100.0]:
  for d in np.round(np.arange(0.05,0.2,0.0005),4):
    for ph in ["cosine","random","sine"]:
      for seed in ([1,2,3] if ph=="random" else [1]):
        s=dh.synthesize({**base,"f0":f0,"duration":float(d),"levels_db":[0.0]*64,"phases":ph,"seed":seed})
        pk=dh.PLAYBACK_RMS_DB+20*np.log10(np.abs(s.data).max())
        if pk>worst[0]: worst=(pk,(f0,d,ph,seed))
        if pk>-1+1e-9 and ph!="cosine": print("over",f0,d,ph,seed,round(pk,2))
print("worst",worst)
for f0,d in [(50.0,0.0599),(50.0,0.0795),(50.0,0.0995),(50.0,0.05),(50.0,2.0),(50.0,2.019)]:
  s=dh.synthesize({**base,"f0":f0,"duration":d,"levels_db":[0.0]*64,"phases":"cosine"})
  print(f0,d,"played peak dBFS",round(dh.PLAYBACK_RMS_DB+20*np.log10(np.abs(s.data).max()),2))
