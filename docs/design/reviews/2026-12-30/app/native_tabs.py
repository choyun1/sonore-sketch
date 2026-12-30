import json, time
from sonore_sketch import page
browser10 = {"draw_speech":1.0,"draw_spectrogram":1.4,"erase_spectrogram":2.7,"draw_modulation":1.8,"draw_path":2.0,"scatter_events":2.6}
for tab, b in browser10.items():
    state = json.load(open(f"/home/user/sonore-sketch/app/examples/{tab}.json"))["state"]
    state = dict(state, duration=10)
    try:
        page.handle({"tab": tab, "state": state})  # cold
        times = []
        for _ in range(2):
            t = time.perf_counter(); r = page.handle({"tab": tab, "state": state}); times.append(time.perf_counter() - t)
        print(f"{tab:20s} native handle 10 s: {min(times):.2f} s (synthesisSeconds {r.get('synthesisSeconds', r.get('synthesis_seconds'))}); browser synthesis (app.md D10) {b} s; ratio {b/min(times):.1f}")
    except Exception as e:
        print(tab, "error", e)
