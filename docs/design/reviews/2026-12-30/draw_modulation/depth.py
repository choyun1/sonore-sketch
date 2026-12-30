import re, sonore as so
B9=[so.ModulationBlob(4.0,0.0),so.ModulationBlob(8.0,1.0,level=-3.0)]
EX=[so.ModulationBlob(2.0,0.5)]
for name,blobs in (("B9",B9),("example",EX),("three",[*B9,so.ModulationBlob(-6.0,2.0)])):
  for dur in (2.0,3.0):
    for seed in (1,2,3):
      out=[]
      for depth in (0.95,0.5,0.3,0.27):
        try:
          so.ModulationSpectrum.from_blobs(blobs,dur,f_lo=100,f_hi=6400,rms_depth=depth).to_sound(carrier="tone",fs=16000,rng=seed)
          out.append(f"{depth}:fits")
        except ValueError as e:
          out.append(f"{depth}:{re.search(r'at most ([0-9.]+)',str(e)).group(1)}")
      print(name,dur,seed," ".join(out))
