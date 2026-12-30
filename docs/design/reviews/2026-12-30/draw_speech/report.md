# Adversarial review: docs/design/tabs/draw_speech.md

Reviewer: a fresh Claude agent. I had only the document, the Assmann et al. (1994) PDF, the code and the scripts. This is still Claude checking Claude, so it can share the author's blind spots. It does not replace review by Cho.

Setup: sonore 0.11.0 was installed. The document says 0.4.0, but every [check] and [measure] number still reproduces (see "Held up"). Scratch scripts are in /tmp/review_draw_speech/. I edited no repository file.

Findings are ranked by how much they matter. Errors come first; places where the document is out of date come last.

## 1. A gap drawn as "two breakpoints ... with the value 0" does not stay where it was drawn

Claims:
- Data model: "A gap in a formant (sine-wave mode) or in voicing is two breakpoints at the edges of the gap with the value 0, so it stays where it was drawn (M4)."
- D4: "Gaps are explicit pairs of zeros (M4)."

Evidence: M4 itself measured that sonore's silence reaches halfway to the neighboring voiced breakpoints. That still holds with two zeros. I drew a gap from 0.25 to 0.35 s, with voiced 1000 Hz breakpoints at 0.1 and 0.5 s:

```
$ python /tmp/review_draw_speech/m4_gap.py
drawn gap 0.250-0.350 s; silent stretch 0.1776-0.4226 s (0.2450 s)
```

The silence is 2.45 times as long as the gap that was drawn. It starts 72 ms early and ends 73 ms late. The rule only works when a voiced breakpoint sits right next to each zero. The same halfway rule governs `harmonic_complex`, which makes sonore's Klatt voicing source.

What should change: state the rule as it actually behaves. A gap needs each zero paired with a voiced breakpoint a sample or so away (four breakpoints), or the sine-wave function D6 proposes should drop the tone exactly between the zeros. Add a test that measures where the silence starts and ends.

## 2. C1 leaves out two differences between sonore's source and the paper's: a band limit and the phases

Claims:
- C1 title: "sonore's default voicing source is the paper's, minus a small antiresonance."
- C1: "sonore's voiced source is harmonics with amplitudes |RGP(kF0)| followed by a first difference, which is the paper's G(f) R(f)."
- Table: "Missing: Nothing; differences in C1."

**(a) Band limit.** sonore's SS = 1 source is `harmonic_complex`. It fades harmonics between 0.405 fs and 0.45 fs and makes none above that. The document says this in M2, but only for sine-wave carriers. At the paper's 8 kHz, this empties the region around F4:

```
$ python /tmp/review_draw_speech/c1_fade.py      (level re the |RGP| model, F0 = 100 Hz)
fs 8000: 3300 Hz -0.60 dB, 3400 Hz -4.63 dB, 3500 Hz -14.96 dB, 3600-3900 Hz about -250 dB
fs 16000: 7000 Hz -14.96 dB, 7200 Hz and up about -250 dB
```

The paper sums "m" harmonics in its Equation 2 and does not say m stops below Nyquist. Its Figure 1 example runs at 8 kHz with "four formants ... in the range of 0-4 kHz".

**(b) Phase.** The paper takes each harmonic's phase from S(f). Its words are "amplitude (a_k) and phase (φ_k) of the kth harmonic are obtained by computing the magnitude and angle of the complex vector S(f)", and Equation 3 sets "θ(1,k) = φ_k". sonore passes the real-valued |RGP| with the default "cosine" phases (waveforms.py, `phases="cosine"`). So the RGP phase is gone. I compared one period at F0 = 100 Hz, fs = 16 kHz, against impulses through Klatt's RGP followed by a first difference:

```
$ python /tmp/review_draw_speech/c1_phase.py
best normalized correlation over shifts (1 = same shape): 0.513  flipped: 0.764
crest factor (peak/RMS): sonore 2.2  impulses through RGP 3.49
(magnitudes agree to 0.0 dB at 100, 1000, 3000 and 6000 Hz)
```

