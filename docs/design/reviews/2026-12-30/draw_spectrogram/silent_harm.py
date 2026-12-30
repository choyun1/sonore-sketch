import numpy as np
from sonore_sketch import draw_spectrogram as ds
def st(grid, **c):
    s={"draw_spectrogram":1,"sonore":"0.11.0","duration":1.0,"fs":16000,"f_lo":100,"f_hi":6400,
       "rows_per_octave":12,"columns":256,"floor_db":-60,"carrier":"harmonic","f0":50,"seed":1,
       "levels":ds.encode_levels(grid)}
    s.update(c); return s
g=np.full((72,256),-np.inf); g[3,100:140]=0  # one row, ~124 Hz, 0 dB
for f0 in (50,100):
    try:
        snd=ds.synthesize(st(g,f0=f0)); print(f0,"ok rms",np.sqrt(np.mean(snd.data**2)))
    except Exception as e: print(f0, type(e).__name__, e)
