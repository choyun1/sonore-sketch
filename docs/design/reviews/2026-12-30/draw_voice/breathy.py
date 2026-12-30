import base64, json, numpy as np
from sonore_sketch import draw_voice
import sonore as so
F = draw_voice.points().tolist()
ex = json.loads(open("/home/user/sonore-sketch/app/examples/draw_voice.json").read())["state"]
def rec(sound):
    s = np.asarray(sound.data, float)[:, 0]
    pcm = np.round(s / np.abs(s).max() * 32000).astype("<i2")
    return {"name": "v.wav", "fs": int(sound.fs), "pcm16": base64.b64encode(pcm.tobytes()).decode()}
def measured(state):
    g = draw_voice.measure_steps(state)
    try:
        while True: next(g)
    except StopIteration as d: return d.value
for share in (0.001, 0.05, 0.25, 0.5):
    st = {**ex, "breathiness": [[0], [share]], "f0": [[0, 2.0], [130, 130]]}
    snd = draw_voice.synthesize(st)
    _, v = measured({**st, "source": "file", "recording": rec(snd)})
    b = np.array(v["breathiness"]); f0 = np.array(v["f0"]); t=np.array(v["t"])
    keep = (f0 > 0) & (t > 0.1) & (t < 1.9)
    print(f"drawn share {share}: taken share median {np.median(b[keep]):.4f}, 10-90% {np.percentile(b[keep],10):.4f}-{np.percentile(b[keep],90):.4f}")
