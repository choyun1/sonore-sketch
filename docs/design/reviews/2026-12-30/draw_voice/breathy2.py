import json, numpy as np, sonore as so
from sonore_sketch import draw_voice
ex = json.loads(open("/home/user/sonore-sketch/app/examples/draw_voice.json").read())["state"]
for share in (0.05, 0.25, 0.5):
    st = {**ex, "breathiness": [[0], [share]], "f0": [[0, 2.0], [130, 130]]}
    snd = draw_voice.synthesize(st)
    tr = so.f0_track(snd); t = np.asarray(tr.t); f0 = np.asarray(tr.f0).reshape(-1, len(t))[0]
    env = so.pitch_adaptive_envelope(snd, (t, f0)); ap = so.band_aperiodicity(snd, (t, f0))
    v = (f0 > 0) & (t > .1) & (t < 1.9)
    sh = ap.share[0]
    for fq in (500, 1500, 3000, 6000):
        k = np.argmin(abs(ap.f - fq)); print(f"share {share}: D4C share at {fq} Hz median {np.median(sh[k, v]):.4f}")
    print("  unweighted 0-8k:", np.median(ap.bands([0, 8000])[0, 0, v]).round(4),
          " power-weighted:", np.median(ap.bands([0, 8000], envelope=env)[0, 0, v]).round(5))
