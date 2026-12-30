"""Measure how the page keeps a recording opened from a file (draw_path.md, W9).

The page decodes a file at 32 kHz, Draw path's rate, and keeps it there only
if more than ``HIGH_SHARE_FLOOR`` of its power lies above the page's 8 kHz
(``decodeRecording`` and ``shareAbove`` in app/sources.js); otherwise it
decodes the file at 16 kHz, as it always did. This script runs that code in
headless Chromium on WAV files made here and prints, for each file:

1. the share of power above 8 kHz that ``shareAbove`` finds at 32 kHz, in dB,
   and the rate the recording is kept at;
2. for a file kept at 32 kHz, how the other tabs' 16 kHz copy, which Python
   now makes from it with ``scipy.signal.resample_poly`` (sources.py,
   ``recording``), differs in level from the browser's own 16 kHz decode,
   which they heard before, in each 1 kHz band from 0 to 8 kHz (Welch
   spectra, 1024-sample segments);
3. how long ``decodeRecording`` takes for 30 s of sound.

It measures the browser this runs in; another browser resamples
differently. It is not an independent check of the page's code: it runs it.

    python tools/measure_recording_rate.py [--chromium PATH]
"""

from __future__ import annotations

import argparse
import base64
import io
import socket
import subprocess
import sys
import time
import wave
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt, welch

ROOT = Path(__file__).resolve().parent.parent


def wav_bytes(samples: np.ndarray, fs: int) -> bytes:
    """``samples`` as a 16-bit mono WAV file, peak at -1 dB."""
    scaled = np.round(samples / np.max(np.abs(samples)) * 0.89 * 32767).astype("<i2")
    out = io.BytesIO()
    with wave.open(out, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(fs)
        file.writeframes(scaled.tobytes())
    return out.getvalue()


def files(seconds: float) -> dict[str, tuple[bytes, int]]:
    """The test files: name -> (WAV bytes, their rate)."""
    rng = np.random.default_rng(1)

    def noise(fs: int) -> np.ndarray:
        return rng.standard_normal(int(seconds * fs))

    def lowpassed(fs: int, cutoff: float) -> np.ndarray:
        return sosfilt(butter(10, cutoff, fs=fs, output="sos"), noise(fs))

    def tilted(fs: int, db_above: float) -> np.ndarray:
        # noise below 7 kHz with a band from 9 to 14 kHz db_above relative to it
        low = sosfilt(butter(10, 7000, fs=fs, output="sos"), noise(fs))
        high = sosfilt(butter(10, [9000, 14000], btype="band", fs=fs, output="sos"), noise(fs))
        return low + high * 10 ** (db_above / 20) * np.std(low) / np.std(high)

    return {
        "white noise at 16 kHz": (wav_bytes(noise(16000), 16000), 16000),
        "noise up to 7.8 kHz at 16 kHz": (wav_bytes(lowpassed(16000, 7800), 16000), 16000),
        "noise up to 7.5 kHz at 44.1 kHz": (wav_bytes(lowpassed(44100, 7500), 44100), 44100),
        "noise with a band -40 dB above 9 kHz at 44.1 kHz": (wav_bytes(tilted(44100, -40), 44100), 44100),
        "noise with a band -20 dB above 9 kHz at 44.1 kHz": (wav_bytes(tilted(44100, -20), 44100), 44100),
        "white noise at 44.1 kHz": (wav_bytes(noise(44100), 44100), 44100),
        "white noise at 48 kHz": (wav_bytes(noise(48000), 48000), 48000),
    }


SCRIPT = """async ([name, b64]) => {
  const { decodeRecording, shareAbove } = await import("/app/sources.js");
  const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  const file = new File([bytes], name, { type: "audio/wav" });
  const started = performance.now();
  const kept = await decodeRecording(file, 16000);
  const took = (performance.now() - started) / 1000;
  const decode = async (fs) => {
    const audio = await new OfflineAudioContext(1, 1, fs).decodeAudioData(bytes.slice().buffer);
    return Array.from(audio.getChannelData(0));
  };
  const at32 = await decode(32000);
  return { fs: kept.fs, took, share: shareAbove(Float32Array.from(at32), 32000, 8000), at16: await decode(16000), at32 };
}"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--chromium", help="path to a Chromium to use instead of Playwright's own")
    args = parser.parse_args()
    from playwright.sync_api import sync_playwright

    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    server = subprocess.Popen([sys.executable, str(ROOT / "tools" / "serve.py"), "--port", str(port)], stdout=subprocess.DEVNULL)
    try:
        time.sleep(1.0)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=args.chromium)
            page = browser.new_page()
            page.goto(f"http://127.0.0.1:{port}/")
            print(f"Chromium {browser.version}; 3 s files unless said")
            for name, (data, _) in files(3.0).items():
                out = page.evaluate(SCRIPT, [name, base64.b64encode(data).decode()])
                line = f"{name:52s} share above 8 kHz {10 * np.log10(max(out['share'], 1e-30)):7.1f} dB, kept at {out['fs']} Hz"
                if out["fs"] == 32000:
                    at16 = np.asarray(out["at16"])
                    ratio = Fraction(16000, 32000)
                    made = resample_poly(np.asarray(out["at32"]), ratio.numerator, ratio.denominator)[: len(at16)]
                    freqs, before = welch(at16, 16000, nperseg=1024)
                    _, after = welch(made, 16000, nperseg=1024)
                    bands = [(low, low + 1000) for low in range(0, 8000, 1000)]
                    change = [10 * np.log10(after[(freqs >= low) & (freqs < high)].sum() / before[(freqs >= low) & (freqs < high)].sum()) for low, high in bands]
                    line += "\n      other tabs' 16 kHz copy against the browser's 16 kHz decode, per kHz band, dB: " + " ".join(f"{value:+.2f}" for value in change)
                print(line)
            for name, (data, _) in files(30.0).items():
                if name.startswith("white noise at 44.1"):
                    out = page.evaluate(SCRIPT, [name, base64.b64encode(data).decode()])
                    print(f"decodeRecording on 30 s of {name}: {out['took']:.2f} s")
            browser.close()
    finally:
        server.terminate()


if __name__ == "__main__":
    main()
