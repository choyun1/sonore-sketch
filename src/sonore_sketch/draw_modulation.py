"""The Draw modulation tab's state, and the sound it describes.

A drawing is a list of Gaussian blobs on a modulation spectrum, rate [Hz,
signed] by density [cycles/octave] (docs/design/tabs/draw_modulation.md)::

    {"draw_modulation": 1, "sonore": "0.11.0", "duration": 3.0, "fs": 16000,
     "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
     "carrier": "tones", "f0": 100, "iterations": 0, "rms_depth": 0.2, "seed": 1,
     "items": [{"rate": 4, "density": 0, "rate_width": 0.5,
                "density_width": 0.25, "level": 0}, ...],
     "bands": [{"points": [[0, 500], [3, 500]], "width": 1, "level": 0}, ...]}

Each item is a ``so.ModulationBlob``; the sound is
``so.ModulationSpectrum.from_blobs(...).to_sound(...)``, RMS 1. The seed
draws the modulation phase (and the noise carrier), so a drawing always
gives the same samples. The harmonic carrier is a harmonic complex on
``f0`` whose band-by-band fine structure carries the drawn envelopes, as
``to_sound`` does for a recording but with the modulation phase drawn from
the seed.

``bands`` (optional, docs/design/tabs/bands.md) confine the sound to drawn
regions of the spectrogram: each is a center-frequency track, a width in
octaves and a level, applied last as a time-varying filter on a 20 ms STFT
(``so.Mask``). With no bands the sound is the whole range, as before.
With bands, ``iterations`` go back and forth between the two: impose the
blobs on the sound inside the bands, put the bands on again, and repeat,
so each constrains the other (``_toward_blobs``; tools/measure_loop.py).
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from typing import Any

import numpy as np
import sonore as so

from . import shared
from .shared import number

FORMAT = 1
MAX_DURATION = 30.0  # seconds, the whole app's limit (docs/design/app.md, D10)
CARRIERS = ("tones", "harmonic", "noise")  # draw_modulation.md, B3, and Cho's harmonic complex
MAX_BLOBS = 8  # few enough to place and tell apart by hand on the plane (draw_modulation.md, B2)
BLOB_LEVELS = (-40.0, 0.0)  # dB, as the page's Level field allows
MAX_ITERATIONS = 10  # each iteration adds an analysis and a synthesis, so the wait grows with it (draw_modulation.md, B4)
ITEM_KEYS = ("rate", "density", "rate_width", "density_width", "level")
MAX_BANDS = 5  # bands.md
BAND_WIDTHS = (1 / 6, 4.0)  # octaves, one width per band; a band whose width should change is split in two (bands.md, K3)
BAND_LEVELS = (-40.0, 0.0)  # dB, one level per band, since formants differ in strength (bands.md, K4)
BAND_SKIRT = 1 / 6  # octaves of raised-cosine edge on each side (bands.md, K2)
BAND_FLOOR_DB = -60.0  # what lies outside every band (bands.md, K2)
BAND_WINDOW_S = 0.02  # the STFT the bands are applied on (bands.md, K1)


def check(state: Mapping[str, Any]) -> None:
    """Raise ``ValueError`` saying what is wrong with ``state``, if anything."""
    if state.get("draw_modulation") != FORMAT:
        raise ValueError(f"not a Draw modulation state of format {FORMAT}: 'draw_modulation' is {state.get('draw_modulation')!r}")
    duration, fs = state.get("duration"), state.get("fs")
    if not number(duration) or not 0 < duration <= MAX_DURATION:
        raise ValueError(f"'duration' must be a number of seconds in (0, {MAX_DURATION:g}], not {duration!r}")
    if not number(fs) or fs <= 0:
        raise ValueError(f"'fs' must be a positive sampling rate, not {fs!r}")
    f_lo, f_hi = state.get("f_lo"), state.get("f_hi")
    if not (number(f_lo) and number(f_hi) and 0 < f_lo < f_hi < fs / 2):
        raise ValueError(f"the frequency range must have 0 < f_lo < f_hi < fs/2 = {fs / 2:g} Hz, not {f_lo!r}-{f_hi!r}")
    if not (isinstance(state.get("bands_per_octave"), int) and state["bands_per_octave"] >= 1):
        raise ValueError("'bands_per_octave' must be a whole number of at least 1")
    if state.get("carrier", "tones") not in CARRIERS:
        raise ValueError(f"'carrier' must be one of {CARRIERS}, not {state.get('carrier')!r}")
    f0 = state.get("f0", 100)
    if state.get("carrier") == "harmonic" and not (number(f0) and 20 <= f0 <= f_hi):
        raise ValueError(f"'f0' must be a frequency from 20 Hz up to f_hi for the harmonic carrier, not {f0!r}")
    iterations = state.get("iterations", 0)
    if not (isinstance(iterations, int) and 0 <= iterations <= MAX_ITERATIONS):
        raise ValueError(f"'iterations' must be a whole number from 0 to {MAX_ITERATIONS}, not {iterations!r}")
    depth = state.get("rms_depth", 0.2)
    if not (number(depth) and 0 < depth <= 1):
        raise ValueError(f"'rms_depth' must be a number in (0, 1], not {depth!r}")
    items = state.get("items")
    if not isinstance(items, list) or len(items) > MAX_BLOBS:
        raise ValueError(f"'items' must be a list of at most {MAX_BLOBS} blobs")
    for i, item in enumerate(items):
        if not isinstance(item, Mapping) or not all(number(item.get(key)) for key in ITEM_KEYS):
            raise ValueError(f"blob {i + 1} must give a number for each of {', '.join(ITEM_KEYS)}")
        if item["rate"] == 0 or item["rate_width"] <= 0 or item["density_width"] <= 0:
            raise ValueError(f"blob {i + 1} needs a nonzero rate and positive widths")
        if not BLOB_LEVELS[0] <= item["level"] <= BLOB_LEVELS[1]:
            raise ValueError(f"blob {i + 1}'s level must be from {BLOB_LEVELS[0]:g} to {BLOB_LEVELS[1]:g} dB, not {item['level']!r}")
    bands = state.get("bands", [])
    if not isinstance(bands, list) or len(bands) > MAX_BANDS:
        raise ValueError(f"'bands' must be a list of at most {MAX_BANDS} bands")
    for i, band in enumerate(bands):
        _check_band(band, i, duration, f_lo, f_hi)


def _check_band(band: Any, index: int, duration: float, f_lo: float, f_hi: float) -> None:
    name = f"band {index + 1}"
    if not isinstance(band, Mapping):
        raise ValueError(f"{name} must be an object with points, width, and level")
    width, level = band.get("width"), band.get("level", 0)
    if not (number(width) and BAND_WIDTHS[0] - 1e-9 <= width <= BAND_WIDTHS[1]):
        raise ValueError(f"{name}'s width must be from 1/6 to {BAND_WIDTHS[1]:g} octaves, not {width!r}")
    if not (number(level) and BAND_LEVELS[0] <= level <= BAND_LEVELS[1]):
        raise ValueError(f"{name}'s level must be from {BAND_LEVELS[0]:g} to {BAND_LEVELS[1]:g} dB, not {level!r}")
    points = band.get("points")
    if not (
        isinstance(points, list)
        and points
        and all(isinstance(point, (list, tuple)) and len(point) == 2 and all(number(value) for value in point) for point in points)
    ):
        raise ValueError(f"{name} needs a list of [time, Hz] points")
    times = [point[0] for point in points]
    if any(later <= earlier for earlier, later in zip(times, times[1:])) or times[0] < 0 or times[-1] > duration + 1e-9:
        raise ValueError(f"{name}'s times must increase, within 0 to {duration:g} s")
    if any(not f_lo <= point[1] <= f_hi for point in points):
        raise ValueError(f"{name}'s center must stay within {f_lo:g}-{f_hi:g} Hz")


def band_centers(points: list, t: np.ndarray) -> np.ndarray:
    """A band's center [Hz] at times ``t``: its points interpolated in log
    frequency, held past the first and the last."""
    times = np.array([point[0] for point in points], float)
    centers = np.array([point[1] for point in points], float)
    return 2 ** np.interp(t, times, np.log2(centers))


def band_gain(bands: list, freqs: np.ndarray, t: np.ndarray, bin_hz: float = 0.0) -> np.ndarray:
    """Amplitude gain of ``bands`` at times ``t`` and frequencies ``freqs``,
    shape ``(len(t), len(freqs))``: 1 times a band's level within half its
    width of its center, a raised-cosine skirt of ``BAND_SKIRT`` octaves,
    ``BAND_FLOOR_DB`` outside, and the largest over the bands (bands.md, K2, K5).

    With ``bin_hz``, the spacing of the frequencies the gain is applied on,
    a band's flat top reaches at least ``bin_hz / 2`` either side of its
    center, so it holds a bin wherever it is. Without that, a 1/6-octave
    band at 125 Hz fell between the STFT's 50 Hz bins and every bin got the
    floor, leaving 9% of the sound's power in the band (issue #140)."""
    floor = 10 ** (BAND_FLOOR_DB / 20)
    octaves = np.log2(np.maximum(np.asarray(freqs, float), 1e-3))[None, :]
    gain = np.full((len(t), octaves.shape[1]), floor)
    for band in bands:
        centers = band_centers(band["points"], np.asarray(t, float))[:, None]
        half = np.maximum(band["width"] / 2, np.log2(1 + bin_hz / 2 / centers))
        edge = np.clip((np.abs(octaves - np.log2(centers)) - half) / BAND_SKIRT, 0, 1)
        peak = 10 ** (band.get("level", 0) / 20)
        gain = np.maximum(gain, floor + (peak - floor) * 0.5 * (1 + np.cos(np.pi * edge)))
    return gain


