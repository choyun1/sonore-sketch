"""Measure what an equalizer tab for a harmonic complex would need
(docs/design/tabs/equalize_harmonics.md).

This script runs sonore to measure it; it is not an independent check. At
the page's 16 kHz, on one core (as in Pyodide, which has no threads):

1. Synthesis time: ``so.harmonic_complex`` with a fixed F0 and one level
   per harmonic, for 2 and 30 s, at F0s from 50 Hz (many harmonics) to
   1000 Hz (few), cold and warm.
2. How many harmonics fit below the page's top frequency at each F0, which
   decides how many sliders the tab must show.
3. Are the set levels heard? Random levels from 0 to -60 dB, then the level
   of each harmonic measured from the sound (a rectangular-window DFT over
   a whole number of periods in a whole number of samples, so each harmonic
   falls on one bin), against
   the level set, after removing the overall level.
4. Phase: the same levels with each of sonore's phase presets. The spectra
   are the same; the crest factor (peak over RMS) is not, and the page
   plays every sound scaled to one peak, so it decides how loud each plays.
5. Playing at one RMS instead: how far below their -1 dBFS peak the other
   tabs' starting sounds (app/examples) are, as RMS, and the peakiest sound
   this tab could make (64 harmonics, equal levels, cosine phase), which
   sets the one RMS at which nothing clips.
6. The starting shape: a schwa on 100 Hz, as Draw speech's neutral vowel
   (F1-F5 at 500 to 4500 Hz with its default bandwidths), made as Draw a
   voice makes its vowel curves (resonances in cascade, -6 dB per octave
   above 200 Hz), read at harmonics 1 to 48.

    OMP_NUM_THREADS=1 python tools/measure_harmonic_eq.py
"""

import base64
import json
import time
from pathlib import Path

import numpy as np
import sonore as so

FS = 16000
F_TOP = 8000.0  # the page shows and makes sound up to 8 kHz
SLIDER_FLOOR_DB = -60.0
ROOT = Path(__file__).resolve().parent.parent
PLAYBACK_PEAK_DB = -1.0  # app/audio.js
MOST_HARMONICS = 64


def complex_tone(duration, f0, levels_db, phases="cosine", seed=1):
    """The tab's sound: harmonics 1..len(levels_db) of ``f0`` at those levels,
    those at or above Nyquist left out, at RMS 1."""
    levels_db = np.asarray(levels_db, dtype=float)
    numbers = np.arange(1, len(levels_db) + 1)
    keep = numbers * f0 < FS / 2
    amplitudes = 10 ** (levels_db[keep] / 20)
    sound = so.harmonic_complex(
        duration,
        FS,
        f0,
        harmonics=numbers[keep],
        amplitudes=amplitudes,
        phases=phases,
        rng=np.random.default_rng(seed),
    )
    return sound.normalize()


def harmonic_levels_db(sound, f0, count):
    """Each harmonic's level in dB, from a DFT over a whole number of periods."""
    samples = sound.data[:, 0]
    # The F0s measured make a whole number of periods in a whole number of
    # samples over the 2 s (440 Hz: 880 periods), so no harmonic leaks.
    periods = round(len(samples) * f0 / FS)
    length = round(periods * FS / f0)
    assert abs(length * f0 / FS - periods) < 1e-9 and length <= len(samples)
    spectrum = np.abs(np.fft.rfft(samples[:length]))
    bins = np.arange(1, count + 1) * periods
    return 20 * np.log10(np.maximum(spectrum[bins], 1e-12))


def timing():
    print("1. Synthesis time, one core (cold, then best of 3 warm), seconds")
    for f0 in (50.0, 100.0, 200.0, 1000.0):
        count = int(np.ceil(F_TOP / f0)) - 1
        levels = np.zeros(count)
        for duration in (2.0, 30.0):
            start = time.perf_counter()
            complex_tone(duration, f0, levels)
            cold = time.perf_counter() - start
            warm = []
            for _ in range(3):
                start = time.perf_counter()
                complex_tone(duration, f0, levels)
                warm.append(time.perf_counter() - start)
            print(
                f"   F0 {f0:6.0f} Hz, {count:3d} harmonics, {duration:4.0f} s: cold {cold:.3f}, warm {min(warm):.3f}"
            )


def harmonic_counts():
    print("2. Harmonics below 8 kHz at each F0")
    for f0 in (50, 80, 100, 125, 150, 200, 250, 300, 400, 500, 1000, 2000):
        print(f"   F0 {f0:5d} Hz: {int(np.ceil(F_TOP / f0)) - 1:3d}")


