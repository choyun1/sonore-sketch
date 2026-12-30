"""The Draw harmonics tab's state, and the sound it describes.

A steady harmonic complex with a level for each harmonic, drawn as bars as
one would set a graphic equalizer, made by sonore's ``harmonic_complex``
(docs/design/tabs/draw_harmonics.md)::

    {"draw_harmonics": 1, "sonore": "0.11.0", "duration": 2.0, "fs": 16000,
     "f0": 100.0, "levels_db": [-12.0, -10.3, ..., null], "phases": "cosine", "seed": 1}

``levels_db`` holds one level per harmonic, from the first up, in dB from
``FLOOR_DB`` to 0, or ``None`` for a harmonic switched off. The levels
belong to the harmonic numbers, not to frequencies, so a new F0 moves the
whole shape with the pitch (H2). Harmonics at or above ``F_TOP`` (or the
Nyquist frequency) are left out. The phases are one of sonore's presets
(H6); "random" draws them from ``seed``.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
import sonore as so

from .shared import number

FORMAT = 1
MAX_DURATION = 30.0  # seconds, the whole app's limit (docs/design/app.md, D10)
MAX_HARMONICS = 64  # few enough to draw across on a phone (draw_harmonics.md, H3)
F0_RANGE = (50.0, 2000.0)  # Hz (draw_harmonics.md, H3)
FLOOR_DB = -60.0  # the bars' axis; below it a harmonic is off (draw_harmonics.md, H4)
F_TOP = 8000.0  # Hz: the page shows and makes sound up to here
PHASES = ("cosine", "sine", "alternating", "random", "schroeder+", "schroeder-")
RAMP_S = 0.01  # raised-cosine ramps at both ends, so the tone starts and stops without a click

# The page plays every other tab's sound scaled to a peak of -1 dBFS, which
# here would make the loudness jump with the phases: the same levels in
# cosine phase peak up to 16.4 dB higher than in Schroeder phase (equal
# levels, 64 harmonics; 13.5 dB with 30, draw_harmonics.md, Q4). So this
# tab's sound plays at one RMS instead. No sum of N harmonics is peakier than
# N equal ones in cosine phase, whose crest factor is sqrt(2N); at that RMS
# even that one peaks at -1 dBFS (draw_harmonics.md, Q5 and H6).
PLAYBACK_RMS_DB = -1.0 - 10 * np.log10(2 * MAX_HARMONICS)


def check(state: Mapping[str, Any]) -> None:
    """Raise ``ValueError`` saying what is wrong with ``state``, if anything."""
    if state.get("draw_harmonics") != FORMAT:
        raise ValueError(f"not a Draw harmonics state of format {FORMAT}: 'draw_harmonics' is {state.get('draw_harmonics')!r}")
    duration, fs = state.get("duration"), state.get("fs")
    if not number(duration) or not 0 < duration <= MAX_DURATION:
        raise ValueError(f"'duration' must be a number of seconds in (0, {MAX_DURATION:g}], not {duration!r}")
    if not number(fs) or fs <= 0:
        raise ValueError(f"'fs' must be a positive sampling rate, not {fs!r}")
    f0 = state.get("f0")
    low, high = F0_RANGE
    if not number(f0) or not low <= f0 <= high:
        raise ValueError(f"'f0' must be a number of Hz from {low:g} to {high:g}, not {f0!r}")
    levels = state.get("levels_db")
    if not (
        isinstance(levels, (list, tuple))
        and 1 <= len(levels) <= MAX_HARMONICS
        and all(level is None or (number(level) and FLOOR_DB <= level <= 0) for level in levels)
    ):
        raise ValueError(f"'levels_db' must be 1 to {MAX_HARMONICS} levels from {FLOOR_DB:g} to 0 dB, or null for off")
    if state.get("phases") not in PHASES:
        raise ValueError(f"'phases' must be one of {PHASES}, not {state.get('phases')!r}")
    seed = state.get("seed")
    if not (isinstance(seed, int) and not isinstance(seed, bool) and seed >= 0):
        raise ValueError(f"'seed' must be a whole number from 0 up, not {seed!r}")


def heard(state: Mapping[str, Any]) -> int:
    """How many of the harmonics, from the first, are below ``F_TOP`` and the Nyquist frequency."""
    top = min(F_TOP, float(state["fs"]) / 2)
    f0 = float(state["f0"])
    return sum(1 for n in range(1, len(state["levels_db"]) + 1) if n * f0 < top)


def synthesize(state: Mapping[str, Any]) -> so.Sound:
    """The sound ``state`` describes, its steady part at RMS 1 (silence if every harmonic is off)."""
    check(state)
    duration, fs = float(state["duration"]), float(state["fs"])
    count = heard(state)
    levels = state["levels_db"][:count]
    if not any(level is not None for level in levels):
        return so.Sound(np.zeros(max(1, round(duration * fs))), fs)
    # Every harmonic up to the last one heard is made, the ones off at amplitude
    # 0, so that switching one off leaves the others' phases as they were.
    amplitudes = np.array([0.0 if level is None else 10 ** (level / 20) for level in levels])
    sound = so.harmonic_complex(
        duration,
        fs,
        float(state["f0"]),
        harmonics=np.arange(1, count + 1),
        amplitudes=amplitudes,
        phases=state["phases"],
        rng=np.random.default_rng(int(state["seed"])),
    )
    # sonore's tone is at RMS 1; the ramps go on after, and the sound is not
    # brought back to RMS 1, so the page's one RMS is the steady tone's
    # (the peak bound in PLAYBACK_RMS_DB holds for it, not for a louder copy).
    ramp = min(RAMP_S, duration / 4)
    return sound.ramp(ramp) if ramp * fs >= 1 else sound