So C1 checked the magnitude only. The waveform differs from the paper's. There is also a related point the document does not discuss: Equation 3 sets the phase only at i = 1, while sonore's time-domain cascade gives phases that follow moving formants.

What should change: say in C1 and in the table that sonore's source differs from the paper's in its upper band limit (0.45 fs, so 3.6 kHz at 8 kHz) and in its phases (cosine phase against the angle of S). Either measure whether the phase difference matters or label it untested.

## 3. M5's 10 s numbers do not match the source the document cites

Claim (M5): "At 10 s ... the same three cases take 0.94, 0.65 and 0.04 s (warm, sonore's main branch at 451f99a; `../app.md`, M2)."

Evidence: app.md M2's table row reads "Klatt, drawn tracks | ... | 0.936 s | 0.920 s", with 10 s cold and then 10 s warm. So 0.94 is the cold figure; the warm one is 0.92. That table also has no "constant parameters" row and no "sine-wave tones" row, so 0.65 and 0.04 are not in the cited source at all.

What should change: give 0.92 s warm, or say 0.94 is cold. For 0.65 and 0.04, cite where they come from (presumably a `measure_pyodide_latency.py --native` run) or remove them.

## 4. The built F0 floor breaks "synthesized identically" and the F0 form of the voicing gap

Claims:
- Data model: "a file drawn in the app is synthesized identically in Python (D5)."
- D5: "`so.klatt_synthesize(duration, fs, params)` in Python reproduces the app's samples exactly."
- The voicing-gap rule quoted in finding 1.

Evidence: `draw_speech.klatt_params` raises F0 to `F0_FLOOR = 20.0`, and `model.js` `tidyDocument` applies the same floor to every document it opens. Neither appears in the document. Here is a document whose voicing gap is drawn as zeros in F0:

```
$ python /tmp/review_draw_speech/d5_exact.py
direct call, RMS in the F0=0 gap: 2.03e-05
app (F0 floored to 20 Hz), RMS in the gap: 0.594
max |app - direct| over the sound: 25.2
page samples dtype float32  max |page - float64 synth|: 1.19e-07  exactly equal: False
```

The direct call is silent in the gap; the app plays 20 Hz pulses there. The page's samples are also float32, and the repository's own test compares them with `rtol=1e-6`, not exactly.

What should change: document the 20 Hz floor (Cho, 2026-10-05, per the code comment). Say that a voicing gap is drawn in AV (0 dB = off in sonore), not in F0. Say D5's exact match is "`draw_speech.synthesize(document)`, float64, for F0 ≥ 20 Hz".

## 5. The speed measurements leave out low F0, which the page allows

Claims:
- M5/M6 tables, measured with F0 tracks from 90 to 125 Hz.
- "Playback can start when a stroke ends: M6 measures 0.1-0.2 s per second of speech."

Evidence: `harmonic_complex` makes every harmonic that fits below f_max at the lowest voiced F0. Its docstring says "up to the highest that fits below f_max at the lowest voiced F0". The page lets F0 go down to 20 Hz, which means 7200/20 = 360 harmonics against 79 at 90 Hz. I timed the same benchmark with the last F0 breakpoint lowered:

```
$ python /tmp/review_draw_speech/f0_low_speed.py   (load average 13 on 4 cores: use the ratios, not the times)
lowest F0 90 Hz: 1 s 0.364 s, 3 s 1.048 s
lowest F0 20 Hz: 1 s 1.784 s, 3 s 4.735 s
```

That is about 4.5 to 4.9 times slower. Separately, "70 to 80 harmonics below 7.2 kHz" is wrong for the constant-parameter case: at F0 = 110 Hz it is 65.

What should change: give the cost as a function of the lowest F0, or measure the worst case at the 20 Hz floor. Correct the harmonic count.

## 6. D4 / C3 judges fixed time windows by the spline, not by their strongest form

Claims:
- C3: "Breakpoints stretch exactly; splined time windows overshoot."
- D4: "For (a): ... duration change is exact (C3)."

