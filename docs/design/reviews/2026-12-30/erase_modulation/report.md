# Adversarial review: docs/design/tabs/erase_modulation.md

Reviewer: a fresh Claude agent. This is still Claude checking Claude, and it does not replace review by Cho.
Scratch scripts: /tmp/review_erase_modulation/ (checks.py, clip_iter.py, sweep.py; measure.txt is the full run of the doc's own script).
Environment: sonore 0.11.0 (the pinned `sonore>=0.11,<0.12`), numpy 2.5.3, 4 cores. Other audits were running at the same time (load average about 15), so I could not check timings.

## Findings, most important first

### 1. "tones" and "noise" throw away the source's timing as well as its fine structure, and the strongest form of the tones option was not measured
Claim (What sonore provides): "`carrier="tones"` or `"noise"` replaces the fine structure." E5 and E-M3 compare the carriers only by how much modulation they remove.
Evidence: `erase_modulation.steps` calls `edited.to_sound(carrier=carried, fs=fs, rng=seed)` for tones and noise. sonore's `to_sound` docstring says that with `"tone"`, "or a Sound and `rng`", the modulation phase "is drawn at random from `rng`". So the syllable timing goes as well, not just the fine structure. `python /tmp/review_erase_modulation/checks.py` (2 s syllable train) gives the correlation of the broadband envelope with the source:
- no edit, carrier = source: 0.997
- no edit, tones as the tab does it (rng=1): 0.518; noise as the tab does it: 0.464
- no edit, tones with the source's own modulation phase (`ms.to_envelopes(carrier=src).to_sound(carrier="tone", fs=FS)`): 0.934
- keep below 4 Hz, tones with rng=1: 12.9 dB less at 6–40 Hz, envelope correlation -0.035
- keep below 4 Hz, tones with the source's phase: 13.3 dB less, envelope correlation 0.726

On tones, "keep below 4 Hz" as built does not keep the syllable rhythm that "Why" promises (correlation about 0). Tones with the source's phase keep it, and with 0 iterations they remove as much modulation as tones with a random phase (13.3 dB here) and more than the default "source, 5 iterations" (11.6 dB in E-M3). E-M1 shows them costing about a third as much. The document never considered this option.
What should change: say that tones and noise draw a new modulation phase. Measure tones with the source's own phase, which is a public sonore call, as a carrier option or as the default, and weigh it against "source + 5 iterations" in E5.

### 2. The clipping note reports the first synthesis only, and iterations clip more
Claim (E9): the note under the plane says "12% of the envelopes were clipped: the result differs from what is painted".
Evidence: sonore's `iterate` calls `to_envelopes(..., quiet=True)`, which clips without a warning. So `clipped_fraction` only sees the warning from the 0-iteration `to_sound`. `python /tmp/review_erase_modulation/clip_iter.py` (3 s, the tab's starting mask, carrier = source) prints: first synthesis 0.14, then iterations 1–5 at 0.190, 0.209, 0.217, 0.220, 0.221. With the default 5 iterations, the page shows 14% while the envelopes behind the sound it plays were 22% clipped.
What should change: report the clipping of the last pass, or of the largest one, which needs sonore to expose it from `iterate`, or say that the number is from the first synthesis. E9 should name which pass it describes.

### 3. The browser-time estimate contradicts the tab's own advisory, and 30 s is not measured
Claim (E-M1): "5 iterations take about 5–7 s at 1 s and 25–32 s at 10 s in the browser."
Evidence: `app/erase_modulation/tab.js` line 72–73: "with 5 iterations a 10 s sound takes about a minute in the browser and a 30 s one about 3 minutes." That is about twice the document's estimate at 10 s. E1/F6 allow recordings up to 30 s, but E-M1 stops at 10 s. I could not re-time anything because the machine was loaded: native times came out 10.5 / 20.8 / 72.3 s for 5 iterations, which is not usable as evidence either way.
What should change: re-measure E-M1 on an idle machine and in Pyodide, add 30 s, and make the document and the advisory agree.

