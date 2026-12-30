"""How much do Erase modulation's iterations clip with nothing erased? (issue #132)

The syllable train, 2 s at 16 kHz, analyzed as the tab does, with no
erasure: the first synthesis (the source's own phase) and the envelopes one
iteration would rebuild (the phase of that synthesis). Printed: the share
of rebuilt envelope values below zero, which is what sonore's warning
counts, and the share below -0.1% and -1% of the largest value.

It reads two private fields of sonore's ModulationSpectrum (``_mean``,
``_magnitude``) to see the values before sonore clips them; the tab itself
does not. This runs sonore and the tab's code; it is not an independent check.

    OMP_NUM_THREADS=1 python tools/measure_unedited_clipping.py
"""

import numpy as np

from sonore_sketch import erase_modulation

STATE = {
    "erase_modulation": 1, "duration": 2.0, "fs": 16000, "source": "syllables", "carrier": "source",
    "iterations": 1, "seed": 1, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
    "columns": erase_modulation.COLUMNS, "rows": erase_modulation.ROWS, "floor_db": erase_modulation.FLOOR_DB,
    "levels": erase_modulation.encode(np.zeros((erase_modulation.ROWS, erase_modulation.COLUMNS))),
}


def shares(edited, phase):
    rebuilt = edited._mean + np.real(np.fft.ifft2(edited._magnitude * np.exp(1j * phase)))
    peak = np.max(np.abs(rebuilt))
    return [float(np.mean(rebuilt < -threshold * peak)) for threshold in (1e-9, 1e-3, 1e-2)]


def main():
    original = erase_modulation.source(STATE)
    edited = erase_modulation.analyze(original, STATE).with_gain(erase_modulation.gain(STATE))
    first = edited.to_sound(carrier=original)
    print("                   below 0   below -0.1%   below -1% of the peak")
    for name, sound in (("first synthesis", original), ("one iteration", first)):
        below = shares(edited, edited.modulation_phase(sound))
        print(f"{name:17s}  {below[0]:7.1%}   {below[1]:9.1%}   {below[2]:9.1%}")


if __name__ == "__main__":
    main()
