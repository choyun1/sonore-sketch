# Adversarial review: docs/design/tabs/erase_spectrogram.md

Reviewer: a fresh Claude agent. It read the document, the code it depends on and sonore's gabor.py. This is still Claude checking Claude, and it does not replace review by Cho. Scratch scripts are in /tmp/review_erase_spectrogram/ (a.py to e.py), run from /home/user/sonore-sketch with sonore 0.11.0 installed.

## Findings, most important first

### 1. The syllable train does stretch with the duration (its F0 glide), so erasures that "keep their seconds" miss it
Claim ("The grid", Changed 2026-10-06): "a recording or the syllable train does not stretch with the duration, so on those sources the erasures keep their seconds instead." The code has the same claim: model.js `FIXED_SOURCES = ["file", "syllables"]`.
Evidence: `sources.syllables` keeps the syllable onsets in seconds (`np.arange(0, duration-0.15, 0.22)`), but its F0 is `[[0, duration], [130, 90]]`, which spreads the glide over the whole duration. `python /tmp/review_erase_spectrogram/d.py` estimates F0 over 0.5 to 0.6 s:
```
1.0 s train: F0 near 0.5-0.6 s = 108.1 Hz; 10th harmonic 1081 Hz
2.0 s train: F0 near 0.5-0.6 s = 119.4 Hz; 10th harmonic 1194 Hz
4.0 s train: F0 near 0.5-0.6 s = 125.0 Hz; 10th harmonic 1250 Hz
```
An erased harmonic is the main use the document names. If one is erased on a 1 s train and the duration is then doubled, the mask stays at its seconds and frequencies, but the harmonic has moved about 110 Hz. That is more than three 31.25 Hz rows, so the stroke now misses it.
Change: either make the syllable train's F0 depend on absolute time (for example, falling at a fixed rate in Hz per second), or treat "syllables" as only partly fixed and say so in the document. Note that changing the train changes what people hear, so `test_fingerprints` and the Erase modulation tab would be affected.

### 2. F-M3's "partly" comes from the stroke used in the measurement, not from the window. The [inferred] wider-stroke claim does hold, and by a large margin
Claim (F-M3): "One harmonic can be taken out, partly ... −15.6 dB against its neighbors with a 32 ms window ... painting a wider stroke removes more [inferred, not measured]." F5 then relies on the −15.6 / −3.8 dB pair.
Evidence: the row centers sit half a bin off the STFT bins (rows at 15.625 + 31.25k Hz, bins at 31.25k Hz). Each bin therefore averages two rows, and the outermost removed bin on each side gets a gain of 0.5. `python /tmp/review_erase_spectrogram/a.py`:
```
1 rows removed: bins<1: (1000.0, 0.5), (1031.25, 0.5)
2 rows removed: bins<1: (1000.0, 0.5), (1031.25, 0.0), (1062.5, 0.5)
```
The 970 to 1030 Hz stroke covers 2 rows, so it zeroes only the 1000 Hz bin and halves its two neighbors. Widening it to 4 rows removes the harmonic completely (`python /tmp/review_erase_spectrogram/b.py`, section B):
```
970-1030 Hz (2 rows): 10th harmonic  -15.6 dB vs neighbors
940-1060 Hz (4 rows): 10th harmonic -131.3 dB vs neighbors
920-1080 Hz (6 rows): 10th harmonic -129.5 dB vs neighbors
```
The default brush is 18 px. On a plot a few hundred pixels tall that covers far more than 4 rows (tab.js: `rowRadius = radius / height * 256`), so the usual result is full removal, not "partly".
Change: rewrite F-M3 with the stroke-width table, replacing the inference with a measurement, and state that a one-row stroke can never cut more than −6 dB (gain 0.5) at any bin. Consider whether the half-bin row offset is wanted. F5's harmonic comparison should use a stroke of realistic width.

### 3. F5 judged option (c) only by its frequency behavior; a short "moment" cannot be removed with the 32 ms window
Claim (F5): "*Recommended:* (a). F-M2 and F-M3 ... so the tab would not do what it shows." "Why" and the opening paragraph list erasing "a moment" as a use, but no measurement looks at erasing along the time axis. Option (c), a choice between the two windows, gets no reason of its own.
Evidence: `python /tmp/review_erase_spectrogram/c.py` erases every frequency for a few columns of 2 s of noise and reports the level in the central 4 ms against 0.2 to 0.6 s:
```
2 cols (15.6 ms), 5 ms window: -inf dB   | 32 ms window: -15.0 dB
3 cols (23.4 ms), 5 ms window: -inf dB   | 32 ms window: -32.7 dB
4 cols (31.2 ms), 5 ms window: -inf dB   | 32 ms window: -73.1 dB
5 cols (39.1 ms), 5 ms window: -inf dB   | 32 ms window:   -inf dB
```
In time the trade goes the other way from F-M2: the 5 ms window removes a gap shorter than about 30 ms, and the 32 ms window does not. The strongest form of (c) is a window choice for time edits, such as a click or a stop burst.
Change: add this time-direction measurement to the script and the document. Either answer (c) on its merits, or say plainly that edits shorter than about 30 ms are not supported.