def accuracy():
    print("3. Set levels against measured levels, random levels 0 to -60 dB, 2 s")
    rng = np.random.default_rng(0)
    for f0, count in ((100.0, 40), (200.0, 39), (440.0, 18), (1000.0, 7)):
        errors = []
        for _ in range(5):
            levels = rng.uniform(SLIDER_FLOOR_DB, 0, count)
            levels[0] = 0.0
            measured = harmonic_levels_db(complex_tone(2.0, f0, levels), f0, count)
            difference = measured - levels
            difference -= np.median(difference)
            errors.append(np.abs(difference))
        errors = np.concatenate(errors)
        print(
            f"   F0 {f0:5.0f} Hz, {count} harmonics: median {np.median(errors):.3f} dB, max {errors.max():.3f} dB"
        )
    print("   one harmonic switched off (level -inf) among 20 at 0 dB, F0 200 Hz:")
    levels = np.zeros(20)
    levels[0] = -np.inf
    measured = harmonic_levels_db(complex_tone(2.0, 200.0, levels), 200.0, 20)
    print(
        f"   harmonic 1 at {measured[0] - np.median(measured[1:]):.1f} dB re the others"
    )


def phases():
    print("4. Crest factor (peak / RMS, dB) by phase preset, the same levels")
    shapes = {
        "flat, 30 harmonics": np.zeros(30),
        "1/n (sawtooth), 30 harmonics": -20 * np.log10(np.arange(1, 31)),
    }
    for name, levels in shapes.items():
        row = []
        spectra = []
        for preset in (
            "cosine",
            "sine",
            "alternating",
            "random",
            "schroeder+",
            "schroeder-",
        ):
            sound = complex_tone(2.0, 200.0, levels, phases=preset)
            samples = sound.data[:, 0]
            crest = 20 * np.log10(np.abs(samples).max() / np.sqrt(np.mean(samples**2)))
            row.append(f"{preset} {crest:.1f}")
            spectra.append(harmonic_levels_db(sound, 200.0, len(levels)))
        spread = np.max(np.ptp(np.array(spectra), axis=0))
        print(
            f"   {name}: "
            + ", ".join(row)
            + f"; spectra differ by at most {spread:.4f} dB"
        )


def playback():
    print("5. RMS of the other tabs' starting sounds as played (peak at -1 dBFS), dBFS")
    for path in sorted((ROOT / "app" / "examples").glob("*.json")):
        result = json.loads(path.read_text())["result"]
        channels = [
            np.frombuffer(base64.b64decode(result["samples"]), "<f4").astype(float)
        ]
        if "samples_right" in result:
            channels.append(
                np.frombuffer(base64.b64decode(result["samples_right"]), "<f4").astype(
                    float
                )
            )
        peak = max(np.abs(channel).max() for channel in channels)
        rms = np.sqrt(np.mean(channels[0] ** 2))
        print(f"   {path.stem:18s} {20 * np.log10(rms / peak) + PLAYBACK_PEAK_DB:6.1f}")
    samples = complex_tone(2.0, 100.0, np.zeros(MOST_HARMONICS)).data[:, 0]
    crest = 20 * np.log10(np.abs(samples).max() / np.sqrt(np.mean(samples**2)))
    bound = 10 * np.log10(2 * MOST_HARMONICS)
    print(
        f"   {MOST_HARMONICS} equal harmonics in cosine phase: crest {crest:.1f} dB (bound sqrt(2N): {bound:.1f} dB)"
    )
    print(f"   so one RMS of {PLAYBACK_PEAK_DB - bound:.1f} dBFS never passes -1 dBFS")


def schwa():
    print("6. Schwa on 100 Hz, harmonics 1-48, dB below the strongest")
    formants = [500, 1500, 2500, 3500, 4500]
    widths = [60, 90, 150, 200, 250]
    f = 100.0 * np.arange(1, 49)
    level = -6 * np.log2(np.maximum(f, 200) / 200)
    for centre, width in zip(formants, widths, strict=True):
        sigma, omega, w = np.pi * width, 2 * np.pi * centre, 2 * np.pi * f
        level += 20 * np.log10(
            (sigma**2 + omega**2)
            / np.hypot(sigma, w - omega)
            / np.hypot(sigma, w + omega)
        )
    level = np.maximum(level - level.max(), SLIDER_FLOOR_DB)
    print("   " + " ".join(f"{value:.0f}" for value in level))
    sound = complex_tone(2.0, 100.0, level).data[:, 0]
    crest = 20 * np.log10(np.abs(sound).max() / np.sqrt(np.mean(sound**2)))
    print(f"   crest factor in cosine phase {crest:.1f} dB")


if __name__ == "__main__":
    print(f"sonore {so.__version__}, numpy {np.__version__}")
    timing()
    harmonic_counts()
    accuracy()
    phases()
    playback()
    schwa()
