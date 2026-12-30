# Adversarial review: docs/design/tabs/bands.md

Reviewer: a fresh Claude agent. It saw the document, the code and data it depends on, and sonore's source, but not the author's reasoning. This is still Claude checking Claude, so the reviewer can share the author's blind spots. It does not replace review by Cho.
Setup: sonore 0.11.0 (installed and pinned `>=0.11,<0.12`), numpy 2.5.3, 4-core Linux container. My scripts are in /tmp/review_bands/. None of them reuses the tab's formula: gain_check.py, window*.py and reject2.py write their own gain and measures. level_iter.py, reject2.py, lowband.py and km5b.py call the tab's `synthesize` on purpose, because they test what the built code does.

Findings are ranked by how much they matter.

## 1. With iterations, the bands' gain is applied twice, so a band's level and its skirts are squared (K4, K2, K-M5)

Claims:
- "What a band is": "Its gain is 1 (times its level) within half the width ... falls along a raised-cosine skirt of 1/6 octave ... reaches a floor of −60 dB."
- K4: "a level in dB per band, −40 to 0".
- K-M5: "After 10 iterations a static 1-octave band rejects 62.5 dB now, 44.4 dB naive and 74.2 dB within".

Code: `_toward_blobs` already multiplies by the gain (`values[:, 1:-1] = gain * rebuilt`). `steps` then calls `band_limit(_toward_blobs(...), bands)`, which multiplies by the gain a second time. `rebuilt` comes from the drawn target, not from the sound, so the first application is not divided out. From the first iteration on, the result carries gain² (gain squared).

Evidence (`python /tmp/review_bands/level_iter.py`). Two half-octave bands at 400 Hz (0 dB) and 3200 Hz (−20 dB), 3 s. Measured as FFT power summed over ±0.2 octave:
```
tones  iterations 0: 0 dB band minus -20 dB band =  19.5 dB
tones  iterations 1: 0 dB band minus -20 dB band =  40.6 dB
tones  iterations 5: 0 dB band minus -20 dB band =  41.0 dB
noise  iterations 0: ... 19.5 dB   iterations 1: 40.7 dB   iterations 5: 41.1 dB
```
At 1/12 octave into the skirt of a 1-octave band, the level relative to inside is −6.1 dB at 0 iterations and −14.8 dB at 5. The floor doubles the same way. `python /tmp/review_bands/reject2.py` (Welch PSD) gives rejection of a static band at 1 kHz, tones: 59–60 dB at 0 iterations, and 68.0 / 81.9 / 103.4 dB at 5 iterations for widths 2, 1 and 1/3 octave. A floor of −60 dB cannot give 82–103 dB, so the 74.2 dB of K-M5 reflects the squared gain, not a band that "holds better". `test_a_bands_level_is_heard...` checks levels only at 0 iterations, so no test catches this.

What should change:
- Either divide out or skip one of the two gains: give `_toward_blobs` the gain-free envelopes and let `band_limit` alone apply the bands, or drop the final `band_limit` inside the loop.
- Add a test that a band's level difference holds at iterations > 0.
- Re-measure K-M5 and K-M5a afterward. The "within" advantage over "naive" in rejection, and maybe in contrast, may change.

## 2. K-M1 measures the measuring filterbank, not the routes; its numbers do not reproduce on sonore 0.11; and K1's "same within about 2 dB" does not follow

Claims:
- K-M1: "All three routes reject about the same: 45–58 dB ... The floor of −60 dB sets the limit; the routes differ by about 2 dB."
- K1: "K-M1 and K-M2 show the three give the same sound to within about 2 dB".

Evidence:
- `python tools/measure_bands.py` on the pinned sonore 0.11.0 prints, for tones: 2 oct "envelopes 52.7 dB subbands 40.1 dB stft 40.0 dB"; 1 oct "53.7 / 43.8 / 43.7"; 1/3 oct "53.5 / 49.5 / 49.4". The document has 54.4/53.7, 51.4/51.2 and 54.3/54.1. Noise at 2 oct gives 52.2/52.5 against the document's 57.7/57.4. On this sonore the chosen route trails the envelopes route by up to 12.7 dB, not "about 2 dB".
- The header says the numbers are from "sonore 0.5.0". The project pins 0.11.
- Measured with a windowed spectrum instead of the script's cosine filterbank over the whole 3 s, the built STFT route reaches the floor on every carrier (`python /tmp/review_bands/reject2.py`, iterations 0): tones 59.1/59.9/60.2 dB, harmonic 64.5/63.5/64.3 dB, noise 59.1/60.0/60.1 dB. The spread of 45–58 dB in the table, and the differences between routes, therefore come from the measuring instrument. `tools/measure_loop.py`'s own 32 ms STFT measure also gives 67.7 dB.
- K-M2, the other half of K1's support, measures only the envelopes and subbands routes: `for route in ("envelopes", "subbands"):` in measure_bands.py. The stft route that K1 chose is never in K-M2.