def band_limit(sound: so.Sound, bands: list) -> so.Sound:
    """``sound`` through the bands' time-varying filter, RMS 1 (bands.md, K1)."""
    stft = so.STFT(sound, win_dur=BAND_WINDOW_S)
    gain = band_gain(bands, stft.f, np.clip(stft.t, 0, sound.duration), bin_hz=float(stft.f[1] - stft.f[0]))
    out = (stft * so.Mask(gain.T[None, :, :], stft)).to_sound()
    out = so.Sound(out.mono().data[: sound.n_samples], sound.fs)
    return out.normalize() if out.rms > 0 else out


def blobs(state: Mapping[str, Any]) -> list[so.ModulationBlob]:
    """The drawing as sonore's blobs."""
    return [so.ModulationBlob(*(float(item[key]) for key in ITEM_KEYS)) for item in state["items"]]


def target(state: Mapping[str, Any]) -> so.ModulationSpectrum:
    """The drawn modulation spectrum, on the grid the sound's own analysis
    would have (``ModulationSpectrum.from_blobs``)."""
    return so.ModulationSpectrum.from_blobs(
        blobs(state),
        float(state["duration"]),
        f_lo=float(state["f_lo"]),
        f_hi=float(state["f_hi"]),
        bands_per_octave=int(state["bands_per_octave"]),
        rms_depth=float(state.get("rms_depth", 0.2)),
    )


