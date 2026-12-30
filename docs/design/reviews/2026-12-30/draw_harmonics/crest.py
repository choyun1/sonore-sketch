import json, numpy as np
from sonore_sketch import draw_harmonics as dh
shapes=json.load(open("/tmp/review_draw_harmonics/shapes.json"))
rows=[]
for name,(f0,lv) in shapes.items():
  for ph in dh.PHASES:
    s=dh.synthesize({"draw_harmonics":1,"sonore":"0.11.0","fs":16000,"duration":2.0,"seed":1,"f0":f0,"levels_db":lv,"phases":ph})
    x=s.data[:,0]; crest=20*np.log10(np.abs(x).max())  # steady RMS is 1
    rows.append((crest,name,ph))
rows.sort()
c=np.array([r[0] for r in rows])
print("n",len(c),"min",rows[0],"max",rows[-1],"median",np.median(c))
for t in (-17,-18,-19,-20):
  print(f"target {t} dBFS: clamped in {np.sum(t+c>-1)} of {len(c)}; worst shortfall {max(0,(t+c).max()+1):.1f} dB")
for r in rows:
  if r[2]=="cosine" and "x40" in r[1] or r[1].startswith("schwa"): print(r)
print("clamped at -17:", [(n,p,round(cr,1)) for cr,n,p in rows if cr>16])