What should change:
- Replace the rejection measure with a windowed spectrum and re-run on 0.11.
- Add the stft route to K-M2.
- Restate K1's support from those numbers.
- Update the "[measure]" header's sonore version.

## 3. A narrow band below about 200 Hz falls between the STFT's 50 Hz bins, and the sound then fills the whole range (K1, missed case)

Claim, K1: "Its 50 Hz bins are coarse only below about 300 Hz, where a 1/3-octave band spans two or three bins".

Evidence: `so.STFT(..., win_dur=0.02)` has `f[1]-f[0] = 50.0` Hz. `check()` accepts any center from 100 Hz and any width from 1/6 octave. `python /tmp/review_bands/lowband.py` (tab's `band_gain` on the bin grid, and Welch on the tab's output):
```
band 125 Hz, 0.167 oct: largest gain on the 50 Hz bin grid  -60.0 dB; share of output power within the band and its skirts:   9.1%
band 125 Hz, 0.333 oct: largest gain ... -8.4 dB; share 69.5%
band 175 Hz, 0.167 oct: largest gain ... -11.5 dB; share 69.0%
band 300 Hz, 0.167 oct: ... 0.0 dB; share 97.8%
```
In the first case every bin sits at the floor, and `band_limit` normalizes to RMS 1. The result is the whole 100–6400 Hz range at equal level, the opposite of what was drawn. The arithmetic in the claim also differs from what the code does. At 300 Hz, a 1/3-octave flat top spans 300·(2^(1/6)−2^(−1/6)) = 69 Hz, which is 1.4 bins. "Two or three" holds only if the skirts are counted.

What should change: say what happens below about 200 Hz, and choose a remedy:
- a zero-padded or longer STFT at low frequencies;
- sampling the gain as a bin-integrated average instead of at bin centers;
- a minimum width in Hz;
- or refusing such bands.

## 4. Option (c), envelopes, was rejected in a weaker form than the built code itself shows (K1)

Claims:
- "envelopes: ... Exact, but it means writing out `to_sound`'s tones and noise routes in the page's Python (`to_sound` takes no gain), and iterations would pull the result back toward the unbanded target".

Evidence: the built `_toward_blobs` already does the envelopes route through sonore's public API in a few lines: `drawn.to_envelopes(phase=..., quiet=True)`, then `values[:, 1:-1] = gain * rebuilt`, then `(so.TemporalEnvelope(values, ENV_FS, bank) * subbands.tfs()).to_sound()`. The "within" loop also answers the second objection, because it imposes the blobs relative to the gain. Speed does not separate the options either. In my run of measure_bands.py the envelopes route (synthesis included) took 0.40 s at 3 s against 0.77 s for plain synthesis. K-M3's own table has 0.25 against 0.24.

What should change: restate (c) at its strongest. That means the public-API form with the loop's gain-relative iterations. Then decide K1 on what remains: carrying over to recordings, and the measured rejection once finding 2 is fixed.

## 5. K-M5a and K-M5b have no script in tools/; the K-M5 "now" column can no longer be produced

Claims: K-M5a "[measure] The same contrast run to 50 rounds"; K-M5b "[measure] ... harmonic carrier ... at 0, 1, 2, 5 and 10 iterations".

