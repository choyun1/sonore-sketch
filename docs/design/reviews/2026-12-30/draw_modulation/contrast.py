import numpy as np, sonore as so
FS=16000
B=[so.ModulationBlob(4.0,0.0),so.ModulationBlob(8.0,1.0,level=-3.0)]
drawn=so.ModulationSpectrum.from_blobs(B,3.0,f_lo=100,f_hi=6400)
near=(np.abs(drawn.w_t)<=32)[None,:]&(drawn.w_f<=4)[:,None]
inside=near&(drawn.level>=drawn.level[near].max()-6)
outside=near&(drawn.level<=drawn.level[near].max()-30)
nz=(drawn.w_t!=0)[None,:]
carriers={"tones":dict(carrier="tone",fs=FS),"noise":dict(carrier=so.gaussian_noise(3.0,FS,rng=1)),
 "harmonic":dict(carrier=so.harmonic_complex(3.0,FS,100.0))}
for name,opt in carriers.items():
  for seed in (1,2,3):
    s=drawn.to_sound(rng=seed,**opt)
    m=so.ModulationSpectrum.octave(s,f_lo=100,f_hi=6400)
    p=10**(m.level/10)
    c=lambda o: 10*np.log10(p[inside].mean()/p[o].mean())
    share=p[outside&~nz].sum()/p[outside].sum()
    print(name,seed,"with rate0 %.1f"%c(outside),"without %.1f"%c(outside&nz),"rate0 share of outside power %.2f"%share)
