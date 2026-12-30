import numpy as np, sys
from scipy.signal import stft, istft
sys.path.insert(0, "/tmp/review_bands")
FS = 16000
def g(f, width, floor_db):
    floor = 10 ** (floor_db / 20)
    d = np.abs(np.log2(np.maximum(f, 1e-3) / 1000)) - width / 2
    return floor + (1 - floor) * 0.5 * (1 + np.cos(np.pi * np.clip(d / (1/6), 0, 1)))
def profile(x):
    spec = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / FS)
    edges = 100 * 2 ** (np.arange(0, 73) / 12); c = np.sqrt(edges[:-1] * edges[1:])
    return c, np.array([spec[(f >= a) & (f < b)].sum() for a, b in zip(edges[:-1], edges[1:])])
rng = np.random.default_rng(0)
t = np.arange(3 * FS) / FS
signals = {"white noise": rng.standard_normal(3 * FS),
           "noise, 4 Hz full-wave-rectified-like envelope": rng.standard_normal(3 * FS) * np.abs(np.sin(2*np.pi*4*t))**2,
           "tone 200 Hz + tone 1 kHz": np.cos(2*np.pi*200*t) + np.cos(2*np.pi*1000*t)}
for name, x in signals.items():
    for win in (0.02, 0.08):
        n = int(win * FS)
        f, _, Z = stft(x, FS, window="hann", nperseg=n, noverlap=3*n//4)
        _, y = istft(Z * g(f, 2.0, -60)[:, None], FS, window="hann", nperseg=n, noverlap=3*n//4)
        c, px = profile(x); _, py = profile(y[:len(x)])
        i = np.argmin(np.abs(c - 200)); print(f"{name:48s} {1000*win:3.0f} ms: output/input at {c[i]:.0f} Hz {10*np.log10(py[i]/px[i]):6.1f} dB")
