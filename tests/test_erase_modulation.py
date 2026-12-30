import base64
from pathlib import Path

import numpy as np
import pytest
import sonore as so

from sonore_sketch import erase_modulation, page, shared, sources

STATE = {
    "erase_modulation": 1, "sonore": "0.11.0", "duration": 1.0, "fs": 16000, "source": "syllables", "carrier": "source",
    "iterations": 1, "seed": 1, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
    "columns": erase_modulation.COLUMNS, "rows": erase_modulation.ROWS, "floor_db": erase_modulation.FLOOR_DB, "levels": erase_modulation.EXAMPLE_LEVELS,
}


def band_power(spectrum, rates, densities=(0, 4)):
    r = (np.abs(spectrum.w_t) >= rates[0]) & (np.abs(spectrum.w_t) <= rates[1])
    d = (spectrum.w_f >= densities[0]) & (spectrum.w_f <= densities[1])
    return 10 * np.log10(np.mean(10 ** (spectrum.level[np.ix_(d, r)] / 10)))


def test_the_grid_is_the_designs():
    # erase_modulation.md, E4: 16 columns an octave each side from 1 to 64 Hz, a center column, 0-6 cyc/oct in 0.125 steps
    rates = erase_modulation.column_rates()
    assert rates.size == 193 and rates[96] == 0
    assert rates[97] == pytest.approx(2 ** (0.5 / 16)) and rates[-1] == pytest.approx(64 * 2 ** (-0.5 / 16))
    np.testing.assert_allclose(rates[:96], -rates[97:][::-1])
    assert erase_modulation.row_densities()[-1] == pytest.approx(6 - 0.0625)


def test_the_gain_reads_the_mask_with_its_mirror_image():
    g = erase_modulation.gain(STATE)  # keep below 4 Hz
    assert g(0.3, 2.0) == 1 and g(3.5, 0.0) == 1 and g(-3.5, 1.0) == 1
    assert g(5.0, 0.0) == 0 and g(-20.0, 3.0) == 0 and g(200.0, 1.0) == 0
    down = {**STATE, "levels": erase_modulation.encode(erase_modulation.remove_sweeps("down"))}
    g = erase_modulation.gain(down)
    assert g(8.0, 2.0) == 0 and g(-8.0, 2.0) == 1
    # a cell at negative density is its mirror's: (-8, -2) is (8, 2), a downward sweep
    assert g(-8.0, -2.0) == 0 and g(8.0, -2.0) == 1


def test_a_partial_cut_is_an_amplitude_gain():
    cut = np.full((erase_modulation.ROWS, erase_modulation.COLUMNS), 20.0)
    g = erase_modulation.gain({**STATE, "levels": erase_modulation.encode(cut)})
    assert g(10.0, 1.0) == pytest.approx(0.1)


def test_keeping_slow_rates_removes_the_fast_ones():
    # erase_modulation.md, E-M3: removing every rate above 4 Hz leaves much less power at 6-40 Hz
    state = {**STATE, "duration": 2.0, "iterations": 5}
    sound, spectrum = _run(state)
    assert band_power(spectrum, (6, 40)) - band_power(erase_modulation.analyze(sound, state), (6, 40)) > 8


def test_doing_nothing_gives_the_source_back():
    # erase_modulation.md, E-M2: an unedited spectrum on the source's own fine structure rebuilds it
    state = {**STATE, "iterations": 0, "levels": erase_modulation.encode(np.zeros((erase_modulation.ROWS, erase_modulation.COLUMNS)))}
    sound, _ = _run(state)
    original = sources.source(state)
    x, y = original.data[:, 0], sound.data[: original.n_samples, 0]
    assert np.corrcoef(x, y)[0, 1] > 0.95


@pytest.mark.parametrize("carrier", ["tones", "noise"])
def test_other_carriers_are_seeded(carrier):
    state = {**STATE, "carrier": carrier, "iterations": 0}
    np.testing.assert_array_equal(erase_modulation.synthesize(state).data, erase_modulation.synthesize(state).data)


def test_the_speech_source_is_the_speech_tabs_sound():
    speech = {"mode": "klatt", "params": {"F0": 120, "AV": [[0, 0.05, 0.95, 1.0], [0, 60, 60, 0]], "F1": 500}}
    state = {**STATE, "source": "draw_speech", "draw_speech": speech}
    direct = so.klatt_synthesize(1.0, 16000, {"F0": 120.0, "AV": ([0, 0.05, 0.95, 1.0], [0, 60, 60, 0]), "F1": 500.0}, rng=0)
    np.testing.assert_array_equal(sources.source(state).data, direct.data)


