# Adversarial review: docs/design/tabs/draw_harmonics.md

Reviewer: a fresh Claude agent, so this is Claude checking Claude, and it can share the author's blind spots. Scratch scripts are in /tmp/review_draw_harmonics/. No repository file was edited. I found no serious problem: no number the page shows is wrong, and no decision depends on a broken number. The findings are ranked by how much they matter.

## 1. H6 gets the comparison with Scatter events backwards

- **The document's claim (H6):** "It is about as loud as Match a texture and 2 dB quieter than Scatter events' start (Q5)".
- **Evidence:** `OMP_NUM_THREADS=1 python tools/measure_draw_harmonics.py`, section 5, prints `match_texture -22.6` and `scatter_events -24.0`. Q5 itself says Scatter events is at "-24.0 dBFS". The tab plays at -22.1 dBFS, so it is 1.9 dB **louder** than Scatter events' start, not quieter.
- **What should change:** write "about 2 dB louder than Scatter events' start", or drop that part of the sentence.

## 2. "Up to 13.5 dB" understates how far the phase moves the peak within this tab's range

- **The document's claims:** H6 says "the waveform's peak moves by up to 13.5 dB (Q4)", and option (a) says "a jump in loudness of up to 13.5 dB". The comment above `PLAYBACK_RMS_DB` in `src/sonore_sketch/draw_harmonics.py` says the same ("up to 13.5 dB higher").
- **Evidence:** Q4 measured only 30 harmonics at 200 Hz. The tab allows 64 harmonics. `python /tmp/review_draw_harmonics/spread.py` runs the built `synthesize` on every shape from `model.js`, at 100 Hz with 40 and 64 harmonics and at 50 Hz with 64. It gives a peak spread across the six phase presets of 16.4 dB for Flat with 64 harmonics (cosine 21.1 dB against Schroeder+ 4.6 dB), and 15.8 dB for "No fundamental" with 64 harmonics.
- **What should change:** say "13.5 dB with 30 equal harmonics, and up to about 16.4 dB with the tab's 64". The decision itself is unchanged; the larger number makes the case for (b) stronger.

## 3. The Q5 bound fails at short durations; audio.js still keeps the sound from clipping

- **The document's claims:** Q5 says "So played at an RMS of -22.1 dBFS, every sound this tab can make stays under -1 dBFS, whatever its levels and phases". As built says "so the bound of Q5 holds for the samples played", and also "nothing passes -1 dBFS at the one RMS".
- **Evidence:** `sqrt(2N)` bounds the crest factor against the RMS of a whole number of periods. sonore normalizes RMS over the samples it makes. The page's shortest duration is 0.05 s (`MIN_DURATION` in `app/draw_speech/model.js`), which is only 2.5 to 5 periods at 50 Hz. `python /tmp/review_draw_harmonics/short.py` runs the built `synthesize` with 64 equal harmonics in cosine phase at fs = 16000 and reports the peak at `PLAYBACK_RMS_DB`:
  - 50 Hz, 0.0595 s: -0.61 dBFS
  - 50 Hz, 0.0599 s: -0.64 dBFS
  - 50 Hz, 0.0795 s: -0.71 dBFS
  - 50 Hz, 0.0995 s: -0.77 dBFS
  - 50 Hz, 2.0 s and 2.019 s: -1.00 and -0.99 dBFS

  So the bound is exceeded by up to 0.4 dB. Nothing clips, because `toPlayback` in `app/audio.js` takes `Math.min(10 ** (rmsDb / 20), atPeak)`. The cost is that these sounds play at a peak of -1 dBFS, up to 0.4 dB quieter than the one RMS. `test_the_one_rms_never_clips` checks only 1 s at 100 Hz, a whole number of periods, so it cannot catch this.
- **What should change:** limit the claim to whole periods or durations of about 0.1 s and more. Alternatively, say that `app/audio.js` falls back to the -1 dBFS peak when the bound fails, and test one short-duration case.

## 4. H6 does not consider its strongest alternative, which the built code nearly is

- **The document's claim (H6):** the options are (a) peak-normalized, (b) one RMS at -22.1 dBFS, and (c) cosine phase only. A gain computed from the levels is rejected because "would make loudness jump when a bar moves".
- **Evidence:** the built `toPlayback` already plays at the requested RMS unless that would pass a -1 dBFS peak. That allows an option (d): ask for a higher RMS, such as the other tabs' typical -16 to -19 dBFS (Q5), and let the peak rule cut in only for the peakiest settings. `python /tmp/review_draw_harmonics/crest.py` covers 126 shape-and-phase cases (21 shape settings from `model.js` times 6 phases) at 2 s:
  - The median crest factor is 7.9 dB. At -22.1 dBFS a typical sound therefore peaks near -14 dBFS, and the schwa start (11.6 dB in cosine phase) peaks at -10.5 dBFS.
  - At a target of -17 dBFS, 12 of the 126 cases would be limited, all of them Flat or "No fundamental" in cosine, sine or alternating phase, by up to 5.1 dB.
  - At -20 dBFS, 5 cases would be limited, by up to 2.1 dB.
