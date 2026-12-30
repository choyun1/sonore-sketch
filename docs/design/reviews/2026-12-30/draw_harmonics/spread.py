import json, numpy as np
from sonore_sketch import draw_harmonics as dh
shapes=json.load(open("/tmp/review_draw_harmonics/shapes.json"))
best=[]
for name,(f0,lv) in shapes.items():
  c={}
  for ph in dh.PHASES:
    x=dh.synthesize({"draw_harmonics":1,"sonore":"0.11.0","fs":16000,"duration":2.0,"seed":1,"f0":f0,"levels_db":lv,"phases":ph}).data[:,0]
    c[ph]=20*np.log10(np.abs(x).max())
  best.append((max(c.values())-min(c.values()),name,max(c,key=c.get),min(c,key=c.get)))
best.sort(); print(best[-4:])
