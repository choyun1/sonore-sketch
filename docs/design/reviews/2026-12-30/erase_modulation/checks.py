import sys, numpy as np, sonore as so, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/sonore-sketch/src")
from sonore_sketch import sources, erase_modulation as em
FS=16000
src = sources.syllables(2.0, FS)
ms = so.ModulationSpectrum.octave(src, f_lo=100, f_hi=6400)
def broadband_env(s):
    x = s.mono().data[:,0]
    e = np.abs(x); k = np.ones(160)/160
    return np.convolve(e, k, "same")[::160]
e0 = broadband_env(src)
for name, kw in [("source", dict(carrier=src)), ("tones rng=1 (tab)", dict(carrier="tone", fs=FS, rng=1)),
                 ("noise rng=1 (tab)", dict(carrier=so.gaussian_noise(2.0, FS, rng=1), rng=1))]:
    out = ms.to_sound(**kw)
    e = broadband_env(out)[:len(e0)]
    print(f"unedited, {name}: broadband envelope corr with source {np.corrcoef(e0, e)[0,1]:.3f}")
# tones with the source's own modulation phase (lower-level API)
env = ms.to_envelopes(carrier=src)
out = env.to_sound(carrier="tone", fs=FS)
print(f"unedited, tones with source's modulation phase: corr {np.corrcoef(e0, broadband_env(out)[:len(e0)])[0,1]:.3f}")
# keep below 4 Hz on tones: random phase vs source phase, power reduction at 6-40 Hz
def band_power(m, rates=(6,40), dens=(0,4)):
    r=(np.abs(m.w_t)>=rates[0])&(np.abs(m.w_t)<=rates[1]); d=(m.w_f>=dens[0])&(m.w_f<=dens[1])
    return 10*np.log10(np.mean(10**(m.level[np.ix_(d,r)]/10)))
lp = ms.with_gain(lambda r,d:(np.abs(r)<=4).astype(float))
before = band_power(ms)
for name, out in [("tones rng=1", lp.to_sound(carrier="tone", fs=FS, rng=1)),
                  ("tones source phase", lp.to_envelopes(carrier=src).to_sound(carrier="tone", fs=FS))]:
    print(f"keep<4Hz {name}: {before - band_power(so.ModulationSpectrum.octave(out, f_lo=100, f_hi=6400)):.1f} dB less; env corr {np.corrcoef(e0, broadband_env(out)[:len(e0)])[0,1]:.3f}")
# tab mask gain vs the measured hard lowpass at the analysis grid
state = {"levels": em.EXAMPLE_LEVELS}
g = em.gain(state)
print("tab gain at 3.667, 4.0, 4.333 Hz (d=1):", [float(g(r,1.0)) for r in (3.667,4.0,4.333)])
print("EXAMPLE_LEVELS length", len(em.EXAMPLE_LEVELS))
