# Data model: "A gap in a formant ... is two breakpoints at the edges of the gap with the value 0,
# so it stays where it was drawn (M4)". Test: gap drawn from 0.25 to 0.35 s, voiced breakpoints at 0.1 and 0.5 s.
import numpy as np, sonore as so
FS=16000; D=0.6
times=np.array([0.0,0.1,0.25,0.35,0.5,0.6]); values=np.array([1000,1000,0,0,1000,1000.])
x=so.harmonic_complex(D,FS,(times,values),harmonics=[1]).data[:,0]
silent=np.concatenate([[0],(np.abs(x)<1e-9).astype(int),[0]])
e=np.flatnonzero(np.diff(silent)); runs=list(zip(e[::2],e[1::2]))
s,t=max(runs,key=lambda r:r[1]-r[0])
print(f"drawn gap 0.250-0.350 s; silent stretch {s/FS:.4f}-{t/FS:.4f} s ({(t-s)/FS:.4f} s)")
# and what the tone's frequency is just before the gap (linear ramp 1000 -> 0 would pass through low Hz)
