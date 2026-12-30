import json, numpy as np
from scipy.signal import welch
from sonore_sketch import draw_voice
ex = json.loads(open("/home/user/sonore-sketch/app/examples/draw_voice.json").read())["state"]
F = np.array(ex["filter"]["f"])
for i, name in enumerate("aiu"):
    curve = ex["filter"]["db"][i]
    for share in (0.0, 1.0):
        st = {**ex, "duration": 2.0, "f0": [[0], [130]], "breathiness": [[0], [share]],
              "filter": {"f": F.tolist(), "moments": [1.0], "db": [curve]}}
        x = draw_voice.synthesize(st).data[:, 0]
        if share == 0:
            f, p = welch(x, 16000, nperseg=8192); at = np.arange(1, int(6000/130)+1)*130.0
            got = np.array([p[np.argmin(abs(f-a))] for a in at])
        else:
            f, p = welch(x, 16000, nperseg=512); m=(f>=100)&(f<=6000); at=f[m]; got=p[m]
        want = np.interp(draw_voice.erb_number(at), draw_voice.erb_number(F), curve)
        d = 10*np.log10(got) - want; d = np.abs(d - np.median(d))
        print(f"/{name}/ {'harm' if share==0 else 'noise'} median {np.median(d):.1f} max {d.max():.1f}")