# A draw that misses the asked depth by 10% or less is heard at the depth that
# fits instead of refused: a refusal offering 0.19 for 0.2 is not a choice worth
# a click (Cho hit "at most 0.2 fits" at 0.2). It is an exception to showing the
# depth that fits, which Cho kept on 2026-12-30 (draw_modulation.md, B5; #141).
NEAR_MISS = 0.9


def synthesize(state: Mapping[str, Any]) -> so.Sound:
    """The sound ``state`` describes. A depth one draw cannot reach is
    sonore's ``ValueError``, which names the depth that fits; when that is
    within 10% of the depth asked, the draw is heard at it instead."""
    return shared.finish(steps(state))


def steps(state: Mapping[str, Any]) -> Iterator[shared.Step]:
    """``synthesize`` one step at a time: a generator that yields the
    fraction done (with what comes next, ``shared.Step``) at the start,
    after the first synthesis and after each iteration, and
    returns the sound. The page runs it step by step to show its progress
    and to drop it between steps when the drawing changes."""
    check(state)
    if not state["items"]:
        raise ValueError("no blobs yet: add a blob to hear something")
    if state.get("carrier") == "harmonic" and state.get("iterations", 0) and not state.get("bands"):
        # without bands the harmonics' own beating pulls the search away (bands.md, K-M5b)
        raise ValueError("on the harmonic carrier, iterations need bands")
    iterations = int(state.get("iterations", 0))
    carried = {**state, "iterations": 0}  # iterations are taken below, one at a time
    yield 0.0, "Synthesizing"
    try:
        sound = _carried(carried)
    except ValueError as refusal:
        depth, fits = float(state.get("rms_depth", 0.2)), depth_that_fits(str(refusal))
        if fits is None or fits < NEAR_MISS * depth:
            raise
        for factor in (0.995, 0.98, 0.95, 0.92):  # sonore's figure is rounded to 3 digits
            try:
                carried = {**carried, "rms_depth": min(fits, depth) * factor}
                sound = _carried(carried)
                break
            except ValueError:
                continue
        else:
            raise refusal from None
    bands = state.get("bands")
    if bands:
        sound = band_limit(sound, bands)
    yield 1 / (iterations + 1), shared.iteration_text(0, iterations)
    drawn = target(carried) if iterations else None
    for i in range(iterations):
        # with bands, back and forth between the blobs and the bands; without, to_sound's own iterations
        sound = band_limit(_toward_blobs(sound, drawn, bands), bands) if bands else drawn.iterate(sound)
        yield (i + 2) / (iterations + 1), shared.iteration_text(i + 1, iterations)
    return sound.normalize() if sound.rms > 0 else sound


