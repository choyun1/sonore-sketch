import sys, time, json
sys.path.insert(0,'tools'); sys.path.insert(0,'src')
from make_examples import starting_states
from sonore_sketch import erase_modulation
st = json.loads(json.dumps(starting_states()['erase_modulation']))
if len(sys.argv)>1: st['duration']=float(sys.argv[1])
t0=time.perf_counter(); marks=[]
for frac,text in erase_modulation.steps(st):
    marks.append((time.perf_counter()-t0, frac, text))
total=time.perf_counter()-t0
for m in marks: print(f"{m[0]:7.2f} s {m[1]:.3f} {m[2]}")
print("total", round(total,2))
