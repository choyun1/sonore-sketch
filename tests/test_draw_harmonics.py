import numpy as np
import pytest

from sonore_sketch import draw_harmonics, page

FS = 16000
STATE = {
    "draw_harmonics": 1, "sonore": "0.11.0", "duration": 1.0, "fs": FS, "f0": 200.0,
    "levels_db": [0.0, -6.0, None, -20.0, -40.0, -60.0, -3.0, -12.0], "phases": "cosine", "seed": 1,
}


def harmonic_levels_db(sound, f0, count):
    """Each harmonic's level, from a DFT over a whole number of periods (each harmonic on one bin)."""
    samples = sound.data[:, 0]
    periods = int(len(samples) * f0 / FS)
    length = round(periods * FS / f0)
    spectrum = np.abs(np.fft.rfft(samples[:length]))
    return 20 * np.log10(np.maximum(spectrum[np.arange(1, count + 1) * periods], 1e-12))


def steady(sound):
    """The sound without its ramps, so the DFT sees only the steady tone."""
    ramp = round(draw_harmonics.RAMP_S * FS)
    return type(sound)(sound.data[ramp : len(sound.data) - ramp], FS)


def test_each_harmonic_is_heard_at_its_level():
    # the level set is the level heard (draw_harmonics.md, Q2)
    levels = STATE["levels_db"]
    measured = harmonic_levels_db(steady(draw_harmonics.synthesize(STATE)), 200.0, len(levels))
    on = [k for k, level in enumerate(levels) if level is not None]
    relative = measured[on] - measured[0]
    np.testing.assert_allclose(relative, [levels[k] for k in on], atol=0.05)


def test_a_harmonic_switched_off_is_silent():
    measured = harmonic_levels_db(steady(draw_harmonics.synthesize(STATE)), 200.0, 8)
    assert measured[2] - measured[0] < -100


def test_the_phases_change_the_waveform_but_not_the_spectrum():
    spectra, peaks = [], []
    for phases in draw_harmonics.PHASES:
        sound = steady(draw_harmonics.synthesize({**STATE, "levels_db": [0.0] * 30, "phases": phases}))
        spectra.append(harmonic_levels_db(sound, 200.0, 30))
        peaks.append(np.abs(sound.data).max())
    np.testing.assert_allclose(np.array(spectra) - spectra[0], 0, atol=0.01)
    assert max(peaks) / min(peaks) > 3  # cosine is far peakier than Schroeder (draw_harmonics.md, Q4)


def test_switching_one_harmonic_off_leaves_the_others_phases():
    levels = [0.0] * 10
    state = {**STATE, "levels_db": levels, "phases": "random"}
    whole = draw_harmonics.synthesize(state)
    without = draw_harmonics.synthesize({**state, "levels_db": [None, *levels[1:]]})
    fundamental = draw_harmonics.synthesize({**state, "levels_db": [0.0] + [None] * 9})
    # the whole tone is the fundamental plus the rest, each at their own scale
    a, b, c = (sound.data[:, 0] / sound.rms for sound in (whole, without, fundamental))
    combined = b * without.rms * np.sqrt(9) / without.rms + c * np.sqrt(1)
    np.testing.assert_allclose(a * np.sqrt(10), combined, atol=1e-6)


def test_harmonics_above_8_khz_are_left_out():
    state = {**STATE, "f0": 1000.0, "levels_db": [0.0] * 12}
    assert draw_harmonics.heard(state) == 7
    sound = steady(draw_harmonics.synthesize(state))
    spectrum = np.abs(np.fft.rfft(sound.data[:, 0]))
    freqs = np.fft.rfftfreq(sound.n_samples, 1 / FS)
    assert spectrum[freqs > 7500].max() < 1e-6 * spectrum.max()


def test_every_harmonic_off_is_silence():
    sound = draw_harmonics.synthesize({**STATE, "levels_db": [None] * 5})
    assert sound.n_samples == FS and not sound.data.any()


def test_the_one_rms_never_clips():
    # the peakiest sound the tab can make: every harmonic at 0 dB in cosine phase (draw_harmonics.md, Q5)
    state = {**STATE, "f0": 100.0, "levels_db": [0.0] * draw_harmonics.MAX_HARMONICS}
    sound = draw_harmonics.synthesize(state)
    # the page plays the samples, whose steady part is at RMS 1, at PLAYBACK_RMS_DB
    assert steady(sound).rms == pytest.approx(1, abs=1e-6)
    peak_dbfs = draw_harmonics.PLAYBACK_RMS_DB + 20 * np.log10(np.abs(sound.data).max())
    assert -1.05 < peak_dbfs <= -1.0 + 1e-9
    assert draw_harmonics.PLAYBACK_RMS_DB == pytest.approx(-22.07, abs=0.01)


def test_the_page_says_how_loud_to_play_it():
    result = page.handle({"tab": "draw_harmonics", "state": STATE})
    assert result["playback_rms_db"] == pytest.approx(draw_harmonics.PLAYBACK_RMS_DB, abs=0.001)
    assert "playback_rms_db" not in page.handle({"tab": "quilt_sound", "state": {
        "quilt_sound": 1, "sonore": "0.11.0", "duration": 0.5, "fs": FS, "source": "syllables", "segment": 0.06, "seed": 1}})


def test_the_same_seed_gives_the_same_random_phases():
    state = {**STATE, "phases": "random"}
    np.testing.assert_array_equal(draw_harmonics.synthesize(state).data, draw_harmonics.synthesize(state).data)
    assert not np.array_equal(draw_harmonics.synthesize(state).data, draw_harmonics.synthesize({**state, "seed": 2}).data)


@pytest.mark.parametrize("change, message", [
    ({"f0": 20.0}, "'f0'"),
    ({"levels_db": []}, "'levels_db'"),
    ({"levels_db": [0.0] * 65}, "'levels_db'"),
    ({"levels_db": [3.0]}, "'levels_db'"),
    ({"phases": "zigzag"}, "'phases'"),
    ({"seed": -1}, "'seed'"),
    ({"draw_harmonics": 2}, "format"),
])
def test_bad_states_are_refused(change, message):
    with pytest.raises(ValueError, match=message):
        draw_harmonics.check({**STATE, **change})
