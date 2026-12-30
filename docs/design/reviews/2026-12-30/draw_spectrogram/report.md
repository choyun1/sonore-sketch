# Adversarial review: docs/design/tabs/draw_spectrogram.md

Reviewer: a fresh Claude agent, given the document, the code it depends on and sonore's source. This is still Claude checking Claude, so it can share the author's blind spots. It does not replace a review by Cho.

Scratch scripts are in /tmp/review_draw_spectrogram/. All runs used sonore 0.11.0 and numpy 2.5.3 on a 4-core Linux container. No repository file was edited.

## Findings, most important first

### 1. A link is about 2.8 times longer than P-M3 and P6 say
- **Claim (P6):** "P-M3: about 4.8 kB for a typical painting". **Claim (P-M3):** "4758 for a dozen soft strokes, and 18 434 for the worst case". P6 also says "leave the rest of the link as it is now".
- **Evidence:** `app/share.js` builds the link as `#state=<base64url of the JSON>` of the whole page document. The page document holds every tab's section, and `levels` is already base64 inside that JSON. So the levels get base64-encoded a second time (×4/3), and about 7 kB of other tabs comes along with them. I put the measuring script's typical and worst grids into `defaultPage("draw_spectrogram")` and called `encodeState` (`node /tmp/review_draw_spectrogram/link2.mjs`):
  ```
  typical levels 4760 whole link #state= chars 13338
  worst levels 18436 whole link #state= chars 31572
  rest of page alone 6991
  ```
  For comparison, deflating the whole JSON and then base64url-encoding it gives 8048 characters for the typical case.
- **What should change:** P-M3 and P6 should give the length of the link the page actually builds: 13.3k characters typical and 31.6k worst. Either say that the other tabs and the double encoding are included, or reopen the "leave the rest of the link as it is" part of P6.

### 2. A painting with something on it can still give a silent sound and an error (missed case)
- **Claim (What sonore provides):** "a painting that is silent everywhere raises `ValueError("cannot normalize silence")` ... The tab must say 'nothing painted yet' rather than show that as an error."
- **Evidence:** On the harmonic carrier, sonore makes sound only at multiples of F0. A stroke between two harmonics, far enough from both, therefore produces nothing. Both `synthesize` and the page's `blocked()` check only the grid, so this case falls through to the error. I painted one row at 0 dB (row 3, about 124 Hz, columns 100–139) and ran `python /tmp/review_draw_spectrogram/silent_harm.py`:
  ```
  50 ValueError cannot normalize silence
  100 ValueError cannot normalize silence
  ```
  This happens at both the built default F0 (50 Hz) and the document's F0 (100 Hz).
- **What should change:** Name this case in the document. The best fix is to check whether the envelope is zero at the carrier's components, not only whether the grid is blank. If that is not done, the page should at least say "nothing painted on a harmonic of F0" instead of showing sonore's error.

### 3. The noise carrier's "0.4 dB deeper" is the noise seed, and "believed in dB with every carrier" claims more than one seed and one band showed
- **Claims (P-M2):** "So a painted level can be shown and believed in dB ... with every carrier. The noise carrier comes out 0.4 dB deeper than painted [measure; cause not investigated]." **(P3):** "P-M2 shows painted levels come out as painted across that range."
- **Evidence:** I repeated the script's −20 dB hole with seeds 1 to 8 (`python /tmp/review_draw_spectrogram/depth.py`). The noise depth was −20.36, −20.57, −19.1, −19.55, −17.85, −19.22, −20.21 and −19.56 dB. The tones carrier gave −20.0 every time. So −20.4 is seed 1's draw, not a bias of the synthesis.

  Moving the hole to other octaves, with 12 seeds each (`python /tmp/review_draw_spectrogram/range2.py`):
  ```
  octave 0 noise: per-seed depth min -22.7 max -14.9; depth of power averaged over 12 seeds -19.45 dB
  octave 1 noise: per-seed depth min -22.9 max -18.8; ... -20.58 dB
  octave 2 noise: per-seed depth min -20.6 max -17.8; ... -19.61 dB
  octave 0 tones: per-seed depth min -21.5 max -18.0; ... -20.08 dB
  ```
  Averaged over seeds, the depth comes out as painted. A single painting has a single seed, though, and in the bottom octave its noise level can be off by about 5 dB. P-M2 measured one band (400–800 Hz) only. So "across that range" in P3 is not measured.
- **What should change:** Replace the 0.4 dB sentence with the spread over seeds. Limit "believed in dB" to what was measured: exact on tones and harmonics in the band tested, and within a few dB on noise for one seed, more at low frequencies. Either measure other octaves or drop "across that range".

### 4. The "silence" column measures the Hann window's leakage, not the sound
- **Claim (P-M2):** "painted silence: −101.2 / −126.7 / −101.2 dB ... 'silence' really is silent".
- **Evidence:** The same script with seeds 1 to 8 gives −101 to −112 dB on tones and −94.5 to −108.8 dB on noise with a Hann window. With a Blackman-Harris window it gives −102 to −116 dB (`depth.py`). The number moves with the analysis window and the seed. That shows it is the measurement's floor. The real reason a silent cell is silent is in sonore's source: the envelope is exactly 0 there (tones, harmonics) or multiplies the noise bands by 0.
- **What should change:** Report the silence column as "below the measurement floor (about −100 dB with a 0.3 s Hann window)" and cite the source for exact silence.

