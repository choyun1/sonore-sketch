"""Do Erase modulation's carriers keep the source's timing? (erase_modulation.md; #133)

The syllable train, 2 s at 16 kHz, with nothing erased, made on each
carrier at 0 and 5 iterations. Printed: the correlation between the
source's envelopes and the result's (a separate 1/4-octave cosine
filterbank, 100 to 6400 Hz, envelopes at 100 Hz, all bands together).

This runs the tab's own code and sonore; it is not an independent check.

    OMP_NUM_THREADS=1 python tools/measure_tones_timing.py
"""

import numpy as np
import sonore as so

from sonore_sketch import erase_modulation, shared

STATE = {
    "erase_modulation": 1, "duration": 2.0, "fs": 16000, "source": "syllables", "carrier": "source",
    "iterations": 0, "seed": 1, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
    "columns": erase_modulation.COLUMNS, "rows": erase_modulation.ROWS, "floor_db": erase_modulation.FLOOR_DB,
    "levels": erase_modulation.encode(np.zeros((erase_modulation.ROWS, erase_modulation.COLUMNS))),
}
BANK = so.cosine_filterbank(f_lo=100, f_hi=6400, spacing=1 / 4, scale="octave")


def envelopes(sound):
    return BANK.analyze(sound).envelopes(fs=100).data.mean(axis=2)


def main():
    source = envelopes(erase_modulation.source(STATE))
    print("carrier   iterations 0   iterations 5")
    for carrier in ("source", "tones", "noise"):
        row = []
        for iterations in (0, 5):
            sound = shared.finish(erase_modulation.steps({**STATE, "carrier": carrier, "iterations": iterations}))[0]
            made = envelopes(sound)
            n = min(len(source), len(made))
            row.append(np.corrcoef(source[:n].ravel(), made[:n].ravel())[0, 1])
        print(f"{carrier:8s}  {row[0]:12.3f}   {row[1]:12.3f}")


if __name__ == "__main__":
    main()
