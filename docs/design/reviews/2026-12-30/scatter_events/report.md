# Adversarial review: docs/design/tabs/scatter_events.md

Reviewer: a fresh Claude agent, given only the document, its code, sonore's source and the scripts. This is Claude checking Claude: it can share blind spots with the author and does not replace Cho's review.
Setup: sonore 0.11.0, numpy 2.5.3, 4-core Linux container. Scratch scripts are in /tmp/review_scatter_events/. No repository file was edited.

## Findings, most important first

### 1. Most "[measure]" numbers after the first build come from no named script
**Claim** ("How the claims are verified"): "Every number is tagged **[measure]** (printed by `tools/measure_scatter_events.py` ...)".
**Evidence:** `tools/measure_scatter_events.py` prints only V1 (render plus `TextureStats.measure`), V2 (the sparsity curve) and V3 (impact centroids). It does not print any number in "As built", "Changes after the first build" or "One window for every modulation rate". That includes: 29.7 s becoming 1.3 s; "63 s became 14 s ... 62 s became 4.7 s"; "0.3 to 0.7 s"; "1.9 to 2.1 s"; "0.22 s"; "6 of 28 bands"; "4 Hz was valid from 0.38 to 2.62 s"; "±0.3 s" and "±0.14 s"; "166 Hz, is 72 Hz wide". AGENTS.md requires that "Numbers in a design document come from a script in `tools/` ... and name it." Some of these numbers are pinned by tests (the window rates, the 0.5 to 2.5 s validity, no invalid band cells, the 0.15 dB match), but the timings, the blur widths and the gallery-bank U-shape numbers have no source. I could not check "±0.3 s / ±0.14 s" at all, because the document does not define the measure: half a 1 s Hann window's FWHM is 0.25 s, and the two values are not in the 2:1 ratio of the windows (0.3 versus 0.14).
**Change:** extend the measure script, or add one, to print these numbers. Name it at each claim, and define "blurred over ±x s".

### 2. "Tonal copies match the resampled ones within 0.15 dB" holds only away from Nyquist
**Claim** (Changes after the first build, "Each copy is made at its own pitch"): "Tonal copies match the resampled ones within 0.15 dB (tests/test_scatter_events.py)".
**Evidence:** the test covers only a 2 to 6 kHz chirp, a 1 kHz pip and a 300 Hz harmonic complex. The frequency slider goes up to 7500 Hz. `python /tmp/review_scatter_events/nyq.py` gives the power of one copy relative to the unshifted event:
```
7000 Hz +100 cents -> 7416 Hz: made -0.0 dB, resampled -0.9 dB
7400 Hz +100 cents -> 7840 Hz: made -0.0 dB, resampled -3.9 dB
7400 Hz -1200 cents -> 3700 Hz: made +0.0 dB, resampled -0.8 dB
7000 Hz +300 cents -> 8324 Hz: made -295.7 dB, resampled -12.5 dB
```
In `power.py`, a harmonic complex at 1 kHz with 30 harmonics at +500 cents differs by 1.16 dB. The cause is twofold. sonore's sinc rolls off above about 0.42 fs (its docstring says "above that the sinc rolls off"). The tab, meanwhile, keeps a pure tone or chirp up to fs/2 at full level, but cuts harmonics and noise at 0.45 fs. So the tab's three events do not even share one ceiling. The made copies are probably the cleaner ones, but the claim as written goes beyond what was tested.
**Change:** state the range the claim was tested over (or test near 7 to 8 kHz), and give the difference near Nyquist. Either use one ceiling for every event, or say why they differ.

### 3. Parts of three slider ranges do nothing
**Claim** (E2): impact "lowpass cutoff (300 Hz to 8 kHz; V3)"; noise burst "by default 100 Hz to 7.5 kHz".
**Evidence:** the code caps the impact's cutoff and the noise band's top at 0.45 fs = 7200 Hz. `python /tmp/review_scatter_events/cap.py`:
```
impact 7200 vs 8000 identical: True
noise high 7200 vs 7500 identical: True
noise 7300-7500 max abs: 0.0
synth rms 0.0
```
So the default noise band is really 100 Hz to 7.2 kHz, and the top of the Cutoff slider (7.2 to 8 kHz) does nothing. A noise band with its lowest frequency at 7200 Hz or more renders silence, with no error and no message. `check()` and model.js accept it, and `synthesize` returns an all-zero sound.
**Change:** either bring the ranges down to 7200 Hz (and the default `noise_high` with them), or say in the document and the tooltips that the top is capped. Refuse a noise band that lies wholly above the cap, or say why it is allowed.