Evidence: the overshoot comes from the cubic spline, not from storing 5 ms windows. If the same windows are stretched with linear interpolation (MATLAB `interp1`), there is no overshoot. At ×1.5 the result is exact. At ×1.3 it errs only because the stretched corner falls between new windows:

```
$ python /tmp/review_draw_speech/c3_linear.py
x1.5: at the new 5 ms windows, max|linear-resampled windows - stretched line| = 2.27e-13 Hz; spline 3.56 Hz; overshoot linear 0
x1.3: ... linear 2.27e-13 Hz at the windows; spline 5.16 Hz
between windows (sample level, 16 kHz): x1.5 2.27e-13 Hz; x1.3 11.5 Hz
```

The recommendation of (a) may well stand. But the fair comparison is breakpoints (exact) against linearly resampled windows (no overshoot, up to 11.5 Hz error at the corners for non-grid stretch factors in this example). Breakpoints against a spline is not that comparison.

What should change: compare against windows with linear resampling as well, and give that number.

## 7. The "schematic spectrogram" is misread

Claim (Interface): "A spectrogram is drawn behind the formant panel: of the current synthesis in SYNTH mode (the paper's 'schematic spectrogram')."

Evidence: the Figure 3 caption says "The 'Schematic Spectrogram' (upper panel) redisplays the formant frequency tracks created in the main figure window". The text adds "its main function is to show the progress of the synthesizer. As each frame is synthesized, a small asterisk appears in the unfilled circles that represent the current frame." So the paper's panel is a progress display of the drawn tracks, not a spectrogram of the synthesized sound.

What should change: drop the equation of the two. The page's spectrogram of the synthesis is a new feature, not the paper's. The summary in "The original (1994) in brief" ("shows a 'schematic spectrogram' as it runs") is fine as worded.

## 8. "Either way" in C1 goes beyond what was checked

Claim (C1): "I could not tell from the paper whether its code differed from Klatt's formula ... Either way the difference from sonore is at most about 3 dB below 3 kHz."

Evidence: the 3 dB bound was computed only for Klatt's formula, where the check prints 3.186 dB at 3 kHz and 16 kHz. If the paper's code differed, as the paper's own word "lowpass filtered" suggests, the difference is unknown. "Either way" does not follow. Also, 3.19 dB at 3 kHz is not "below 3 kHz".

What should change: limit the bound to "if the paper used Klatt's formula", and say "up to 3.2 dB at 3 kHz".

## 9. Small inconsistencies in M1

Claim: "the two phases differ by π (F − F_start) / fs at most, 0.18 rad here, a slowly drifting offset with the same instantaneous frequency. ... (inferred: a constant phase offset of one sinusoid does not change what it sounds like ...)"

Evidence: the trapezoid sum minus the rectangle sum telescopes to exactly π(F(i) − F_start)/fs. The script prints the gap and the bound as identical (0.1767 and 0.1767), so this is an equality, not "at most". Because the offset drifts, the instantaneous frequencies differ by F′(t)/(2 fs). On this track that is about 0.1 Hz (a 3333 Hz/s slope at 16 kHz), not zero. The inference then rests on a "constant" offset, which contradicts "drifting".

What should change: write "equals", give the 0.1 Hz frequency difference, and base the inference on that figure.

## 10. Freehand does not give "the fewest" breakpoints

Claim (Interface): "simplified to the fewest breakpoints within a tolerance in Hz (Ramer-Douglas-Peucker)". The tab's tooltip says the same.

Evidence: RDP is greedy, not minimal. I ran `model.js` `simplify` against an exact dynamic-programming minimum using the same error measure:

```
$ node /tmp/review_draw_speech/rdp_fewest.mjs
random 12-point strokes, tolerance 15 Hz: RDP kept more than the minimum in 84 of 2000
worst: RDP 11 breakpoints, minimum 9
```

Also, on F0's log axis the tolerance is in octaves (0.02), not Hz.

What should change: say "few breakpoints", or "within the tolerance (RDP)".