def _toward_blobs(sound: so.Sound, drawn: so.ModulationSpectrum, bands: list) -> so.Sound:
    """One step of the search between the blobs and the bands: ``to_sound``'s
    iteration (keep the fine structure and the modulation phase, impose the
    drawn magnitudes) taken on the envelopes relative to the bands' gain, as
    ``measured`` reads them. The gain is not given back here: ``band_limit``
    applies it after each step, so it is applied once (giving it back here
    too squared it, a -20 dB band playing about 41 dB down; issue #129).
    The bands' own shape
    and motion stay out of what the blobs are imposed on, so the two
    constraints pull on different things (tools/measure_loop.py, ``within``).
    The search is an experiment of sonore-sketch's, not sonore's: it is
    built on sonore's public hooks (``filterbank``, ``to_envelopes(phase=)``)."""
    bank = drawn.filterbank
    subbands = bank.analyze(sound)
    envelopes = subbands.envelopes(fs=ENV_FS).data.mean(axis=2)[:, 1:-1]  # (time, band), edges dropped
    gain = band_gain(bands, bank.cfs[1:-1], np.arange(envelopes.shape[0]) / ENV_FS)
    weight = gain / gain.max()
    relative = envelopes / np.maximum(gain, 10 ** (BAND_FLOOR_DB / 20))
    relative = relative / (np.sum(weight * relative) / np.sum(weight))  # mean 1 within the bands
    phase = np.angle(np.fft.fft2((weight * (relative - 1)).T))
    rebuilt = drawn.to_envelopes(phase=phase, quiet=True).data[:, 1:-1, 0]  # clipped at 0, edges dropped
    values = np.zeros((envelopes.shape[0], bank.n_filters))
    values[:, 1:-1] = rebuilt
    out = (so.TemporalEnvelope(values, ENV_FS, bank) * subbands.tfs()).to_sound()
    return so.Sound(out.data[: sound.n_samples], sound.fs)


def depth_that_fits(message: str) -> float | None:
    """The depth sonore's refusal names ("... at most 0.342 fits it ..."), or None."""
    match = re.search(r"at most ([0-9]*\.?[0-9]+) fits", message)
    return float(match.group(1)) if match else None


def _carried(state: Mapping[str, Any]) -> so.Sound:
    if state.get("carrier") == "harmonic":
        return _on_harmonics(state)
    fs, seed = float(state["fs"]), int(state.get("seed", 1))
    return target(state).to_sound(
        carrier=shared.modulation_carrier(state.get("carrier", "tones"), float(state["duration"]), fs, seed),
        fs=fs,
        rng=seed,
        iterations=int(state.get("iterations", 0)),
    )


def _on_harmonics(state: Mapping[str, Any]) -> so.Sound:
    """The drawing's envelopes, drawn with the seed, on the fine structure of
    a harmonic complex in each band: ``to_sound`` with a Sound carrier and
    ``rng``, which draws the modulation phase rather than taking it from the
    (unmodulated) complex itself."""
    if state.get("iterations", 0):
        raise ValueError("iterations work on the tones and noise carriers only")
    fs, duration = float(state["fs"]), float(state["duration"])
    complex_tone = so.harmonic_complex(duration, fs, float(state.get("f0", 100)))
    return target(state).to_sound(carrier=complex_tone, rng=int(state.get("seed", 1)))


