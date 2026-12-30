import base64

import numpy as np
import pytest
import sonore as so

from sonore_sketch import erase_spectrogram, page, sources

FS = 16000
STATE = {
    "erase_spectrogram": 1, "sonore": "0.11.0", "duration": 1.0, "fs": FS, "source": "syllables",
    "rows": erase_spectrogram.ROWS, "columns": erase_spectrogram.COLUMNS, "floor_db": erase_spectrogram.FLOOR_DB, "window": erase_spectrogram.WINDOW_S,
    "levels": erase_spectrogram.BLANK_LEVELS,
}


def noise_file(duration=2.0):
    samples = np.random.default_rng(1).standard_normal(int(duration * FS)) * 0.2
    pcm = base64.b64encode(np.round(np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()).decode()
    return {"name": "noise.wav", "fs": FS, "pcm16": pcm}


def band_level(sound, f_lo, f_hi, t_lo, t_hi):
    data = sound.data[int(t_lo * FS) : int(t_hi * FS), 0]
    spectrum = np.abs(np.fft.rfft(data * np.hanning(data.size))) ** 2
    f = np.fft.rfftfreq(data.size, 1 / FS)
    return 10 * np.log10(max(spectrum[(f >= f_lo) & (f < f_hi)].mean(), 1e-30))  # a removed band can be exactly 0


def test_the_grid_is_the_designs():
    # erase_spectrogram.md, F4: rows in equal steps from 0 Hz to Nyquist, 31.25 Hz each at 16 kHz
    f = erase_spectrogram.row_frequencies(FS)
    assert f[0] == pytest.approx(15.625) and f[-1] == pytest.approx(8000 - 15.625)


def test_the_gains_read_the_mask_bilinearly_in_amplitude():
    cut = np.zeros((erase_spectrogram.ROWS, erase_spectrogram.COLUMNS))
    cut[100:, :] = 60  # removed above row 100 (3125 Hz)
    cut[:, 128:] = np.maximum(cut[:, 128:], 20)  # -20 dB in the second half
    t = np.array([0.1, 0.9])
    g = erase_spectrogram.gains(cut, np.array([1000.0, 3109.375, 3125.0, 3140.625, 6000.0]), t, 1.0, FS)
    np.testing.assert_allclose(g[:, 0], [1, 1, 0.5, 0, 0])
    np.testing.assert_allclose(g[:, 1], [0.1, 0.1, 0.05, 0, 0])


def test_a_blank_mask_gives_the_source_back():
    sound = erase_spectrogram.synthesize(STATE)
    original = sources.source(STATE)
    np.testing.assert_allclose(sound.data[:, 0] / sound.rms, original.data[:, 0] / original.rms, atol=1e-6)


def test_a_removed_band_comes_out_removed():
    # erase_spectrogram.md, F-M2: with the 32 ms window a removed band of noise is about 90 dB down
    cut = np.zeros((erase_spectrogram.ROWS, erase_spectrogram.COLUMNS))
    rows = (erase_spectrogram.row_frequencies(FS) >= 1000) & (erase_spectrogram.row_frequencies(FS) < 2000)
    cut[np.ix_(rows, np.arange(102, 154))] = 60  # 0.8-1.2 s of 2 s
    state = {**STATE, "duration": 2.0, "source": "file", "recording": noise_file(), "levels": erase_spectrogram.encode(cut)}
    sound = erase_spectrogram.synthesize(state)
    assert band_level(sound, 1200, 1800, 0.9, 1.1) - band_level(sound, 1200, 1800, 0.2, 0.6) < -40


def test_the_speech_source_is_the_speech_tabs_sound():
    speech = {"mode": "klatt", "params": {"F0": 120, "AV": [[0, 0.05, 0.95, 1.0], [0, 60, 60, 0]], "F1": 500}}
    state = {**STATE, "source": "draw_speech", "draw_speech": speech}
    np.testing.assert_allclose(erase_spectrogram.synthesize(state).data, sources.source(state).normalize().data, atol=1e-6)


def test_a_page_document_gives_the_mask_state_its_source():
    section = {k: v for k, v in STATE.items() if k not in ("erase_spectrogram", "sonore", "duration", "fs")}
    document = {"app": "sonore-sketch", "version": 3, "sonore": "0.11.0", "duration": 1.0, "fs": FS, "tab": "erase_spectrogram",
                "draw_speech": {"mode": "klatt", "params": {"F0": 120}}, "erase_spectrogram": {**section, "source": "file"}, "recording": noise_file(1.0)}
    state = page.tab_state(document)
    assert state["erase_spectrogram"] == 1 and state["recording"]["name"] == "noise.wav"
    assert page.synthesize(document).n_samples == FS


def test_the_page_result_holds_both_spectrograms_on_one_scale():
    cut = np.zeros((erase_spectrogram.ROWS, erase_spectrogram.COLUMNS))
    cut[64:128, :] = 60  # 2-4 kHz removed throughout
    state = {**STATE, "source": "file", "recording": noise_file(1.0), "levels": erase_spectrogram.encode(cut)}
    result = page.handle({"tab": "erase_spectrogram", "state": state})
    pictures = [result["source_stft"], result["result_stft"]]
    for picture in pictures:
        assert len(picture["data"]) == picture["n_freqs"] * picture["n_windows"]
        assert picture["f_max"] == FS / 2
    n = pictures[0]["n_windows"]
    source, out = (np.frombuffer(p["data"], np.uint8).reshape(-1, n).astype(float) for p in pictures)
    band = slice(80, 112)  # 2.5-3.5 kHz bins
    assert out[band].mean() < source[band].mean() - 100  # far darker: more than 30 dB down
    assert abs(out[:40].mean() - source[:40].mean()) < 5  # below 1.25 kHz, as it was


def test_a_link_without_the_recording_says_to_open_it_again():
    with pytest.raises(ValueError, match="open the file again"):
        erase_spectrogram.synthesize({**STATE, "source": "file"})


@pytest.mark.parametrize(
    "change, message",
    [({"source": "radio"}, "'source'"), ({"rows": 128}, "256 rows"), ({"window": 0.01}, "window"), ({"levels": "AAAA"}, "deflated")],
)
def test_bad_states_say_what_is_wrong(change, message):
    with pytest.raises(ValueError, match=message):
        erase_spectrogram.check({**STATE, **change})


def test_erasures_on_a_recording_keep_their_seconds_with_span():
    # erase 0.75-1.5 s on a 3 s recording, then double the duration: the
    # page keeps the mask's columns over the first 3 s (span), so the same
    # seconds stay erased and the new time is not
    cut = np.zeros((erase_spectrogram.ROWS, erase_spectrogram.COLUMNS))
    cut[:, 64:128] = -erase_spectrogram.FLOOR_DB
    state = {**STATE, "source": "file", "recording": noise_file(3.0), "levels": erase_spectrogram.encode(cut)}
    at_3 = erase_spectrogram.synthesize({**state, "duration": 3.0})
    at_6 = erase_spectrogram.synthesize({**state, "duration": 6.0, "span": 3.0})
    for sound in (at_3, at_6):
        assert band_level(sound, 500, 4000, 0.85, 1.4) < band_level(sound, 500, 4000, 0.2, 0.6) - 40
    # 1.7-2.1 s was not erased (it was where the stretched erasure would land)
    assert abs(band_level(at_6, 500, 4000, 1.7, 2.1) - band_level(at_6, 500, 4000, 0.2, 0.6)) < 3


def test_the_syllable_trains_pitch_keeps_its_seconds_whatever_the_duration():
    # issue #135: the glide stretched with the duration (108, 119, and 125 Hz at
    # 0.55 s for 1, 2, and 4 s), so an erased harmonic missed after a change
    heard = []
    for duration in (1.0, 2.0, 4.0):
        times, f0 = sources._syllable_f0(duration)
        assert times[-1] == duration
        heard.append(np.interp(0.55, times, f0))
    assert np.allclose(heard, 119.0)
    assert sources._syllable_f0(2.0) == [[0.0, 2.0], [130.0, 90.0]]  # as measured, at 2 s


def test_the_short_window_erases_a_moment_the_long_one_cannot():
    # Cho, 2026-12-30 (#144): a 15.6 ms gap cut in 2 s of noise came out at -15 dB
    # with the 32 ms window; with 5 ms it is far deeper (the review's c.py: silent)
    fs, duration = 16000, 2.0
    grid = np.zeros((erase_spectrogram.ROWS, erase_spectrogram.COLUMNS))
    grid[:, 127:129] = -erase_spectrogram.FLOOR_DB  # 2 of 256 columns: 15.6 ms at 2 s, centered on 1 s
    state = {**STATE, "duration": duration, "source": "file", "recording": noise_file(duration), "levels": erase_spectrogram.encode(grid)}
    gap = slice(int(0.998 * fs), int(1.002 * fs))  # the gap's middle 4 ms, as the review measured

    def gap_db(window):
        sound = erase_spectrogram.synthesize({**state, "window": window})
        return 10 * np.log10(max(np.mean(sound.data[gap, 0] ** 2), 1e-30) / np.mean(sound.data[:, 0] ** 2))

    long, short = gap_db(0.032), gap_db(0.005)
    assert long > -25 and short < -40
    with pytest.raises(ValueError, match="'window'"):
        erase_spectrogram.check({**state, "window": 0.01})
