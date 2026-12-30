"""Measure the harmonic levels of instrument recordings, for the instrument
shapes proposed in docs/design/tabs/draw_harmonics.md.

The recordings are the University of Iowa Musical Instrument Samples
(Fritts, theremin.music.uiowa.edu/MIS.html), made in an anechoic chamber and
free to use "for any projects, without restrictions". Each file is a
chromatic scale at mezzo-forte, one note after another; the script downloads
it once into a folder of its own (``--cache``, not part of the repository),
finds the notes by their level, and takes the one nearest middle C
(261.6 Hz), so every shape is at one pitch.

For that note, in its middle second, every 23 ms (a 46 ms Hann window), the
F0 from ``so.f0_track`` and each harmonic's level as the largest bin within
a quarter of the F0 of ``n * F0``, which follows vibrato. The levels are
averaged as power over the windows and given in dB below the strongest
harmonic, harmonics 1 to 30 (below 8 kHz at middle C); below -60 dB is "off".

The organ diapason is not measured here: its levels are the sound pressure
levels Harrison & Thompson-Allen (1998, Table II) give for middle C of the
Great #1 Diapason of the Newberry Memorial organ, printed for comparison.

    python tools/measure_instrument_spectra.py [--cache /tmp/mis]
"""

import argparse
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import sonore as so

BASE = "https://theremin.music.uiowa.edu/sound files/MIS/"
RECORDINGS = {
    "flute": "Woodwinds/flute/Flute.nonvib.mf.B3B4.aiff",
    "clarinet": "Woodwinds/Bbclarinet/BbClar.mf.C4B4.aiff",
    "trumpet": "Brass/Bbtrumpet/Trumpet.vib.mf.C4B4.aiff",
    "violin": "Strings/violin/Violin.arco.mf.sulG.B3B4.aiff",
}
MIDDLE_C = 261.63
HARMONICS = 30
FLOOR_DB = -60.0
# Harrison & Thompson-Allen (1998), Table II: Great #1 Diapason, C4, SPL (dB)
# of harmonics 1 to 11; no higher harmonic is listed.
DIAPASON_SPL = [68, 67, 52, 44, 46, 32, 36, 25, 18, 21, 24]


def fetch(relative: str, cache: Path) -> Path:
    path = cache / Path(relative).name
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        url = urllib.parse.quote(BASE + relative, safe=":/")
        urllib.request.urlretrieve(url, path)
    return path


def notes(samples: np.ndarray, fs: float) -> list[tuple[int, int]]:
    """Runs of at least 0.5 s within 30 dB of the loudest 20 ms."""
    hop = round(0.02 * fs)
    n_windows = len(samples) // hop
    level = 10 * np.log10(
        np.mean(samples[: n_windows * hop].reshape(n_windows, hop) ** 2, axis=1) + 1e-20
    )
    loud = level > level.max() - 30
    runs, start = [], None
    for index, on in enumerate(np.append(loud, False)):
        if on and start is None:
            start = index
        elif not on and start is not None:
            if index - start >= 25:
                runs.append((start * hop, index * hop))
            start = None
    return runs


def harmonic_levels(sound: so.Sound) -> tuple[float, np.ndarray]:
    """The note's median F0 and harmonics 1..HARMONICS in dB below the strongest."""
    fs = sound.fs
    track = so.f0_track(sound, f_lo=150.0, f_hi=400.0)
    samples = sound.data[:, 0]
    length = round(0.046 * fs)
    window = np.hanning(length)
    n_fft = 8 * length
    freqs = np.fft.rfftfreq(n_fft, 1 / fs)
    power = np.zeros(HARMONICS)
    f0s = []
    for start in range(0, len(samples) - length, length // 2):
        middle = (start + length / 2) / fs
        f0 = float(np.interp(middle, track.t, track.f0[0]))
        if f0 <= 0:
            continue
        f0s.append(f0)
        spectrum = (
            np.abs(np.fft.rfft(samples[start : start + length] * window, n_fft)) ** 2
        )
        for index in range(HARMONICS):
            center = (index + 1) * f0
            near = np.abs(freqs - center) <= f0 / 4
            power[index] += spectrum[near].max() if near.any() else 0.0
    levels = 10 * np.log10(power / power.max() + 1e-30)
    return float(np.median(f0s)), levels


def show(name: str, f0: float, levels) -> None:
    cells = ["off" if level < FLOOR_DB else f"{level:.0f}" for level in levels]
    print(f"{name:9s} F0 {f0:6.1f} Hz: " + " ".join(cells))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=Path("/tmp/mis"))
    args = parser.parse_args()
    print(
        f"sonore {so.__version__}; dB below the strongest harmonic, harmonics 1-{HARMONICS}"
    )
    for name, relative in RECORDINGS.items():
        recording = so.load(fetch(relative, args.cache)).mono()
        fs = recording.fs
        samples = recording.data[:, 0]
        found = []
        for start, stop in notes(samples, fs):
            middle = (start + stop) // 2
            part = samples[
                max(start, middle - round(0.5 * fs)) : min(
                    stop, middle + round(0.5 * fs)
                )
            ]
            found.append(harmonic_levels(so.Sound(part, fs)))
        f0s = [f0 for f0, _ in found]
        print(
            f"{name:9s} {len(found)} notes, F0s " + " ".join(f"{f0:.0f}" for f0 in f0s)
        )
        f0, levels = min(found, key=lambda pair: abs(np.log2(pair[0] / MIDDLE_C)))
        show(name, f0, levels)
    diapason = np.array(DIAPASON_SPL, dtype=float)
    show("diapason", 262.0, diapason - diapason.max())


if __name__ == "__main__":
    main()
