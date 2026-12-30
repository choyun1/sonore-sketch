# C1 says sonore's SS=1 source "is the paper's G(f) R(f)". The paper takes each harmonic's
# amplitude AND phase from S(f) (Eq. 3: theta(1,k) = phi_k, "magnitude and angle").
# sonore uses |RGP(kF0)| with cosine phase. How different is the waveform from impulses through RGP?
import numpy as np, sonore as so
from scipy.signal import lfilter
from sonore.sources.klatt import _rgp
fs, f0, d = 16000, 100.0, 0.5
src = so.harmonic_complex(d, fs, ([0.0],[f0]), amplitudes=lambda _, f: _rgp(f, fs)).data[:,0]
src = np.diff(src, prepend=src[:1])
# impulses every 10 ms through Klatt's RGP, then the first difference
n = int(d*fs); imp = np.zeros(n); imp[::int(fs/f0)] = 1
c = -np.exp(-2*np.pi*100/fs); b = 2*np.exp(-np.pi*100/fs); a = 1-b-c
ref = lfilter([a],[1,-b,-c], imp); ref = np.diff(ref, prepend=ref[:1])
seg = slice(n//2, n//2 + 160)  # one period in the steady state
x, y = src[seg], ref[seg]
x, y = x/np.sqrt(np.mean(x**2)), y/np.sqrt(np.mean(y**2))
cross = [np.dot(np.roll(x,k),y)/len(x) for k in range(160)]
print("best normalized correlation over shifts (1 = same shape):", round(max(cross),3), " flipped:", round(-min(cross),3))
print("crest factor (peak/RMS): sonore", round(np.max(np.abs(x)),2), " impulses through RGP", round(np.max(np.abs(y)),2))
# magnitude check
X=np.abs(np.fft.rfft(src[n//2:n//2+1600])); Y=np.abs(np.fft.rfft(ref[n//2:n//2+1600])); fr=np.fft.rfftfreq(1600,1/fs)
for f in (100,1000,3000,6000):
    i=np.argmin(abs(fr-f)); print(f, "Hz: level difference sonore - impulse route (re 1 kHz) [dB]", round(20*np.log10(X[i]/Y[i])-20*np.log10(X[100]/Y[100]),2))