def test_a_recording_is_cut_or_padded_to_the_duration_and_resampled():
    tone = np.sin(2 * np.pi * 440 * np.arange(8000) / 8000)  # 1 s at 8 kHz
    pcm = base64.b64encode(np.round(tone * 32767).astype("<i2").tobytes()).decode()
    state = {**STATE, "duration": 1.5, "source": "file", "recording": {"name": "a.wav", "fs": 8000, "pcm16": pcm}}
    sound = sources.source(state)
    assert sound.fs == 16000 and sound.n_samples == 24000
    assert np.all(sound.data[16100:, 0] == 0)
    assert np.max(np.abs(sound.data[:16000, 0])) == pytest.approx(1, abs=0.02)


def test_a_link_without_the_recording_says_to_open_it_again():
    with pytest.raises(ValueError, match="open the file again"):
        sources.source({**STATE, "source": "file"})


def test_a_page_document_gives_the_edit_state_its_source():
    tracks = {"mode": "klatt", "params": {"F0": 120}}
    section = {k: v for k, v in STATE.items() if k not in ("erase_modulation", "sonore", "duration", "fs")}
    document = {"app": "sonore-sketch", "version": 3, "sonore": "0.11.0", "duration": 1.0, "fs": 16000, "tab": "erase_modulation",
                "draw_speech": tracks, "erase_modulation": {**section, "source": "draw_speech"}, "recording": {"name": "x", "fs": 16000, "pcm16": ""}}
    state = page.tab_state(document)
    assert state["draw_speech"] == tracks and "recording" not in state
    state = page.tab_state({**document, "erase_modulation": {**section, "source": "file"}})
    assert state["recording"]["name"] == "x" and "draw_speech" not in state


def test_the_page_result_holds_the_source_and_result_spectra_and_the_clipping():
    result = page.handle({"tab": "erase_modulation", "state": {**STATE, "iterations": 0}})
    for key in ("source_modulation", "modulation"):
        picture = result[key]
        assert len(picture["data"]) == picture["n_densities"] * picture["n_rates"]
        assert picture["rate_first"] == pytest.approx(-64, abs=1.01) and picture["density_step"] > 0
    # a hard cut at 4 Hz needs envelopes below zero (erase_modulation.md, E-M5: 15-31%)
    assert 0.05 < result["clipped"] < 0.5
    unedited = page.handle({"tab": "erase_modulation", "state": {**STATE, "iterations": 0, "levels": erase_modulation.encode(np.zeros((erase_modulation.ROWS, erase_modulation.COLUMNS)))}})
    assert unedited["clipped"] == 0


def test_the_clipping_warning_is_read_and_others_pass_on():
    import warnings

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        warnings.warn("12.5% of the rebuilt envelope values were below zero and were clipped")
        warnings.warn("something else")
    with pytest.warns(UserWarning, match="something else"):
        assert erase_modulation.clipped_fraction(caught) == 0.125


@pytest.mark.parametrize(
    "change, message",
    [({"source": "radio"}, "'source'"), ({"carrier": "harmonic"}, "'carrier'"), ({"iterations": 21}, "'iterations'"),
     ({"columns": 192}, "193 columns"), ({"levels": "AAAA"}, "deflated")],
)
def test_bad_states_say_what_is_wrong(change, message):
    with pytest.raises(ValueError, match=message):
        erase_modulation.check({**STATE, **change})


def _run(state):
    work = erase_modulation.steps(state)
    fractions = []
    while True:
        try:
            fractions.append(next(work)[0])
        except StopIteration as done:
            assert fractions == sorted(fractions) and fractions[-1] == 1
            return done.value[:2]


def test_the_clipping_note_is_the_first_synthesis_whatever_the_iterations():
    # issue #132: the note gives the first synthesis's clipping, and the page says
    # so; the iterations clip quietly (14% shown at 3 s, 22% after five)
    first = shared.finish(erase_modulation.steps({**STATE, "duration": 3.0, "iterations": 0}))[2]
    after = shared.finish(erase_modulation.steps({**STATE, "duration": 3.0, "iterations": 2}))[2]
    assert first == after > 0.05
    tab = (Path(__file__).resolve().parents[1] / "app" / "erase_modulation" / "tab.js").read_text()
    assert "in the first synthesis" in tab


def test_the_tones_carrier_keeps_the_sources_timing():
    # Cho, 2026-12-30 (#133): tones replace only the fine structure. With nothing
    # erased, the result's envelopes follow the source's (tools/measure_tones_timing.py:
    # 0.906 at 0 iterations, where a random modulation phase gave 0.358)
    blank = erase_modulation.encode(np.zeros((erase_modulation.ROWS, erase_modulation.COLUMNS)))
    drawing = {**STATE, "duration": 2.0, "carrier": "tones", "iterations": 0, "levels": blank}
    bank = so.cosine_filterbank(f_lo=100, f_hi=6400, spacing=1 / 4, scale="octave")
    source = bank.analyze(erase_modulation.source(drawing)).envelopes(fs=100).data.mean(axis=2)
    made = bank.analyze(erase_modulation.synthesize(drawing)).envelopes(fs=100).data.mean(axis=2)
    n = min(len(source), len(made))
    assert np.corrcoef(source[:n].ravel(), made[:n].ravel())[0, 1] > 0.8
