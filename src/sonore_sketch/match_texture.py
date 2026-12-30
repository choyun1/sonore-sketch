"""The Match a texture tab's state, and the sound it describes.

Measure a sound's texture statistics and push noise until it has the ones
chosen, and nothing else of the sound: McDermott & Simoncelli's (2011)
synthesis, as ``sonore.texture.synth.synthesize`` does it
(docs/design/tabs/match_texture.md)::

    {"match_texture": 1, "sonore": "0.11.0", "duration": 2.0, "fs": 16000,
     "source": "rain", "keep": ["marginals", "modulation", "correlation", "c1", "c2"],
     "iterations": 10, "seed": 1,
     "draw_speech": {...}, "recording": {...}, "drawing": {...}}  # the source's own, as on Quilt a sound

The source is one of Quilt a sound's (T2), at the page's duration. ``keep``
names the statistic classes imposed besides the spectrum (the subband
variances), which ``synthesize`` always imposes: the paper's five classes,
the envelope marginals (mean, variance, skew, kurtosis), modulation power,
the correlation between bands' envelopes, C1, and C2 (Cho, 2026-12-30;
match_texture.md, T3; #137). Files saved before name a group
``"correlations"``, which stands for the last three. The model is sonore's
default, the paper's, at 20 kHz (T6). ``synthesize`` runs one iteration per
step, each starting from the last (V4), from Gaussian noise drawn from
``seed`` (T8); the result is brought back to the page's rate.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import Any

import numpy as np
import sonore as so
from sonore.texture import TextureStats
from sonore.texture.synth import synthesize as texture_synthesize

from . import quilt_sound, shared
from .shared import number

FORMAT = 1
MAX_DURATION = 30.0  # seconds, the whole app's limit (docs/design/app.md, D10)
# C2 needs sonore's slowest octave modulation band, 1.5625 Hz, on the
# envelope grid, which takes half its period: 0.31 s is refused by sonore and
# 0.32 s is made (issue #127). The other classes are made at 0.2 s.
C2_MIN_DURATION = 0.32  # seconds
SOURCES = quilt_sound.SOURCES  # the same sounds as Quilt a sound, so any tab's texture can be matched (match_texture.md, T2)
DRAWN = quilt_sound.DRAWN
GROUPS = {  # what each checkbox imposes, in sonore's class names: the paper's five classes (match_texture.md, T3)
    "marginals": ("env_mean", "env_var", "env_skew", "env_kurt"),
    "modulation": ("mod_power",),
    "correlation": ("env_corr",),
    "c1": ("c1",),
    "c2": ("c2",),
}
# The three checkboxes before 2026-12-30 had one for the last three classes; saved files keep opening.
OLD_GROUPS = {"correlations": ("correlation", "c1", "c2")}
SPECTRUM = "subband_var"  # imposed whatever is kept
BARS = (SPECTRUM, *(name for names in GROUPS.values() for name in names))  # one bar per class, in the order the page draws them (match_texture.md, T7)
ITERATION_RANGE = (1, 30)  # a slider like Erase modulation's; 10 by default (match_texture.md, T4)
SNR_RANGE = (-20.0, 60.0)  # dB: the bars' axis, and where a perfect or hopeless match is clipped


def check(state: Mapping[str, Any]) -> None:
    """Raise ``ValueError`` saying what is wrong with ``state``, if anything."""
    if state.get("match_texture") != FORMAT:
        raise ValueError(f"not a Match a texture state of format {FORMAT}: 'match_texture' is {state.get('match_texture')!r}")
    duration, fs = state.get("duration"), state.get("fs")
    if not number(duration) or not 0 < duration <= MAX_DURATION:
        raise ValueError(f"'duration' must be a number of seconds in (0, {MAX_DURATION:g}], not {duration!r}")
    if not number(fs) or fs <= 0:
        raise ValueError(f"'fs' must be a positive sampling rate, not {fs!r}")
    if state.get("source") not in SOURCES:
        raise ValueError(f"'source' must be one of {SOURCES}, not {state.get('source')!r}")
    keep = state.get("keep")
    if not isinstance(keep, list) or any(group not in GROUPS and group not in OLD_GROUPS for group in keep) or len(set(keep)) != len(keep):
        raise ValueError(f"'keep' must be a list of some of {tuple(GROUPS)}, each once, not {keep!r}")
    if "c2" in groups(keep) and duration < C2_MIN_DURATION - 1e-9:
        raise ValueError(
            f"C2 needs at least {C2_MIN_DURATION:g} s of sound, and this is {duration:g} s: "
            "make the sound longer or untick C2"
        )
    iterations = state.get("iterations")
    low, high = ITERATION_RANGE
    if not (isinstance(iterations, int) and not isinstance(iterations, bool) and low <= iterations <= high):
        raise ValueError(f"'iterations' must be a whole number from {low} to {high}, not {iterations!r}")
    seed = state.get("seed")
    if not (isinstance(seed, int) and not isinstance(seed, bool) and seed >= 0):
        raise ValueError(f"'seed' must be a whole number from 0 up, not {seed!r}")


def groups(keep: list[str]) -> list[str]:
    """``keep`` in today's groups, a saved ``"correlations"`` read as its three."""
    named = {name for group in keep for name in OLD_GROUPS.get(group, (group,))}
    return [group for group in GROUPS if group in named]