- **What should change:** add (d) to H6 and say why it loses. It does lose against Cho's stated request: Flat in cosine phase, which is what Clear gives, would still play up to about 5 dB quieter than in Schroeder phase. But it should be weighed against (b)'s cost, which is that this tab plays about 3 to 6 dB quieter than most tabs' starting sounds. Cho may well keep (b).

## 5. The clarinet's "weak even harmonics" holds only for the low harmonics

- **The document's claim (Q6):** "the clarinet's weak even harmonics in its low register (the 2nd 37 dB down)".
- **Evidence:** Q6's own row, reproduced exactly by `python tools/measure_instrument_spectra.py --cache /tmp/review_draw_harmonics/mis`:
  - Harmonics 2, 4, 6 and 8 (-37, -21, -23, -36) are below their odd neighbors.
  - From the 10th up the pattern goes away: the 12th is at -34 against -41 and -42 for the 11th and 13th, and the 14th is at -36 against -42 and -48.
- **What should change:** write "weak even harmonics up to about the 8th".

## 6. Wording in the script's own docstring (not the document)

- **Evidence:** `tools/measure_draw_harmonics.py`'s docstring gives the command `OMP_NUM_THREADS=1 python tools/measure_harmonic_eq.py`, but that file does not exist (`ls` reports "No such file or directory"). The docstring also says the schwa is read "at harmonics 1 to 48", while the document's Q7 and the tab use 40.
- **What should change:** fix the script name in the command.

## Not reproduced

- **Q1's browser timings:** `tools/time_draw_harmonics.py` needs `_pyodide` linked into the repository, which would edit the working tree, so I did not run it. Reading `app/main.js`, the timed "waited" value is the whole wait, pictures included ("the whole wait, pictures of the result included"). The document's "to the sound" is therefore, if anything, an upper bound.
- **The diapason numbers (Harrison & Thompson-Allen, 1998, Table II):** I could not get the paper. A search found no record of the exact title and no copy of the paper. The script's constants give Q6's diapason row, which checks only that the two agree with each other, not the paper.

## Checked and held up

- Q2 reproduces: a 0.000 dB median and maximum error at 100, 200, 440 and 1000 Hz, and an off harmonic at -275.0 dB. The built code passes `test_each_harmonic_is_heard_at_its_level`.
- Q3's harmonic counts (159, 79, 39, 26, 15, 7) reproduce exactly.
- Q4's crest table reproduces to 0.1 dB, the spectra differ by 0.0000 dB, and 17.8 - 4.3 = 13.5 dB holds for 30 flat harmonics.
- Q5: the other tabs' RMS values (-12.8 to -24.0 dBFS) and the 21.1 dB measured against the `sqrt(2N)` bound reproduce. The bound follows from Cauchy-Schwarz for whole periods.
- `PLAYBACK_RMS_DB` = -1 - 10 log10(128) = -22.07, as the code, `page.handle` and the tests say.
- Q6: the flute, clarinet, trumpet and violin rows and the F0s 260.0, 260.9, 260.5 and 263.9 Hz reproduce exactly, and `INSTRUMENTS` in `model.js` matches the table. The chosen notes are true C4, even though the tracker halves notes above 400 Hz.
- The Iowa MIS page quote checks out: "may be downloaded and used for any projects, without restrictions", recorded in an anechoic chamber (all but the piano), and played at pp, mf and ff.
- Q7: `schwaLevels(100, 40)` in `model.js` equals the script's independent formula on every harmonic. The 15th, 25th and 35th harmonics and the -60 dB floor from the 37th are as stated, and the formants and bandwidths are Draw speech's defaults.
- Q1's native timings are the same order of magnitude here: about 1.0 to 1.6 times the document's values, one run on another machine.
- H3: 30 harmonics at 261.6 Hz stay below 8 kHz, and 40 harmonics at 100 Hz reach 4 kHz, past F4.
- H5's textbook shapes are as described: odd-only at 1/n, harmonics 1 to 3 off, and the 5th at 0 dB with the rest at -30.
- As built: off harmonics are made at amplitude 0, so the random and Schroeder phases stay. Added harmonics come in off. Ramps go on after the RMS-1 step. The `playback_rms_db` field and audio.js's RMS path are as described.
- `python -m pytest -q tests/test_draw_harmonics.py` (16 passed) and `node --test tests/js/draw_harmonics.test.mjs` (10 passed) both pass.