### 4. "A mask fits easily in a link" was measured only on hard-edged rectangles; the default soft brush makes masks 10 to 100 times larger
Claim (F-M4): "112 characters with nothing removed, 176 with a band and a harmonic removed."
Evidence: the measured masks are solid rectangles at one level. The tab's brush has Softness 0.4 by default (tab.js line 76), and `brushWeight` gives graded cells along every edge. `python /tmp/review_erase_spectrogram/e.py` copies dab, dabsAlong, brushWeight and applyStroke in Python, with the default 18 px brush on an assumed 400 x 700 px plot and random 7-point strokes:
```
blank 112 | 1 soft stroke: 1056 chars | 5: 4224 | 10: 7204 | 20: 12272
```
This is not a break, because no link-length limit is stated anywhere I found (app.md and share.js). But the 176-character figure is not what a user's link will hold.
Change: measure masks painted with the real brush, and state which link length the document treats as acceptable.

### 5. Two promised tests do not test what the document says
Claim ("Python side"): "Tests: removing a band comes out at its painted depth (F-M2, as a test) ... a saved document gives the same samples in Python and from the page."
Evidence: `test_a_removed_band_comes_out_removed` checks only that a removed band is below −40 dB. No test checks the −20 or −40 dB painted depths. `test_a_page_document_gives_the_mask_state_its_source` checks only `page.synthesize(document).n_samples == FS`. The Erase spectrogram block in tools/check_page.py (lines 997 to 1060) checks the mask bytes and that a sound was "Made", and never compares samples between Python and the page.
Change: either add those tests, or reword the sentence to what is tested.

### 6. The document disagrees with the built code and the current names
- Data model: `"source": "syllables" | "speech" | "file"`. The code uses `"draw_speech"` (sources.py: `SOURCES = ("syllables", "draw_speech", "file")`). The `span` field, which the code reads and checks, is missing from the data model block.
- "Order of work" names `mask.py`; the module is `src/sonore_sketch/erase_spectrogram.py`.
- The document still says "Edit modulation tab" and "Speech tab". The code and AGENTS.md ("one name per tab") use Erase modulation and Draw speech.
- "How the claims are verified" says sonore 0.5.0; the pin is `sonore>=0.11,<0.12`. Rerunning on 0.11.0 reproduces F-M2, F-M3 and F-M4 exactly (see below), so only the version label is stale.
Change: update these names and add a dated note.

### 7. F-M1: "Speed is no concern" was measured natively, and the 10 % claim did not reproduce here
Claim (F-M1): "(first call; the warm medians are within 10 %.)", with a conclusion about the tab, which runs under Pyodide.
Evidence: `python tools/measure_erase_spectrogram.py` on a 4-core container gave `5 ms 1s cold 0.062s warm 0.078s` (warm 26 % slower). The other rows were within 10 %. Nothing was timed under Pyodide, and nothing at the 30 s maximum (the table stops at 10 s). The tab also runs a second STFT for the result picture, which the table leaves out.
Change: label the conclusion as native-only. Also either time it in the page or call it an estimate for the browser, and drop or loosen the 10 % sentence.

### 8. (Minor) F4's "taking out one harmonic is a straight horizontal stroke" fails on the default source
Claim (F4): "harmonics are evenly spaced on it too, so taking out one harmonic is a straight horizontal stroke."
Evidence: the default source (F2) has F0 falling from 130 to 90 Hz over the sound (sources.py), so its 10th harmonic glides from 1300 to 900 Hz. That stroke is a slanted line. The reason for (a) over (b), even spacing, still holds.
Change: say "for a steady F0".

## Checked and held up
- F-M2 reproduces exactly: 5 ms gives −18.6 / −30.0 / −32.0 dB, 32 ms gives −19.6 / −39.6 / −89.8 dB. The 5 ms refill is not caused by the band's time edges: removing 1 to 2 kHz over the whole sound still gives −31.8 dB (b.py, section F).
- F-M3 reproduces exactly (−15.6 and −3.8 dB). The 125 Hz main lobe of a 32 ms Hann window (4 bins of 31.25 Hz) is right; the window is 512 samples and there are 257 bins 31.25 Hz apart.
- F-M4 reproduces exactly for the shapes measured: 112 and 176 characters.
- F-M5's arithmetic is right: 10 x 16000 x 2 = 320,000 bytes, which is about 426,667 base64 characters.
- The STFT docstring quote is exact: gabor.py line 536, "the least-squares signal for a modified one". `synthesize` is SciPy's `istft` with the canonical dual window, which matches the Griffin and Lim least-squares estimate.
- The grid is as described: 256 rows of 31.25 Hz from 0 Hz to Nyquist, and the gains are read bilinearly in amplitude, with a removed cell giving a gain of exactly 0 (`gains()`; test checks the interpolated values).
- A blank mask returns the source: the test passes with atol 1e-6.
- `span` behaves as documented for a recording: the Python side sets the gain to 1 past `span`, and JS `stretchSection` and `retime` match the description.
- F2's premise holds: the Draw speech default duration is 0.6 s (draw_speech/model.js line 81).
- `python -m pytest -q tests/test_erase_spectrogram.py`: 13 passed. `node --test tests/js/erase_spectrogram.test.mjs`: 5 passed.
