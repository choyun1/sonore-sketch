# Adversarial review: docs/design/tabs/draw_voice.md

Reviewer: a fresh Claude agent, given only the document, the code it names and sonore's source. This is still Claude checking Claude: it can share blind spots with the author and does not replace Cho's review. No repository file was edited. Scratch scripts are in /tmp/review_draw_voice/.

Findings are ranked by how much they matter.

## 1. "Take the source" always gives a breathiness of about 0, whatever the voice (serious: S6's design, and what the page does)

**Claim.** S6 (b): "the sound's F0 and its power-weighted noise share become the two lines". As built: "The breathiness is taken from the voiced windows only ... within 0.02". The code is `so.band_aperiodicity(sound, contour).bands([0.0, sound.fs / 2], envelope=envelope)` in `measure_steps`.

**Evidence.** I drew the starting voice on a steady 130 Hz with a flat noise share of 0.001, 0.05, 0.25 and 0.5, synthesized it with `draw_voice.synthesize`, and measured it back through `draw_voice.measure_steps`. Command: `cd /home/user/sonore-sketch && python /tmp/review_draw_voice/breathy.py`

    drawn share 0.001: taken share median 0.0000, 10-90% 0.0000-0.0000
    drawn share 0.05: taken share median 0.0000, 10-90% 0.0000-0.0000
    drawn share 0.25: taken share median 0.0001, 10-90% 0.0000-0.0003
    drawn share 0.5: taken share median 0.0002, 10-90% 0.0001-0.0006

A voice that is half noise comes back as 0.02% noise. The page's own default source shows the same thing. `page.handle({"tab": "draw_voice", ..., "measure": True})` on the Draw speech example (`/tmp/review_draw_voice/breathy3.py`) gives `breathiness max 0.0071 median 0.0` over 71 voiced windows.

**Cause.** sonore's `band_aperiodicity` docstring says the bands are "centered every 3 kHz from 3 to 15 kHz where its 6 kHz window fits below Nyquist", and across frequency the share is "Linear in dB from -60 dB at 0 Hz through the band values". At 16 kHz there is one band, at 3 kHz. Below 3 kHz, where nearly all of a vowel's power is, the share is interpolated up from -60 dB. Weighting by power therefore picks out those near-zero values (`/tmp/review_draw_voice/breathy2.py`):

    share 0.5: D4C share at 500 Hz median 0.0000, 1500 Hz 0.0010, 3000 Hz 1.0000
      unweighted 0-8k: 0.6512  power-weighted: 0.00025

The test that should catch this, `test_a_drawn_voice_measured_gives_back_its_pitch_voicing_and_filter`, only asserts `median(breathiness) < 0.3` for a voice drawn at 0.05, so it passes.

**What should change.** S6 should measure the round trip from drawn breathiness to taken breathiness and choose a summary that gives it back. One candidate is the share at or above the D4C band center, or an unweighted average. The document should also say that D4C at 16 kHz has a single 3 kHz band, which by itself limits what a "noise share" from it can mean. Until that is done, the document should not imply that Take the source carries over breathiness. A test should check that a drawn share of 0.25 comes back near 0.25.

## 2. V4, V5 and S6's timing were measured on sonore 0.8.0; the page pins 0.11, and V4 no longer reproduces (changes a number S6 relies on)

**Claim.** "How the claims are verified": "runs sonore 0.8.0". V4: "the Draw speech tab's sound (0.6 s) takes 0.51 s for `f0_track` ... the syllable train (2 s) 1.17 ... `f0_track` is most of it, about 0.6 s per second of sound, so 30 s would take about 18 s natively and 25 to 30 s in the browser". S6 repeats "V4: about 25 to 30 s in the browser for 30 s". V5: "95% of time windows and within 0.2 cents (median; 6.2 cents nine times in ten)".

**Evidence.** pyproject.toml has `dependencies = ["sonore>=0.11,<0.12"]`, and the installed sonore is 0.11.0. Command: `OMP_NUM_THREADS=1 python tools/measure_draw_voice.py` (full output in /tmp/review_draw_voice/measure.txt), plus two more runs pinned to one core with `taskset -c 2`:

    Draw speech (0.6 s): f0_track 0.144 / 0.200 / 0.236
    syllables (2 s):     f0_track 0.546 / 0.526 / 0.648, harmonic residual 12.3 / 12.8 / 11.0
    == 5. voicing agrees in 98% of windows; F0 median 0.2 cents, 90th percentile 7.1 cents

sonore's CHANGELOG (0.10.0) says why: "`f0_track` and `F0TrackStream` run about twice as fast". `f0_track` now takes about 0.26 to 0.32 s per second of sound, not 0.6. By the document's own method, 30 s is about 8 to 10 s natively, not 18 s. Most other parts reproduce exactly on 0.11 (see the last section).

**What should change.** Rerun the script on the pinned sonore. Update the version line, V4 and its estimate, S6's "25 to 30 s", V5 (98%, 7.1 cents) and the harmonic residual time (about 11 to 13 s, not 6.4 s).

## 3. The document says sonore blends moments "linearly in power"; sonore blends them in dB (wording, but it misdescribes what is heard)

**Claim.** "What sonore provides": "`so.SpectralEnvelope(power, t, f, fs=)` ... reads power linearly in time and in dB over frequency."

**Evidence.** `_GridView.__call__` in sonore/views/spectral_envelope.py interpolates the log in both directions:

    log_values = self._log()
    ...
    return np.exp(at_freqs[:, :, t_lower] * (1 - t_weight) + at_freqs[:, :, t_upper] * t_weight)