### 5. P-M1 and P2 stop at 10 s, but the app's limit is 30 s
- **Claims (P-M1):** the table and "10 s on noise would take about 5–7 s in the browser, cold". **(P2):** "at 10 s it is 39 ms, coarse ... but fine".
- **Evidence:** `MAX_DURATION = 30.0` in `draw_spectrogram.py`, and app.md D10 raised the limit to 30 s on 2026-10-14. I timed one native run of 30 s on the script's typical painting:
  ```
  tones 30 s 5.147 s
  harmonic 30 s 2.29 s
  noise 30 s 7.978 s
  ```
  By the document's factor of 1.3–1.7, noise at 30 s would take about 10–14 s in the browser [estimate]. A column at 30 s is 30/256 = 117 ms. app.md D10 already has a browser measurement for this tab: 10 s takes 1.4 s and 30 s takes 4.8 s, on the harmonic example only. P-M1 still says "Cho's local Pyodide run can replace the estimate."
- P-M1 also no longer reproduces. My run of `python tools/measure_paint_grid.py` gave noise 10 s cold 1.664 s against the document's 3.974 s, and tones 10 s cold 0.865 s against 2.184 s. The document's numbers are from sonore 0.5.0 ("How the claims are verified"), and the pin is now `sonore>=0.11,<0.12`.
- **What should change:** Measure up to 30 s, or say that 10–30 s is unmeasured for tones and noise. Cite D10's browser numbers. Rerun P-M1 at the current pin, or label the table as measured at 0.5.0.

### 6. P1's stroke-list size does not follow from its stated basis
- **Claim (P1):** "(b) would make links shorter (a dozen strokes is roughly 1–2 kB [estimate: about 40 points of 3 numbers per stroke])".
- **Evidence:** 12 strokes × 40 points × 3 numbers is 1440 numbers. Written as JSON with one decimal, that is 7895 characters, or 10 528 after the link's base64. That is longer than the deflated grid's 4.8 kB, not shorter. "1–2 kB" holds only at about one byte per number, a binary encoding the document does not describe.
- **What should change:** State the encoding the estimate assumes, or correct it. Decision (a) does not depend on it. The brush did change after the decision (Gaussian to raised cosine, and one move per stroke), and storing the grid kept saved paintings unaffected by that change, which supports (a).

### 7. P6 compares deflating with its weakest alternative
- **Claim (P6):** "the same grid as JSON numbers would be about 70 kB of link".
- **Evidence:** The number reproduces: 72 732 characters for the typical grid. The plainer alternative, the raw bytes base64-encoded without deflating, is 18 432 × 4/3 = 24 576 characters. Against that, deflating saves about 5 times on the typical painting (4760 characters) and 25% on the worst case (18 436 characters).
- **What should change:** Compare against raw base64 bytes. The recommendation still holds.

### 8. Statements the built code contradicts or has outgrown (each small)
- **P3, "both as tab settings with these defaults":** the tab exposes the Range but has no floor or dB-range control (`tab.js` has inputs for size, softness, level, carrier, F0, f-lo and f-hi only).
- **Data model:** the document shows `"version": 2`, `"carrier": "tones"` and `"f0": 100`. The built defaults are `carrier: "harmonic"` and `f0: 50` (`model.js` DEFAULTS), documents are version 3 (`tests/test_draw_spectrogram.py`), and there is a `"sonore"` key.
- **Brush, "a disc of a given radius (in cells)":** the built size is a diameter in screen pixels, converted to separate row and column radii (`tab.js`, `brush()`). The brush is therefore an ellipse in cells whose shape depends on the canvas's aspect ratio.
- **P-M3 says "base64url-encoded"** but `levels` is standard base64 (`btoa` in `model.js`, `b64decode(validate=True)` in `shared.py`). The measuring script uses urlsafe encoding and strips the padding.
- **`tools/measure_paint_grid.py`'s docstring** says "a 256 x 60 grid". It is 72 × 256.
- **Names:** the document says it "keeps its earlier names", but its data model and Python-side section use the new ones (`draw_spectrogram`, `draw_speech`). "Order of work" names `painted.py`.

## Checks that held up
- P-M2's −20 and −40 dB rows and the silence row, and all of P-M3's numbers (56 / 4758 / 18 434), reproduce exactly with `python tools/measure_paint_grid.py` at sonore 0.11.0.
- sonore's docstring quote "Spectral modulation up to half this (cycles/octave)" is exact. 20 tones per octave gives a limit of 10 cycles/octave, and 12 rows per octave gives 6.
- log2(3/2) = 0.585, so "0.58 octave" and "1 and 0.58 octave apart" are right. 72 × 256 = 18 432 cells, and 1/256 s = 3.9 ms.
- `ripple_sound` raises "f_hi must be below Nyquist", multiplies the components linearly and normalizes to RMS 1, as the document says (`sources/ripples.py`).
- The built brush matches the "As built" text: a raised-cosine edge, the largest weight per cell, one move per stroke, and dabs spaced at 0.25 of the radius.
- Python's bilinear `pattern` matches the measuring script's and the document's cell-center convention.
- The claim that the browser's `CompressionStream("deflate")` writes zlib that Python reads is exercised by `tools/check_page.py`, which decodes the page's levels in Python.
- A range change resamples the grid rather than clearing it (`resampleRows`). Auto-play stops at 3 s (`AUTOPLAY_MAX_S = 3`).
- The P7 example: every 0 dB stroke cell has a harmonic of 50 Hz whose envelope is at least −14.7 dB, with a median of −0.5 dB (`/tmp/review_draw_spectrogram/example.py`). "A harmonic is near every stroke" holds.
- Chrome's URL limit of about 2 MB is consistent with the stated estimate.
