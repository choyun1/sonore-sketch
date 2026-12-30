import base64, zlib, json, numpy as np, runpy, sys, io, contextlib
# reuse the measure script's functions without its prints
src=open('/home/user/sonore-sketch/tools/measure_paint_grid.py').read().split('print(f"sonore')[0]
ns={}; exec(src, ns)
def std(g):
    q=np.clip(np.round(-g),0,60).astype(np.uint8)
    return base64.b64encode(zlib.compress(q.tobytes(),9)).decode()
out={"typical":std(ns['typical_painting']()),"worst":std(np.random.default_rng(0).uniform(-60,0,(72,256)))}
json.dump(out,open('levels.json','w'))
print({k:len(v) for k,v in out.items()})