### 4. The [read] quotation of sonore's docstring no longer matches the pinned sonore
Claim (E-M3): "sonore's docstring reports the same pattern on a real sentence: about 15 dB on tones, 3–5 dB on the sentence's own fine structure, 16.5 dB after 20 iterations [read]."
Evidence: in sonore 0.11.0, `src/sonore/views/modulation.py`, `to_sound` says: "removing every rate above 4 Hz from a sentence leaves 12.6-14.4 dB less power at 6-40 Hz on tones (two talkers, five random modulation phases each), but only 2.5-4.2 dB less on a noise's or the sentence's own fine structure". Only the 16.5 dB figure still matches.
What should change: quote the current docstring, with its ranges and its source (`tools/check_modulation_carriers.py`).

### 5. The measurements are labeled sonore 0.5.0, but the tab pins 0.11; most numbers reproduce, and a few drift
Claim (How the claims are verified): "runs sonore 0.5.0 natively".
Evidence: `python tools/measure_erase_modulation.py` on 0.11.0 (full output in /tmp/review_erase_modulation/measure.txt). These match the document exactly: E-M2 (0.9818, -14.4 dB), source 0 / 5 / 20 iterations (2.5 / 11.6 / 14.7), all of E-M4 on the source (+1.4, -4.2, -14.5), and all of E-M5 (+1.4, +2.0, -5.5; clipping 36.0% and 45.8%; hard edits at 3 s 15.8–31.1%). These differ: tones 0 iterations 11.8 (document 11.3), tones 5 iterations 12.4 (12.1), noise 2.3 (2.2), sweeps on tones -11.6 (-10.7).
What should change: rerun the script on the pinned version and update the version and the four numbers.

### 6. Listening claims with no tag
Claims (Why): "it blurs into a murmur that keeps its syllable rhythm" and "Remove the downward sweeps and the formant transitions change." E5: "5 iterations are what make an edit audible on the source".
Evidence: nothing in the document or the script records a listen. E-M3 measures power at 6–40 Hz, not audibility. Finding 1 shows that "keeps its syllable rhythm" fails on the tones carrier.
What should change: tag these as estimates or listen and say who listened. In E5, say "measurable" (11.6 vs 2.5 dB) instead of "audible".

### 7. The measured gains are not the tab's mask (minor)
Claim (E-M3, E-M4): the numbers are presented as the presets' effect.
Evidence: the script uses `abs(r) <= 4` and `r * d <= 0`. The tab reads its byte mask bilinearly in dB, so at exactly 4 Hz the tab's gain is 0.032, not 1 (`checks.py` prints gains 1.0, 0.0316, 0.0 at 3.667, 4.0, 4.333 Hz). With the tab's mask, the first synthesis clips 14.0% (clip_iter.py), against 15.8% for the hard gain. Mask reads beyond 64 Hz hold the edge column (`gain` docstring: "the axes hold their ends beyond the plane"), so a stroke on the 64 Hz edge also cuts 64–500 Hz, which the plane does not show. The document does not say this.
What should change: measure through `erase_modulation.gain` (the tab's path), or say that the gains are idealized, and mention the edge hold.

### 8. Stale text (minor)
"Order of work" step 2 names `edit.py` (the module is `erase_modulation.py`), and the interface sketch uses the old tab names ("Speech", "Spectrogram"). Not otherwise wrong.

## Checked and held up
- Grid: 193 columns (96 per side plus the center column) × 48 rows, 0.125 cyc/oct steps, floor -60 dB; the Python and JS code match the data model.
- Link size: `EXAMPLE_LEVELS` is 88 characters, as claimed (the 760 for six strokes was not checked).
- Sweep direction: a downward glide train puts +18.3 dB more power at positive rate (density 0.5–4) and an upward one -18.3 dB (sweep.py), so "positive rates sweep down" and `remove_sweeps("down")` are right.
- `with_gain` averages each (rate, density) and (-rate, -density) pair (read in modulation.py); the tab's `gain` mirrors negative densities consistently.
- The bilinear column read stays on its own side and does not cross into the center column.
- The tab's iteration loop (`to_sound` then `iterate` n times, normalized at the end) matches `to_sound(iterations=n)`.
- E-M2, E-M3 for the source carrier, E-M4 for the source, and all of E-M5 reproduce exactly on sonore 0.11.0.
- The "15–31%" clipping for hard edits holds at 3 s (15.8–31.1%), which is what "above" refers to.
