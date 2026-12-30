import sys, numpy as np, sonore as so, warnings
sys.path.insert(0, "/home/user/sonore-sketch/src")
from sonore_sketch import sources, erase_modulation as em
warnings.simplefilter("ignore")
FS=16000; src=sources.syllables(3.0, FS)
ms=so.ModulationSpectrum.octave(src, f_lo=100, f_hi=6400)
ed=ms.with_gain(em.gain({"levels": em.EXAMPLE_LEVELS}))
def frac(phase):
    rebuilt = ed._mean + np.real(np.fft.ifft2(ed._magnitude*np.exp(1j*phase)))
    return np.mean(rebuilt < -1e-9*np.max(np.abs(rebuilt)))
a = ed._envelope_analysis("x")
print("first synthesis:", round(frac(ed.modulation_phase(src)),3))
s = ed.to_sound(carrier=src)
for i in range(5):
    sub = a.filterbank.analyze(s.data.shape and so.Sound(s.data[:int(round(a.n_samples*FS/a.fs))], FS))
    print(f"iteration {i+1}: clipped {frac(ed.modulation_phase(sub)):.3f}")
    s = ed.iterate(s)
