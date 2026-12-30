"""The Draw a voice tab's state, and the sound it describes.

A voice drawn as its source and its filter, separately, and put together by
``so.source_filter_synthesize`` (docs/design/tabs/draw_voice.md)::

    {"draw_voice": 1, "sonore": "0.11.0", "duration": 2.0, "fs": 16000,
     "f0": [[0, 0.9, 1.2, 2.0], [130, 115, 125, 95]],
     "breathiness": [[0, 2.0], [0.001, 0.001]],
     "filter": {"f": [50.0, ..., 8000.0], "moments": [0.2, 1.0, 1.8],
                "db": [[0.0, ..., -60.0], ...]},
     "seed": 1}

The source (S4) is the pitch, ``f0`` in Hz with 0 where it is unvoiced, and
the breathiness, the share of the power that is noise (0 to 1), the same at
every frequency. Both are ``[times, values]`` tracks, linear between
breakpoints, held before the first and after the last; between two
breakpoints at 0 the voice is unvoiced, and between a voiced one and one at
0 the voiced one's pitch is held (:func:`pitch`), so it never glides down to 0. The filter (S2, S3) is a curve of level in dB (``DB_RANGE``) at
each of its moments, at the frequencies ``f`` (saved, S11; the page draws
``N_POINTS`` of them equally spaced on the ERB scale), which sonore reads
linearly in time between moments and in dB between points.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from itertools import pairwise
from typing import Any

import numpy as np
import sonore as so
from sonore.views.aperiodicity import Aperiodicity

from . import quilt_sound
from .shared import Step, number

FORMAT = 1
MAX_DURATION = 30.0  # seconds, the whole app's limit (docs/design/app.md, D10)
F0_RANGE = (50.0, 500.0)  # Hz, the pitch line's axis (draw_voice.md, S4); 0 is unvoiced
DB_RANGE = (-60.0, 0.0)  # the filter's axis (draw_voice.md, S3)
N_POINTS = 48  # points per curve, as the page draws them (draw_voice.md, S3, V3)
F_RANGE = (50.0, 8000.0)  # Hz, the page's points from the first to the last
HOP = 0.005  # s, the synthesis grid (sonore's)
BREATHINESS_FROM = 3000.0  # Hz, D4C's first band's center, where its measured share starts
MAX_BREAKPOINTS = 2000
MAX_MOMENTS = 32
SOURCES = quilt_sound.SOURCES  # the sounds a voice can be taken from, the same list as Quilt a sound's (draw_voice.md, S6)


def erb_number(f: Any) -> np.ndarray:
    """Glasberg & Moore's ERB-number of ``f`` Hz, in the paper's printed form
    ``21.4 log10(1 + 0.00437 f)``.

    sonore's ``so.freq_to_erb`` uses the exact integral instead, about 0.3%
    lower (15.57 rather than 15.62 Cams at 1 kHz). This tab keeps the printed
    form because its filter points (``points``) are spaced on it: switching
    would move every point a little, so new files and the starting voice
    would no longer match the old ones (each saved file keeps its own
    points, so old files would still open). app/draw_voice/model.js has the
    same formula, since the page makes the points without calling Python."""
    return 21.4 * np.log10(1 + 0.00437 * np.asarray(f, dtype=float))


def erb_frequency(e: Any) -> np.ndarray:
    """The frequency in Hz of ERB-number ``e``."""
    return (10 ** (np.asarray(e, dtype=float) / 21.4) - 1) / 0.00437


def points() -> np.ndarray:
    """The page's ``N_POINTS`` frequencies, rounded as it saves them (app/draw_voice/model.js)."""
    return np.round(erb_frequency(np.linspace(erb_number(F_RANGE[0]), erb_number(F_RANGE[1]), N_POINTS)), 1)


def _track(state: Mapping[str, Any], name: str, low: float, high: float, zero: bool = False) -> None:
    value = state.get(name)
    if not (isinstance(value, (list, tuple)) and len(value) == 2 and all(isinstance(part, (list, tuple)) for part in value)):
        raise ValueError(f"{name!r} must be [times, values]")
    times, values = value
    if not 0 < len(times) == len(values) <= MAX_BREAKPOINTS or not all(map(number, [*times, *values])):
        raise ValueError(f"{name!r} must be two lists of the same length, 1 to {MAX_BREAKPOINTS} numbers")
    if any(b <= a for a, b in pairwise(times)):
        raise ValueError(f"{name!r}: times must increase")
    if not all(low <= v <= high or (zero and v == 0) for v in values):
        raise ValueError(f"{name!r} must stay from {low:g} to {high:g}{' (or 0, unvoiced)' if zero else ''}")