# The measured result under the plane (draw_modulation.md, B7): the plane's own range.
MEASURED_RATE_MAX = 64.0  # Hz, each side
MEASURED_RATE_MIN = 1.0  # Hz, the slowest rate the plane shows (model.js, RATE_MIN)
MEASURED_DENSITY_MAX = 6.0  # cycles/octave
MEASURED_FLOOR_DB = -40.0  # the picture's range below its peak, as the plane's
ENV_FS = 1000.0  # sonore's envelope rate for octave() and from_blobs


def measured(sound: so.Sound, state: Mapping[str, Any]) -> so.ModulationSpectrum:
    """The modulation spectrum of ``sound``, analyzed as ``octave`` does
    (1/``bands_per_octave``-octave cosine filterbank over the tab's range,
    envelopes at 1 kHz).

    With bands, within the bands, following them (bands.md, K7): each band's
    envelope is divided by the gain the bands gave it, taken relative to its
    mean, and weighted by that gain before the transform. The bands' own
    shape and motion (their gain) then drop out, and what is measured is the
    modulation inside them, which is what the blobs draw; the weighting blurs
    it by the bands' extent, as any window does."""
    bank = so.cosine_filterbank(
        f_lo=float(state["f_lo"]), f_hi=float(state["f_hi"]), spacing=1 / int(state["bands_per_octave"]), scale="octave"
    )
    envelopes = bank.analyze(sound.mono()).envelopes(fs=ENV_FS).data.mean(axis=2)[:, 1:-1]  # (time, band), edges dropped
    if state.get("bands"):
        t = np.arange(envelopes.shape[0]) / ENV_FS
        gain = band_gain(state["bands"], bank.cfs[1:-1], t)
        weight = gain / gain.max()
        relative = envelopes / np.maximum(gain, 10 ** (BAND_FLOOR_DB / 20))
        mean = np.sum(weight * relative) / np.sum(weight)
        envelopes = weight * (relative / mean - 1)
    return so.ModulationSpectrum.from_array(envelopes.T, dt=1 / ENV_FS, dx=bank.spacing, spectral_unit=f"cyc/{bank.unit}")


def measured_picture(spectrum: so.ModulationSpectrum) -> dict[str, Any]:
    """The measured spectrum on the plane's range as 8-bit levels, 0 at
    ``MEASURED_FLOOR_DB`` below the peak and 255 at it, the peak taken over
    the rates the plane shows (1 Hz and faster). Slower rates, rate 0 (the
    long-term spectrum) among them, are not shown; on the harmonic carrier
    the peak at 0.33 Hz left the brightest cell shown 11 to 15 dB down
    (issue #139).
    Rows are densities from 0 up, columns rates from the most negative."""
    rate_shown = np.abs(spectrum.w_t) <= MEASURED_RATE_MAX
    density_shown = spectrum.w_f <= MEASURED_DENSITY_MAX + 1e-9
    level = spectrum.level[np.ix_(density_shown, rate_shown)]
    rates = spectrum.w_t[rate_shown]
    peak = level[:, np.abs(rates) >= MEASURED_RATE_MIN - 1e-9].max()
    scaled = np.round(255 * (1 - np.clip(level - peak, MEASURED_FLOOR_DB, 0) / MEASURED_FLOOR_DB))
    return {
        "data": np.ascontiguousarray(scaled, dtype=np.uint8).tobytes(),
        "n_densities": int(level.shape[0]),
        "n_rates": int(level.shape[1]),
        "rate_first": float(rates[0]),
        "rate_step": float(rates[1] - rates[0]),
        "density_step": float(spectrum.w_f[1]),
        "floor_db": MEASURED_FLOOR_DB,
    }


# The drawing the tab starts from: one blob near the origin, slow and broad,
# rate and density both positive (Cho, 2026-10-06; it was draw_modulation.md's B9 two blobs).
EXAMPLE_ITEMS = [
    {"rate": 2.0, "density": 0.5, "rate_width": 0.5, "density_width": 0.25, "level": 0.0},
]
# draw_modulation.md's B9 two blobs, which the measurements in tools/ and the design docs use.
B9_ITEMS = [
    {"rate": 4.0, "density": 0.0, "rate_width": 0.5, "density_width": 0.25, "level": 0.0},
    {"rate": 8.0, "density": 1.0, "rate_width": 0.5, "density_width": 0.25, "level": -3.0},
]