Evidence: `tools/measure_loop.py` has `ITERATIONS = (0, 1, 2, 5, 10)` and carriers `("tones", "noise")`. No file in tools/ prints rounds 20 or 50, or the harmonic iteration numbers (grep for "rounds" and "K-M5b" in tools/*.py finds only a comment in check_page.py). AGENTS.md requires that "Numbers in a design document come from a script in `tools/` ... and name it."

The numbers themselves reproduce with my own driver of the tab's code (`python /tmp/review_bands/km5b.py`):
- harmonic, no bands: 23.0 15.9 17.1 19.6 21.9;
- harmonic, gliding band: 18.8 22.7 23.9 26.0 26.8;
- tones, gliding band, rounds 0/10/20/50: 22.6/27.0/27.6/28.0.

measure_loop's "after" method calls `tab.synthesize({**s, "iterations": n})`, which with bands now runs the "within" loop. Its output rows for "after" and "within" are identical (for example "1 oct at 1 kHz after 25.0 26.5 27.9 29.3 29.8" and "within 25.0 26.5 27.9 29.3 29.8"), and its rejection prints "after 67.7 dB ... within 67.7 dB". So the document's "now" column (25.3, 23.0, ...) and the "62.5 dB now" cannot be produced by any current script.

What should change:
- Add the 50-round and harmonic runs to measure_loop.py.
- Give "now" its own function: `to_sound(iterations=n)`, then `band_limit`.

## 6. Numbers that moved on sonore 0.11 (re-run of the document's own scripts)

- K-M2, "no band": 26.1 in the document, 28.7 now (measure_bands.py, section 2). The other rows match within 0.2.
- K-M5 noise at 0 iterations: 1 oct at 1 kHz is 13.7 in the document and 14.8 now; the gliding band is 14.9 and 15.7. K-M5 "within" at 10, tones: 29.8 against the document's 30.4.
- K-M5 rejection, "within", 10 iterations: 67.7 against 74.2 (measure_loop.py, section 2).
- K-M3 timings: plain 0.77 s, envelopes 0.40 s, stft 0.05 s at 3 s here. These depend on the machine, as the document notes.

The conclusions do not change, but the tables should be re-run on the pinned sonore.

## 7. The K-M5a summary range is wrong

Claim: "With bands, 10 rounds give 85–95% of what 50 do".

Evidence: the gain over round 0, computed from the document's own table, is:
- 1 oct gliding, tones: (26.9−22.5)/(27.9−22.5) = 81%;
- 2 oct gliding, tones: (28.3−20.8)/(29.7−20.8) = 84%;
- the others: 87–95%.

The range is 81–95%. Read as a ratio of dB values instead, it is 96–99%.

What should change: say "81–95% of the gain from round 0" and name the measure.

## 8. Stale names and a page claim the code contradicts

- "Python side": "`blobs.synthesize` ... The gain function and the track interpolation live in `blobs.py`". Also "`blobs._toward_blobs`" in K-M5a. The module is `src/sonore_sketch/draw_modulation.py`, and there is no `blobs.py`.
- "The page draws the strips from the same formula in JavaScript", and order of work step 2: "the page's own gain for the strips". `app/draw_modulation/model.js` says "sonore_sketch.draw_modulation.band_gain is the filter itself; the page only draws where the bands are". `drawBands` in tab.js fills a flat strip of ±width/2 with no skirt or gain. Step 2 is marked built.

What should change: correct the names, and describe the strips as they are drawn.

## 9. K-M6's fit "agrees within about 10 points", but it explains little of the result for static bands

Claim: "a fit of blobs alone plus bands alone agrees within about 10 points".

Evidence: re-running `python tools/measure_dominance.py` reproduces the shares within 1 point. It also prints the fit's residuals, which the document leaves out: 62–75% of the result's norm in all six cells with static bands or the slow glide at depth 0.2, for example "1 oct static at 1 kHz 100% / 91% (70%)". The script's docstring admits it: "its residual is large for static bands". A fit that leaves 70% unexplained supports the share figure only weakly.

What should change: give the residual next to the claim, or drop the fit as support.

## 10. Minor: on K5's reason

K5 says (a) makes "one wider band rather than a 3 dB bump where they cross". That holds where flat tops overlap. Where two bands' skirts just meet, the largest gain dips to −6.0 dB at the crossing, while the power sum dips to −3.0 dB (`python /tmp/review_bands/gain_check.py`). Worth one sentence.

## Checked and held up

- `band_gain` matches an independent implementation of the document's words (flat top, 1/6-octave raised-cosine skirt, −60 dB floor, level, log-frequency interpolation held past the ends, largest over bands): the largest difference over 300 random cases was 5e-12 dB (gain_check.py).
- The skirt reaches −6.0 dB at its middle and −60 dB at 1/6 octave past the flat top.
- K-M4 reproduces: 25.0/25.0, 10.5/22.6 and 14.0/20.9 against the document's 24.8/24.8, 10.5/22.5 and 14.1/20.8.
- K-M5b's harmonic numbers reproduce exactly (km5b.py).
- K-M6's shares reproduce within 1 point.
- The 50 Hz STFT bin spacing is as stated.
- Old links without `bands` stay unbanded (`opened.draw_modulation ?? defaultSection()`, `state.get("bands", [])`).
- The harmonic carrier refuses iterations without bands, both in Python and in the page.
- `python -m pytest -q tests/test_draw_modulation.py`: 45 passed.