def check(state: Mapping[str, Any]) -> None:
    """Raise ``ValueError`` saying what is wrong with ``state``, if anything."""
    if state.get("draw_voice") != FORMAT:
        raise ValueError(f"not a Draw a voice state of format {FORMAT}: 'draw_voice' is {state.get('draw_voice')!r}")
    duration, fs = state.get("duration"), state.get("fs")
    if not number(duration) or not 0 < duration <= MAX_DURATION:
        raise ValueError(f"'duration' must be a number of seconds in (0, {MAX_DURATION:g}], not {duration!r}")
    if not number(fs) or fs <= 0:
        raise ValueError(f"'fs' must be a positive sampling rate, not {fs!r}")
    _track(state, "f0", *F0_RANGE, zero=True)
    _track(state, "breathiness", 0.0, 1.0)
    curves = state.get("filter")
    if not isinstance(curves, Mapping):
        raise ValueError("'filter' must hold 'f', 'moments', and 'db'")
    f, moments, db = curves.get("f"), curves.get("moments"), curves.get("db")
    if not (isinstance(f, (list, tuple)) and 2 <= len(f) <= 512 and all(map(number, f)) and f[0] > 0 and all(a < b for a, b in pairwise(f))):
        raise ValueError("the filter's 'f' must be 2 to 512 increasing frequencies above 0 Hz")
    if not (isinstance(moments, (list, tuple)) and 1 <= len(moments) <= MAX_MOMENTS and all(map(number, moments))):
        raise ValueError(f"the filter's 'moments' must be 1 to {MAX_MOMENTS} times")
    if any(b <= a for a, b in pairwise(moments)):
        raise ValueError("the filter's moments must increase")
    if not (isinstance(db, (list, tuple)) and len(db) == len(moments)):
        raise ValueError("the filter needs one curve in 'db' per moment")
    low, high = DB_RANGE
    for curve in db:
        if not (isinstance(curve, (list, tuple)) and len(curve) == len(f) and all(number(v) and low <= v <= high for v in curve)):
            raise ValueError(f"each of the filter's curves must be {len(f)} levels from {low:g} to {high:g} dB")
    seed = state.get("seed")
    if not (isinstance(seed, int) and not isinstance(seed, bool) and seed >= 0):
        raise ValueError(f"'seed' must be a whole number from 0 up, not {seed!r}")
    if "source" in state and state["source"] not in SOURCES:
        raise ValueError(f"'source' must be one of {SOURCES}, not {state['source']!r}")


def pitch(state: Mapping[str, Any], times: np.ndarray) -> np.ndarray:
    """The pitch at ``times``: the drawn line, 0 wherever it is unvoiced. A
    stretch between a voiced breakpoint and one at 0 holds the voiced one's
    pitch up to the other, so the pitch never glides down to 0. A time on a
    breakpoint at 0 is unvoiced, so an unvoiced run taken from a sound keeps
    its last window, and a run of one window is heard (issue #125)."""
    t, f0 = (np.asarray(part, dtype=float) for part in state["f0"])
    after = np.searchsorted(t, times, side="right")
    index = np.clip(after - 1, 0, len(t) - 1)
    before, after = f0[index], f0[np.clip(after, 0, len(t) - 1)]
    on_zero = (before == 0) & (t[index] == times)
    held = np.where(before == 0, after, np.where(after == 0, before, np.interp(times, t, f0)))
    return np.where(on_zero, 0.0, held)