Numerically, halfway between 0 dB and -20 dB the envelope reads -10.0 dB. Linear power would give -3.0 dB:

    python -c "import numpy as np, sonore as so; e=so.SpectralEnvelope(np.array([[[1.0,0.01]]]).reshape(1,1,2).repeat(2,axis=1),[0,1],[100,200]); print(10*np.log10(e([0.5],[150])[0,0,0]))"
    -9.999999999999998

The built code is right and the document is wrong. `curveAt` in model.js says "linear in dB between moments", and `test_the_filter_blends_between_moments` asserts "halfway, in dB". So `addMoment`'s "its curve what was heard there" holds.

**What should change.** Change "linearly in time" to "linearly in dB over time and frequency", here and in "The sound" ("read by sonore linearly in time between moments").

## 4. A measured unvoiced run loses its last 5 ms window when taken, and a one-window run disappears (minor, built code against the "As built" text)

**Claim.** As built: "each unvoiced run becomes 0 at its first and last window."

**Evidence.** `pitchAt` and `draw_voice.pitch` read a 0 breakpoint followed by a voiced one as voiced from the 0 breakpoint on. Command: `node /tmp/review_draw_voice/taken.mjs`

    f0 windows [...,120, 0, 120,...] -> line [[0,120],[0.02,120],[0.025,0],[0.03,120],[0.05,120]]
    pitch at the measured-unvoiced window t=0.025: 120
    two unvoiced windows (0.02, 0.025) -> pitch [0, 120] at [0.02, 0.025]

Python agrees: `draw_voice.pitch` on that line returns 120 at every 5 ms grid time. So a taken unvoiced run is heard one window shorter than measured, and a single unvoiced window is not heard at all.

**What should change.** Either end each unvoiced run with a 0 at the next window's time (minus a margin), or say in the document that taken unvoiced runs lose their last window.

## 5. S3 drops "nine times in ten" from V3 (wording)

**Claim.** S3: "48 keeps a measured envelope (S6) to within 1.5 dB."

**Evidence.** V3's own table, which reproduces exactly: "48 | 0.26 | 1.45 | 7.0 dB". 1.45 dB is the 90th percentile, and the maximum is 7.0 dB.

**What should change.** "to within 1.5 dB nine times in ten (7 dB at worst)".

## 6. Smaller points of wording

- **V5's measure is not what the sentence says.** V5 says "voiced where the original was in 95% of time windows". The script computes `np.mean((contour > 0) == (f0_again > 0))`, which counts agreement in both directions, unvoiced windows included. Say "voicing agrees in N% of windows".
- **The measured drawing is not quite the built starting drawing.** "How the claims are verified" says the measured voice is S5's starting drawing. The script's `resonances_db` slopes -6 dB per octave from 100 Hz everywhere. The built `vowelLevel` is flat below 200 Hz, and its points are rounded to 0.1 Hz. This does not move V2: with the built example curves through `draw_voice.synthesize` I get the same table (/a/ 0.3, 1.1 / 0.3, 2.8; /i/ 0.3, 1.0 / 0.3, 2.9; /u/ 0.3, 1.0 / 0.3, 2.0; `/tmp/review_draw_voice/v2built.py`). Saying so would make the claim exact.
- **V1's browser estimate uses the weaker of app.md's two figures.** It uses the factor of 1.3 to 1.7 from app.md M2, which app.md labels "one call, two different machines". app.md also has a headless-Chromium table at 30 s ("Draw speech | 1.0 s | 2.9 s"), which against M2's native Klatt rate (about 0.93 s per 10 s) puts the factor near 1.0 at 30 s. The estimate could cite both.

## Checked and held up

- V2 table: reproduces exactly on sonore 0.11 (all six cells).
- V2's CheapTrick round trip (median 1.3 dB, 90th percentile 29 dB): reproduces (1.26, 29.34).
- The F0 gap level with an aperiodicity given (RMS 0.009 against 0.19): reproduces (0.009, 0.190).
- V3 table: reproduces exactly at all six point counts.
- The harmonics' fade from 0.9 of 7.2 kHz (6.48 kHz): matches `_FADED_FROM = 0.9` and `f_max = 0.45 * fs` in sonore/sources/source_filter.py.
- Noise share where F0 is 0 when an aperiodicity is given: matches sonore, which uses `aperiodicity.data ** 2` as is; `parts()` sets the share to 1 there.
- Aperiodicity ratio as the square root of the share: matches sonore's docstring ("its square the noise share").
- `Aperiodicity.bands(..., envelope=)` is power-weighted, as the document says (the problem in finding 1 is D4C's single band, not this description).
- Quarter semitone as 1/48 octave in `TAKEN_PITCH_TOLERANCE`: correct.
- The cascade resonance magnitude in `vowelLevel` against the script's complex `h`: the same formula.
- The ERB-number formula and `points()` in Python and JS: the same; the example's `f` equals `draw_voice.points()` (tested).
- `pitch()` and `pitchAt()` hold a voiced pitch up to a 0 breakpoint: they agree, and the test passes.
- V1's synthesis times: in range in my three runs (30 s, 1024-point grid: 4.5 to 9.8 s on a loaded 4-core machine). Too noisy to confirm or refute "much the same with 512 or 1024".
- tests/test_draw_voice.py (18 passed) and tests/js/draw_voice.test.mjs (14 passed): both pass.
