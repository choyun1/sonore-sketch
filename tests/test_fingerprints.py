"""Every tab's sound stays what it was, unless a change means it not to.

Each case below is a tab state, mostly the tab's own example; its fingerprint
is the sound's length, its level in 16 equal stretches of time and its level
in 24 frequency bands, in dB. A change to sonore-sketch or a new sonore that
moves any of them by more than ``TOLERANCE_DB`` fails here, so a change in
what people hear is never silent (sonore's design philosophy, "Do not
silently change existing output"). When the change is meant, write the
fixture again and say why in the pull request:

    python tests/test_fingerprints.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

from sonore_sketch import draw_harmonics, draw_modulation, draw_room, draw_voice, erase_modulation, erase_spectrogram, page, draw_spectrogram, draw_speech

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "sound_fingerprints.json"
TOLERANCE_DB = 0.01
FS = 16000
DURATION = 1.0
N_STRETCHES = 16
BAND_EDGES_HZ = np.geomspace(50, FS / 2, 25)
FLOOR_POWER = 1e-20  # -200 dB: below it is roundoff, which differs between NumPy versions


def _speech_params() -> dict:
    """A few Klatt syllables, with aspiration so that the seeded noise is heard too."""
    times = [0.0, 0.05, 0.2, 0.25, 0.45, 0.5, 0.7, 0.75, DURATION]
    return {
        "F0": [[0, DURATION], [130, 90]],
        "AV": [times, [0, 60, 58, 0, 60, 58, 0, 60, 0]],
        "F1": [times, [300, 650, 650, 300, 450, 450, 300, 650, 300]],
        "F2": [times, [900, 1700, 1700, 900, 1100, 1100, 900, 1700, 900]],
        "AH": [[0, 0.4, 0.5, DURATION], [0, 0, 45, 0]],
    }


def _cases() -> dict[str, dict]:
    common = {"sonore": "0.11.0", "duration": DURATION, "fs": FS}
    painting = {
        "draw_spectrogram": draw_spectrogram.FORMAT, **common, "f_lo": 100, "f_hi": 6400, "rows_per_octave": 12, "columns": 256,
        "floor_db": -60, "f0": draw_spectrogram.EXAMPLE_F0, "seed": 1, "levels": draw_spectrogram.encode_levels(draw_spectrogram.example_levels()),
    }
    drawing = {
        "draw_modulation": draw_modulation.FORMAT, **common, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12, "carrier": "tones",
        "f0": 100, "iterations": 0, "rms_depth": 0.2, "seed": 1, "items": draw_modulation.EXAMPLE_ITEMS,
    }
    band = [{"points": [[0, 500], [DURATION, 1000]], "width": 1, "level": 0}]
    erased_band = np.zeros((erase_spectrogram.ROWS, erase_spectrogram.COLUMNS))
    erased_band[40:60, 64:192] = -erase_spectrogram.FLOOR_DB  # 1.25-1.9 kHz over the middle half
    filtering = {
        "erase_spectrogram": erase_spectrogram.FORMAT, **common, "source": "syllables", "rows": erase_spectrogram.ROWS, "columns": erase_spectrogram.COLUMNS,
        "floor_db": erase_spectrogram.FLOOR_DB, "window": erase_spectrogram.WINDOW_S, "levels": erase_spectrogram.encode(erased_band),
    }
    editing = {
        "erase_modulation": erase_modulation.FORMAT, **common, "source": "syllables", "carrier": "source", "iterations": 2, "seed": 1,
        "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12, "columns": erase_modulation.COLUMNS, "rows": erase_modulation.ROWS,
        "floor_db": erase_modulation.FLOOR_DB, "levels": erase_modulation.EXAMPLE_LEVELS,
    }
    f = draw_voice.points()
    e = draw_voice.erb_number(f)
    vowel = [np.round(np.clip(-40 + sum(40 * np.exp(-0.5 * (e - draw_voice.erb_number(p)) ** 2) for p in peaks), -60, 0), 1).tolist()
             for peaks in ((700, 1100, 2500), (300, 2300, 3000))]
    voice = {
        "draw_voice": draw_voice.FORMAT, **common, "f0": [[0, 0.4, 0.4001, 0.55, 0.5501, DURATION], [130, 110, 0, 0, 120, 95]],
        "breathiness": [[0, DURATION], [0.001, 0.3]], "filter": {"f": f.tolist(), "moments": [0.2, 0.8], "db": vowel}, "seed": 1,
    }
    return {
        "draw_speech": ("draw_speech", {"trackdraw": draw_speech.FORMAT, **common, "mode": "klatt", "seed": 3, "params": _speech_params()}),
        "draw_voice, unvoiced gap, breathier": ("draw_voice", voice),
        "draw_harmonics, random phases, one off": ("draw_harmonics", {
            "draw_harmonics": draw_harmonics.FORMAT, **common, "f0": 150.0, "levels_db": [0.0, -6.0, None, -20.0, -3.0, -40.0, -12.0, -60.0],
            "phases": "random", "seed": 2,
        }),
        "draw_spectrogram, tones": ("draw_spectrogram", {**painting, "carrier": "tones"}),
        "draw_spectrogram, harmonic": ("draw_spectrogram", {**painting, "carrier": "harmonic"}),
        "draw_spectrogram, noise": ("draw_spectrogram", {**painting, "carrier": "noise"}),
        "erase_spectrogram, syllables": ("erase_spectrogram", filtering),
        "draw_modulation, tones": ("draw_modulation", drawing),
        "draw_modulation, noise, B9, 2 iterations": ("draw_modulation", {**drawing, "carrier": "noise", "items": draw_modulation.B9_ITEMS, "iterations": 2}),
        "draw_modulation, harmonic": ("draw_modulation", {**drawing, "carrier": "harmonic", "f0": 100}),
        "draw_modulation, tones, band, 2 iterations": ("draw_modulation", {**drawing, "bands": band, "iterations": 2}),
        "draw_modulation, harmonic, band, 1 iteration": ("draw_modulation", {**drawing, "carrier": "harmonic", "bands": band, "iterations": 1}),
        "erase_modulation, source, 2 iterations": ("erase_modulation", editing),
        "erase_modulation, tones": ("erase_modulation", {**editing, "carrier": "tones", "iterations": 0}),
        "match_texture, syllables, 2 iterations": ("match_texture", {
            "match_texture": 1, **common, "source": "syllables", "keep": ["marginals", "modulation", "correlations"], "iterations": 2, "seed": 1,
        }),
        "draw_room, syllables, boomy room": ("draw_room", {
            "draw_room": 1, **common, "source": "syllables", "drr_db": 0.0, "seed": 1,
            "rt60": np.round(np.geomspace(2.0, 0.3, draw_room.N_POINTS), 3).tolist(),
        }),
    }


def fingerprint(samples: np.ndarray, fs: float) -> dict:
    """The sound's length, and its level in dB in each of ``N_STRETCHES``
    stretches of time and each band between ``BAND_EDGES_HZ``."""
    stretches = np.array_split(samples, N_STRETCHES)
    power = np.abs(np.fft.rfft(samples)) ** 2
    frequencies = np.fft.rfftfreq(samples.size, 1 / fs)
    bands = [power[(frequencies >= lo) & (frequencies < hi)].mean() for lo, hi in zip(BAND_EDGES_HZ, BAND_EDGES_HZ[1:])]
    return {
        "n_samples": int(samples.size),
        "stretch_db": [round(float(10 * np.log10(np.mean(part**2) + FLOOR_POWER)), 4) for part in stretches],
        "band_db": [round(float(10 * np.log10(level + FLOOR_POWER)), 4) for level in bands],
    }


def _sound_of(tab: str, state: dict) -> dict:
    sound = page.TABS[tab](state)
    return fingerprint(sound.mono().data[:, 0], sound.fs)


def _write_fixture() -> None:
    prints = {name: _sound_of(tab, state) for name, (tab, state) in _cases().items()}
    FIXTURE.write_text(json.dumps(prints, indent=1) + "\n")
    print(f"wrote {len(prints)} fingerprints to {FIXTURE.relative_to(ROOT)}")


@pytest.mark.parametrize("name", list(_cases()))
def test_the_sound_is_what_it_was(name):
    expected = json.loads(FIXTURE.read_text())[name]
    tab, state = _cases()[name]
    found = _sound_of(tab, state)
    assert found["n_samples"] == expected["n_samples"]
    np.testing.assert_allclose(found["stretch_db"], expected["stretch_db"], atol=TOLERANCE_DB, err_msg=f"{name}: level over time")
    np.testing.assert_allclose(found["band_db"], expected["band_db"], atol=TOLERANCE_DB, err_msg=f"{name}: level per band")


def test_every_case_has_a_fingerprint():
    assert sorted(json.loads(FIXTURE.read_text())) == sorted(_cases())


if __name__ == "__main__":
    sys.exit(_write_fixture())