### 4. The speed table (V1/V2) measures a pipeline the tab no longer runs, and does not reproduce
**Claim** (V1, V2): render plus `TextureStats` statistics of 0.24 to 0.60 s, and "1.95 to 2.43 s" for the curve.
**Evidence:** `python tools/measure_scatter_events.py` (44 s wall time) gives statistics of 0.52 to 0.96 s, and a curve of 6.94, 7.70, 4.20 and 3.76 s per event. That is up to 3 times the document's numbers on a 4-core container like the one described. The tab now computes `ModulationSpectrogram`, not `TextureStats` (E7 is superseded), so V1 and V2 no longer describe what the page waits for. The main speed number the page does depend on today, render plus modulation spectrogram, is in no script. My own run (`speed.py`) at 3 s, 100/s and 600 cents: 0.35 to 0.65 s, which agrees with the document's "0.3 to 0.7 s".
**Change:** mark V1 and V2 as superseded, record the machine and versions with the numbers, and make the script print the current pipeline's times.

### 5. Missed case: the noise burst with a wide pitch spread at the default 2 s
**Claim:** "1000/s with 500 ms chirps and 1200 cents took 29.7 s for 2 s of sound ... 1.3 s for those 2 s".
**Evidence:** `speed.py` reproduces the chirp (made 1.2 s, resampled 30.1 s). At the same settings the noise burst takes 4.2 s natively for 2 s of sound (resampled 22.0 s), so about 5 to 7 s in the browser by app.md's factor. The document quotes the noise burst only at 30 s ("63 s became 14 s"; I measured 85.5 s and 9.8 s). The slowest case at the page's default length is therefore about 3 times the one the document quotes.
**Change:** give the slowest event at the default duration.

### 6. Short sounds: the stated rate ranges are off
**Claim** (One window for every modulation rate): "0.6 s: rates 10 to 64 Hz".
**Evidence:** `python /tmp/review_scatter_events/mod.py`:
```
0.05 rates 64.0 to 64.0
0.1  rates 60.0 to 60.0
0.6  rates 10.0 to 60.0  valid (0.1, 0.5)
2.0  rates 3.0 to 63.0   valid (0.34, 1.66)
3.0  rates 2.0 to 64.0   valid (0.5, 2.5)
```
The rates lie on a grid of k/window, so with a 0.2 s window the top rate is 60 Hz, not 64. Under about 0.2 s, the picture has one or two rates. The page's hint says "up to 64 times a second", which is not exact for most durations. At the default 2 s, a third of the pooled picture (0.34 s at each end) is gray; the document gives only the 0.6 s and 3 s cases.
**Change:** correct the 0.6 s line to 60 Hz, and mention the default 2 s case and the very short ones.

### 7. Small numeric slip in V3
**Claim** (V3): "900 to 1000 Hz at 2 kHz".
**Evidence:** the script prints 1022 Hz for a 30 ms decay at a 2 kHz cutoff (and 321 Hz against "270 to 320" at 500 Hz).
**Change:** write "900 to 1020 Hz" and "270 to 320 Hz", or round the stated ranges outward.

## Checked and held up
- Noise and impact copies made at their own pitch match the resampled power in expectation, within 0.3 dB away from the 0.45 fs cap and within 0.8 dB near it (`power_avg.py`, 200 draws each). The `1/sqrt(ratio)` scaling is right.
- "Without a pitch spread the sound is unchanged": with one distinct cent value, sonore calls `event(1.0)`, which is `_event(knobs)`.
- sonore's `event_train` makes each distinct cent value once, with a windowed sinc widened going up, as the document says.
- The 1000/s, 500 ms, 1200-cent chirp timing reproduces: 30.1 s down to 1.2 s (document: 29.7 to 1.3); at 30 s, 62.6 to 5.0 s (document: 62 to 4.7).
- The window is a third of the sound, at most 1 s: 2 to 64 Hz at 3 s, valid from 0.5 to 2.5 s; 10 Hz lowest at 0.6 s, valid from 0.1 to 0.5 s.
- The lowest kept band is 165.6 Hz with a 71.8 Hz -3 dB width, so no rate up to 64 Hz is marked invalid by band width.
- Ding et al. (2017) abstract: "broad but well-separated peaks around 5 and 2Hz" for speech and music. The citation is right.
- The regularity tooltip: the coefficient of variation of a gamma with shape k is exactly 1/√k.
- Old `events` ids map to `scatter_events` (page.py line 41).
- Impact length: eight time constants, at least 50 ms (test passes).
- `pytest tests/test_scatter_events.py`: 46 passed. `node --test tests/js/scatter_events.test.mjs`: 10 passed.