def classes(keep: list[str]) -> tuple[str, ...]:
    """sonore's classes for the groups kept; with none, the spectrum alone."""
    kept = tuple(name for group in groups(keep) for name in GROUPS[group])
    return kept or (SPECTRUM,)


def match(target: TextureStats, other: so.Sound) -> dict[str, float]:
    """How well ``other``'s statistics match ``target``, per class of ``BARS``:
    sonore's SNR in dB, clipped to ``SNR_RANGE``."""
    snr = target.snr(TextureStats.measure(other, model=target.model, window="uniform"), classes=BARS)
    return {name: float(np.clip(np.nan_to_num(snr[name], nan=SNR_RANGE[0]), *SNR_RANGE)) for name in BARS}


def steps(state: Mapping[str, Any]) -> Iterator[shared.Step]:
    """``synthesize`` one step at a time: yields the fraction done (with what
    comes next, ``shared.Step``) before the source, its measurement, each
    iteration and the result's measurement, and returns ``(sound, the
    source, the result's match per class of BARS)``."""
    check(state)
    iterations = int(state["iterations"])
    total = iterations + 3
    yield 0.0, "Making the source"
    original = quilt_sound.source(state, silent="there is no texture to match")
    yield 1 / total, "Measuring the source's statistics"
    target = TextureStats.measure(original)
    kept = classes(list(state["keep"]))
    made = None
    for done in range(iterations):
        yield (done + 2) / total, shared.iteration_text(done, iterations)
        # statistics of near-silent bands divide by about 0, harmlessly
        with np.errstate(divide="ignore", invalid="ignore"):
            made, _ = texture_synthesize(
                target, duration=original.duration, classes=kept, max_iter=1, rng=int(state["seed"]), init=made,
            )
    yield (iterations + 2) / total, shared.iteration_text(iterations, iterations)
    with np.errstate(divide="ignore", invalid="ignore"):
        matched = match(target, made)
    sound = made.resample(original.fs) if made.fs != original.fs else made
    samples = np.zeros(original.n_samples)
    n = min(sound.n_samples, original.n_samples)  # the model keeps whole envelope samples, so it may be a little short
    samples[:n] = sound.data[:n, 0]
    return so.Sound(samples, original.fs).normalize(), original, matched


def synthesize(state: Mapping[str, Any]) -> so.Sound:
    """The sound ``state`` describes."""
    return shared.finish(steps(state))[0]
