"""Does Take the source give back a drawn breathiness? (draw_voice.md, S6; issue #124)

A vowel (peaks at 700 and 1200 Hz on a -40 dB floor, as in
tests/test_draw_voice.py) is drawn with a flat noise share (0.01, 0.05, 0.25, 0.5) at F0 100,
150 and 220 Hz, 1 s at 16 kHz, seeds 1 and 2, and measured back as
``draw_voice.measure_steps`` does: sonore's D4C aperiodicity averaged over
the bands D4C measures (3 kHz to Nyquist, one band at 16 kHz), median over
the voiced 5 ms windows. The F0 track calls more windows unvoiced as
the share grows, so the share of windows found voiced is printed too. Printed for each share: the median over the six
voices, and the lowest and highest. The old reading (weighted by the
envelope's power, over all frequencies) is printed beside it.

This runs sonore and the tab's own synthesis; it is not an independent check.

    OMP_NUM_THREADS=1 python tools/measure_breathiness_round_trip.py
"""

import numpy as np
import sonore as so

from sonore_sketch import draw_voice

F = draw_voice.points().tolist()


def bumps(*peaks):
    e = draw_voice.erb_number(np.array(F))
    level = -40 + sum(40 * np.exp(-0.5 * (e - draw_voice.erb_number(p)) ** 2) for p in peaks)
    return np.round(np.clip(level, -60, 0), 1).tolist()


STATE = {
    "draw_voice": 1, "duration": 1.0, "fs": 16000,
    "filter": {"f": F, "moments": [0.5], "db": [bumps(700, 1200)]}, "seed": 1,
}


def measured(share, f0, seed):
    sound = draw_voice.synthesize({**STATE, "seed": seed, "f0": [[0, 1.0], [f0, f0]], "breathiness": [[0], [share]]})
    track = so.f0_track(sound)
    times = np.asarray(track.t, dtype=float)
    pitch = np.asarray(track.f0, dtype=float).reshape(-1, len(times))[0]
    voiced = pitch > 0
    aperiodicity = so.band_aperiodicity(sound, (times, pitch))
    envelope = so.pitch_adaptive_envelope(sound, (times, pitch))
    new = aperiodicity.bands([draw_voice.BREATHINESS_FROM, sound.fs / 2])[0, 0]
    old = aperiodicity.bands([0.0, sound.fs / 2], envelope=envelope)[0, 0]
    if not voiced.any():
        return np.nan, np.nan, 0.0
    return float(np.median(new[voiced])), float(np.median(old[voiced])), float(voiced.mean())


def main():
    print("drawn   now: median (lowest-highest)    before: median   voiced")
    for share in (0.01, 0.05, 0.25, 0.5):
        pairs = [measured(share, f0, seed) for f0 in (100, 150, 220) for seed in (1, 2)]
        new, old, voiced = np.array(pairs).T
        print(
            f"{share:5.2f}   {np.nanmedian(new):.3f} ({np.nanmin(new):.3f}-{np.nanmax(new):.3f})"
            f"          {np.nanmedian(old):.4f}   {np.mean(voiced):.2f}"
        )


if __name__ == "__main__":
    main()
