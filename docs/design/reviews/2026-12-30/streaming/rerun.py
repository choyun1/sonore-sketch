import sys, time, json
sys.path.insert(0,'tools'); sys.path.insert(0,'src')
import sonore; print(sonore.__version__, sonore.__file__, flush=True)
from make_examples import starting_states
from sonore_sketch.page import handle
import sonore_sketch; print(sonore_sketch.__file__)
st=starting_states()
for tab in sys.argv[1:]:
    for d in [float(x) for x in __import__("os").environ.get("D","0,30").split(",")]:
        cells=[]
        for _ in range(int(__import__("os").environ.get("R","3"))):
            req={"tab":tab,"state":json.loads(json.dumps(st[tab]))}
            if d>0: req["state"]["duration"]=d
            t=time.perf_counter(); r=handle(req); cells.append(f"{r['synthesis_s']:.2f}/{time.perf_counter()-t:.2f}")
        print(tab, (d or None) or st[tab].get('duration'), cells, flush=True)