## 11. M6's latency summary is rounded down and does not meet the document's own threshold

Claims:
- "M6 measures 0.1-0.2 s per second of speech."
- The [estimate] that "about 0.1 s from releasing a stroke to hearing sound feels immediate".

Evidence: the JSON gives 0.127 to 0.222 s for 1 s of drawn speech, and up to 0.484 s for 3 s. That is over 0.2 s per second at the top. By the document's own 0.1 s figure, no drawn case is "immediate".

What should change: write 0.13-0.22 s. Either say that play-on-release is slower than the document's own "immediate" figure, or drop the claim.

## 12. Out of date against the built code (ranked below the errors)

- Status says "Noise sources ... are not built". `model.js` TRACKS has drawable AF and AH (a "noise" panel) and FNZ (in the formants panel), and the example document uses them.
- D1 recommends AF and AH "behind a 'show noise sources' toggle" and nasals "editable as numbers". The built noise panel has no toggle, FNZ is a drawn track, and A1-A6, SS and RD cannot be edited on the page (`withFrication` sets A4-A6, F6 and B6 automatically).
- D10: "The simplification tolerance (Hz) and the snapping tolerance (ms) are settings". The built snapping is a fixed 9 px (`GRAB_PX`). Simplification is a fixed per-track constant, in octaves for log F0.
- Interface: "clicking a track's line or its label selects it". The built code selects by clicking the line (7 px) or a button; labels are not handled.
- Line: "the breakpoints between are replaced by the two ends". On the log F0 axis, `lineSpan` lays several breakpoints.
- "`tracks.py`" is now `src/sonore_sketch/draw_speech.py`.
- sonore 0.4.0 in D5's example and the "Numbers come from" line: the pin is now `sonore>=0.11,<0.12`, and the files carry "0.11.0".
- M5 does not name its script (it is `measure_pyodide_latency.py --native`). The script docstring of `measure_sine_wave_route.py` says "M1-M5", but it holds only M1-M4.
- The 20 Hz F0 floor and the F0 log axis (Cho, 2026-10-05) are not in the document (see finding 4).

## Held up

- C1: the slopes reproduce (-5.182 dB/oct at 8 kHz, -5.384 at 16 kHz), and so do the antiresonance values (0.1205 and 1.018 dB at 8 kHz; 0.3617 and 3.186 dB at 16 kHz). Klatt's antiresonator is the exact inverse of his resonator, so the formula holds. "|RGP(kF0)| then a first difference" matches sonore's `klatt.py`.
- C2: 18.47, 24.7 and 25.18 dB reproduce. The paper does set "the amplitude of the sinusoid ... by the transfer function S(f), evaluated at the center frequency".
- C3: 5.313 Hz overshoot and undershoot reproduce, and so does 2.27e-13 Hz. The paper says "cubic spline interpolation" without naming the spline.
- M1-M4: every number reproduces with sonore 0.11.0 (2.22e-16, 0.1767 rad, -14.96 dB, -308.1 dB, 0 dB, 1.073, 0.09506 s).
- M6: both tables and the totals (15.7 s, 8.6 s) match `docs/design/measurements/pyodide-2026-10-03.json`. "Under a quarter / under half a second" holds (max 0.222 s and 0.484 s).
- M5: "moving formants add only 0.02-0.10 s" is the right arithmetic from its own table. My profile agrees that the voiced source dominates the time, but the drawn case also moves F0 and AV, so the difference cannot be attributed to the formants alone.
- The summary of the 1994 paper matches it: the three programs, point/line draw with the left and right buttons and middle/Escape, 5 ms `nmspf`, the command-line scaling and spline stretch, MAT and ASCII saves, the cepstral F0 and sliding-RMS AV seeds, the 200 ms neutral vowel, the 30 Hz drop rule, Equations 1-3, and the 8 kHz default.
- The D5 test exists: `test_document_gives_the_same_samples_as_a_direct_call` passes, and `tests/test_draw_speech.py` gives 16 passed. Time stretch scales breakpoint times exactly (`model.js` `stretch`).