def parts(state: Mapping[str, Any]) -> tuple[tuple[np.ndarray, np.ndarray], so.SpectralEnvelope, Aperiodicity]:
    """What ``so.source_filter_synthesize`` takes for ``state``: the pitch on
    the 5 ms grid, the filter as an envelope made by hand, and the
    breathiness as an aperiodicity made by hand, all noise where unvoiced."""
    check(state)
    duration, fs = float(state["duration"]), float(state["fs"])
    times = np.arange(0.0, duration + HOP / 2, HOP)
    f0 = pitch(state, times)
    curves = state["filter"]
    moments = np.asarray(curves["moments"], dtype=float)
    power = 10 ** (np.asarray(curves["db"], dtype=float).T / 10)  # (points, moments)
    if len(moments) == 1:  # held either side, as between two moments with the same curve
        moments, power = np.array([moments[0], moments[0] + 1.0]), np.repeat(power, 2, axis=1)
    envelope = so.SpectralEnvelope(power[None], moments, np.asarray(curves["f"], dtype=float), fs=fs)
    n_fft = int(2 ** np.ceil(np.log2(fs * 0.064)))  # 1024 at 16 kHz (draw_voice.md, V1)
    t, share = (np.asarray(part, dtype=float) for part in state["breathiness"])
    shares = np.where(f0 > 0, np.clip(np.interp(times, t, share), 0, 1), 1.0)
    ratio = np.repeat(np.sqrt(shares)[None, None, :], n_fft // 2 + 1, axis=1)
    return (times, f0), envelope, Aperiodicity(ratio, times, fs, "drawn")


def synthesize(state: Mapping[str, Any]) -> so.Sound:
    """The voice ``state`` describes, at RMS 1 (silent if it has no power)."""
    f0, envelope, aperiodicity = parts(state)
    sound = so.source_filter_synthesize(f0, envelope, aperiodicity, duration=float(state["duration"]), rng=int(state["seed"]))
    return sound.normalize() if sound.rms > 0 else sound


def recorded_pitch(pitch: Mapping[str, list], duration: float) -> tuple[np.ndarray, np.ndarray]:
    """A pitch tracked while recording (``t`` every 5 ms from 0, ``f0``), as
    ``(times, f0)`` covering ``duration``: cut there, or unvoiced past its end."""
    hop = 0.005  # f0_track's and F0TrackStream's
    times = np.arange(int(np.floor(duration / hop + 1e-9))) * hop  # as f0_track gives them
    f0 = np.zeros(times.size)
    known = np.asarray(pitch["f0"], dtype=float)[: times.size]
    f0[: known.size] = known
    return times, f0


def measure_steps(state: Mapping[str, Any], pitch: Mapping[str, list] | None = None) -> Iterator[Step]:
    """Measure the voice of ``state``'s source (draw_voice.md, S6), one step at a time
    (``shared.Step``), for the page to take its source or copy its filter.

    The source is made as on Quilt a sound, at the page's duration and rate
    (with its own section: ``draw_speech``, ``recording`` or ``drawing``).
    Returns the source and, every 5 ms (``t``): its pitch (``f0``, 0 where
    unvoiced; sonore's ``f0_track``), its noise share (``breathiness``: D4C's
    aperiodicity averaged from 3 kHz to Nyquist, unweighted; see below)
    and its filter (``db``: CheapTrick's envelope at the ``f`` points, the
    loudest voiced value at 0 dB, held at the axis's floor).

    ``pitch`` (``t`` and ``f0``), when given, is the recording's pitch tracked
    while it was recorded (``live.LivePitch``; streaming.md, L7): it is used
    instead of tracking the pitch again, cut or padded (unvoiced) to the
    sound's length."""
    check(state)
    if state.get("source") is None:
        raise ValueError("there is no source to take the voice from")
    yield 0.0, "Making the source"
    sound = quilt_sound.source(state, silent="there is no voice to take")
    if pitch is not None and state.get("source") == "file":
        times, f0 = recorded_pitch(pitch, sound.duration)
    else:
        yield 0.15, "Tracking the pitch"
        track = so.f0_track(sound)
        times = np.asarray(track.t, dtype=float)
        f0 = np.asarray(track.f0, dtype=float).reshape(-1, len(times))[0]
    contour = (times, f0)
    yield 0.6, "Measuring the filter"
    envelope = so.pitch_adaptive_envelope(sound, contour)
    yield 0.75, "Measuring the breathiness"
    # D4C measures the noise share only in bands centered every 3 kHz from 3 kHz
    # (one band at 16 kHz) and runs it down to -60 dB at 0 Hz. Weighting by the
    # envelope's power read that ramp below 1 kHz, where a vowel's power is, so a
    # voice drawn at 0.25 came back at 0.001 (issue #124). Averaging over the
    # bands D4C measures gives back 0.010 for 0.01 and 0.050 for 0.05; D4C reads
    # higher shares high, 0.25 as 0.40 (median of six voices,
    # tools/measure_breathiness_round_trip.py).
    share = so.band_aperiodicity(sound, contour).bands([BREATHINESS_FROM, sound.fs / 2])[0, 0]
    f = points()
    db = 10 * np.log10(np.maximum(envelope(times, f)[0], 1e-30)).T  # (windows, points)
    voiced = f0 > 0
    db -= db[voiced].max() if voiced.any() else db.max()
    voice = {
        "t": np.round(times, 4).tolist(),
        "f0": np.round(np.where(voiced, np.clip(f0, *F0_RANGE), 0.0), 1).tolist(),
        "breathiness": np.round(np.clip(share, 0, 1), 4).tolist(),
        "f": f.tolist(),
        "db": np.round(np.clip(db, *DB_RANGE), 1).tolist(),
    }
    yield 0.95, "Measured"
    return sound, voice
