import numpy as np, sonore as so
FS=16000
def peak_near(ms, rate, density, rate_span=3.0, density_span=0.6):
    rows = np.abs(ms.w_f - density) <= density_span
    columns = np.abs(ms.w_t - rate) <= rate_span
    box = ms.level[np.ix_(rows, columns)]
    i, j = np.unravel_index(np.argmax(box), box.shape)
    return ms.w_t[columns][j], ms.w_f[rows][i], box[i, j]
# a drawing with nothing near (4,0) or (8,1): one blob at (-16 Hz, 3 cyc/oct)
for d in (1.0,3.0):
  s=so.ModulationSpectrum.from_blobs([so.ModulationBlob(-16.0,3.0)],d,f_lo=100,f_hi=6400).to_sound(carrier="tone",fs=FS,rng=1)
  m=so.ModulationSpectrum.octave(s,f_lo=100,f_hi=6400)
  print(d,[tuple(round(float(x),2) for x in peak_near(m,r,dd)) for r,dd in ((4,0),(8,1))])
