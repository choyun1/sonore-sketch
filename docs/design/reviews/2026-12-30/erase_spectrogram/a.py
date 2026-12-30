import numpy as np, sonore as so
from sonore_sketch import erase_spectrogram as es
FS=16000
an = es.frame().analyze(so.gaussian_noise(1.0, FS, rng=1))
f = np.asarray(an.f); print("n bins", f.size, "spacing", f[1]-f[0])
for nrows in (1,2,3,4):
    cut=np.zeros((256,256)); cut[32:32+nrows]=60
    g=es.gains(cut,f,an.t,1.0,FS)[:,50]
    idx=np.where(g<1)[0]
    print(nrows,"rows removed (",es.row_frequencies(FS)[32],"Hz up): bins<1:",[(f[i],round(g[i],3)) for i in idx])
