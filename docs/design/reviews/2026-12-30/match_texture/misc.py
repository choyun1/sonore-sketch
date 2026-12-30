import numpy as np, sonore as so
so.set_fft_workers(1)
from sonore.texture.stats import PAPER_CLASSES, TextureStats
from sonore.texture.synth import synthesize
from sonore_sketch import scatter_events
state = {"scatter_events": 1, "duration": 2.0, "fs": 16000, "event": "impact", "decay": 0.004,
         "cutoff": 6000, "rate": 300, "regularity": 1, "level_sd": 8, "pitch_sd": 0, "seed": 1}
target = TextureStats.measure(scatter_events.synthesize(state))
print("count", target.count())
curve = []
synthesize(target, duration=2.0, max_iter=5, stop_db=np.inf, rng=0, callback=lambda i, x, s: curve.append(np.mean([s[c] for c in PAPER_CLASSES])))
print("rain (measure script) avg SNR after 1..5:", [round(c, 1) for c in curve])
print("bands with center above 8 kHz:", [round(f) for f in target.model.filterbank.cfs if f > 8000] if hasattr(target.model.filterbank, "cfs") else "n/a")
print("channel mask (loud within 30 dB):", int(target.channel_mask().sum()), "of", len(target.channel_mask()))
