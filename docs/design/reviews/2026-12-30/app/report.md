# Adversarial review: sonore-sketch docs/design/app.md

Reviewer: a fresh Claude agent, given the document, its code and its sources. This is Claude checking Claude, so it can share the author's blind spots. It does not replace Cho's review.
Scratch scripts are in /tmp/review_app/. No repository file was edited.
Machine: 4-core container, Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1, sonore 0.11.0. The Pyodide CDN was reachable, and Chromium was at /opt/pw-browsers/chromium-1243.

## Findings, most important first

### 1. A link is about 10.8 kB, not "a few hundred bytes" (D8)
Claim (D8): "links for drawings without recordings in v1, since a Tracks or Blobs state is a few hundred bytes [estimate: about 13 tracks of about 5 breakpoints, or a few blobs]."
Evidence: the link does not hold one tab's state. It holds the whole page minus the recording: main.js:246 `const linked = () => forLink(saved());`, and document.js:227 `forLink` drops only `recording`. /tmp/review_app/linksize.mjs encodes the default page the same way show() does (`encodeState(forLink(page))`):
```
draw_speech json bytes 8063 link chars 10751
draw_modulation json bytes 8102 link chars 10803
```
The Draw speech section alone is 773 bytes of JSON. The Draw spectrogram section is 2984, Draw a voice 1171 and Draw path 1082.
What should change: replace the estimate with the measured size. Either say the link carries every tab, or decide whether it should carry only the tab shown. Note that the size grows with each tab that is added.

### 2. "Every tab" at 1–3 s rested on a table that left out one of the five tabs (M2, D10)
Claim (D10): "M2 puts every tab's 10 s synthesis at roughly 1–3 s in the browser [estimate]."
Evidence: the M2 table has rows for Klatt, painted, mask and blobs only. It has no row for Edit (`with_gain(g).to_sound(carrier=recording, iterations=n)`). The docstring of tools/measure_tab_synthesis.py says it "times the synthesis behind three of the tabs proposed". The document's own later table (D10, 2026-10-14) gives "Erase modulation (5 iterations) | 63.5 s" at 10 s, about 20 times the stated upper bound.
What should change: state that recommendation (a) was made without timing Edit. Mark the "roughly 1–3 s" sentence as superseded by the D10 table, and add a dated "What came of it" line instead of leaving the old claim standing.

### 3. M2's headline and its proportionality claim contradict M2's own table
Claims (M2): "The other tabs' calls are as fast or faster, natively, up to 10 s." and "Every call grows roughly in proportion to the duration."
Evidence, from the M2 table itself:
- Blobs on tones at 10 s cold take 1.526 s, and blobs on noise 1.777 s. Klatt takes 0.936 s. The blobs are 1.6–1.9 times slower than Klatt. At 1 s, blobs on noise take 0.269 s against Klatt's 0.086 s, 3.1 times slower.
- Painted envelope goes from 0.020 s (1 s) to 0.531 s (10 s), which is 26.5 times for 10 times the duration. From 3 s to 10 s it is 9.2 times for 3.3 times the duration. Blobs on noise goes from 0.269 s to 1.777 s, which is 6.6 times, and from 1 s to 3 s it grows only 1.5 times.
- Rerun of `python tools/measure_tab_synthesis.py` (sonore 0.11.0): painted envelope 0.020 s at 1 s and 0.594 s at 10 s, 30 times. Blobs on tones at 10 s take 1.156 s against Klatt's 1.180 s (from `python tools/measure_pyodide_latency.py --native`), and blobs on noise take 2.466 s.
What should change: the headline should say the other calls are within about 2 times of Klatt (blobs slower, painted and mask faster). Drop the proportionality sentence, or limit it to Klatt and the mask.

### 4. The native-to-browser factor of 1.3–1.7 did not carry over to the built tabs (M2)
Claim (M2): "a factor of about 1.3–1.7 [estimate: one call, two different machines]. By that factor, 10 s would take about 1.2–1.6 s for Klatt and up to about 3 s for blobs on noise."
Evidence: M2's mask benchmark (noise, n_fft 512) takes 0.100 s at 10 s natively. D10's browser table gives "Erase spectrogram | 2.7 s" at 10 s, 27 times as long. Painted takes 0.531 s natively against 1.4 s in the browser, 2.6 times. Caveat: the browser runs used each tab's starting drawing and sonore 0.7.0, not 451f99a. The tab as built (a 256 x 256 grid, a "syllables" source, a 0.032 s window; app/examples/erase_spectrogram.json) is a heavier call than the benchmark. So the fault is in what M2 timed, not only in the factor. M2 still says "The Pyodide script now also times 10 s, so Cho can replace this estimate by re-running it", but D10 now holds browser numbers for 10 s and M2 was never updated.
What should change: add a dated line to M2 that points to the D10 measurements, and say the mask benchmark did not represent the tab.

### 5. The browser timing table in D10 names no script
Claim (D10, 2026-10-14): "Measured in headless Chromium with Pyodide 314.0.7 and sonore 0.7.0 ..." followed by the seven-row table (for example "Draw modulation | 1.8 s | 6.5 s | 20.5 s").
Evidence: AGENTS.md says "Numbers in a design document come from a script in `tools/` ... and name it." No script is named. `grep -ln chromium tools/*.py` lists check_page, make_screenshots, measure_load, measure_pyodide_latency, time_draw_harmonics and try_snapshot. Of these, only time_draw_harmonics.py times Play to sound, and only for Draw harmonics (a tab not in this table). The table cannot be reproduced as written.
What should change: name the script, or commit the one that was used. Otherwise label the table as a one-off run, giving who ran it, where and how.

### 6. No test compares the page's samples with Python's (D5, Architecture)
Claims: D5, "Each upgrade is a PR that bumps the pin and re-runs the tests comparing the app's samples with Python's." Architecture, "a saved drawing gives the same sound in Python."
Evidence: CI (.github/workflows/test.yml) runs `python tools/check_page.py`, which is the local engine, so the "app" sound there is native Python. The only place check_page calls the Python half after the page has made a sound (tools/check_page.py:438) asserts only `"samples_right" in heard and heard["fs"] == 32000`. It does not compare samples. tests/test_fingerprints.py compares Python with a stored fixture, not with Pyodide. Nothing compares Pyodide output with native output. The page also plays precomputed native examples (main.js:331, "synthesized ahead of time (tools/make_examples.py)") as if Pyodide had made them.
What should change: either add a check under `--engine pyodide` that compares samples within a stated tolerance, or reword both sentences to what is tested: the same Python code, run natively, tested against fixtures.

### 7. A rejected or missed option has since been built: a native synthesis server and precomputed starting sounds (D4, D6)
Claim (D6, 2026-10-13): "What is left, about 5 s on a fast machine, is paid on every visit; only a Pyodide memory snapshot saved in the browser could skip it." D4 compares only Pyodide with "JavaScript ports of each route".
Evidence: app/engine.js:1–4 reads "By default: the synthesis server (SYNTH_SERVER, server/synth_server.py), which answers at once, and sonore in a Web Worker ... started only if the server cannot be reached." server/ holds synth_server.py and a Caddyfile. `SYNTH_SERVER` is "" at present, so it is off. The precomputed starting sounds skip the wait for the first sound. `python tools/measure_load.py --chromium /opt/pw-browsers/chromium-1243/chrome-linux64/chrome` gives:
```
visit 1 (cold): playable in 1.4 s, ready in 28.2 s
visit 2 (warm): playable in 0.9 s, ready in 35.1 s
visit 3 (warm): playable in 1.8 s, ready in 27.0 s
```
What should change: add the native server to D4's options, with its strongest case (no load wait, native speed) against its costs (hosting, privacy of recordings, offline use). Record in D6 the precomputed examples and the server as what came of it. Remove "only".

### 8. Text the built code now contradicts (out of date; ranked below the errors above)
- Status: "the shell and all five tabs". document.js `TABS` lists 12 tabs. The Layout sketch and the "Candidate tabs" table (with its "In sonore 0.4.0?" column) also show five.
- D5: "The page installs sonore from PyPI with micropip" and "pin `sonore>=0.5,<0.6`". worker.js:119 runs `pyodide.loadPackage(["numpy", "scipy", SONORE_WHEEL])`, and pyproject has `sonore>=0.11,<0.12`. M1 itself records the move away from micropip.
- D8: the `#tab=` list names 5 tabs. share.js `TAB_NAMES` has 12 (for example `draw-a-voice` and `match-a-texture`).
- D10: "Below about 3 s, sound plays automatically when a stroke ends." main.js:276–278 plays only if `ui.autoplay.checked` (the Auto-play box).
- Starting duration: "Reset goes back to the tab's own starting duration." main.js:125–127 says Reset goes back to "the page as a file or link last opened it, or else the tab's starting page".
- "Pyodide 314.0.7" throughout. worker.js now has `PYODIDE_VERSION = "314.0.8"`.
- tools/measure_tab_synthesis.py has changed since the M2 table ("sonore 0.8: a noise is passed as a Sound"). Blobs on noise now takes 2.466 s cold at 10 s against the table's 1.777 s, so the script no longer measures what the table reports. tools/measure_pyodide_latency.py still installs sonore 0.4.0 with micropip and matplotlib, which is not how the page loads, so "re-run it" would not measure the current page.
- Architecture: "works on a tablet with a pen". The page uses pointer events and `touch-action: none` (style.css), but check_page uses no touch or pen input. This is a design aim, not a tested property.

## Checked and held up
- M1 load and synthesis ranges match docs/design/measurements/pyodide-2026-10-03.json. First visit 3.20 + 8.60 + 3.90 = 15.7 s. Reload 1.83 + 2.59 + 4.23 = 8.65 s. `import sonore` 3.9 and 4.2 s. Klatt 1 s 0.127–0.222 s, 3 s 0.361–0.484 s.
- M2 arithmetic: 0.36/0.278 = 1.29 and 0.48/0.278 = 1.73. 0.936 x (1.3–1.7) = 1.2–1.6 s. 1.777 x 1.7 = 3.0 s.
- `import sonore` is mostly scipy.signal. `python -X importtime` gives 76–80% here (doc: 0.74 of 0.86 s, 86%). matplotlib and soundfile are not in `sys.modules` after `import sonore`.
- D6 snapshot: rerun of `tools/try_snapshot.py` on Pyodide 314.0.8 gives the same "Unexpected hiwire entry at index 6" for the full snapshot, and a 31.5 MB boot snapshot that works. The arithmetic 1.2/7 ≈ 1/6 and 5.7 − 5.2 = 0.5 s holds.
- measure_load.py reproduces qualitatively: the import is the largest part. Absolute times here are about 5 times the doc's GitHub runner (Pyodide 3.5–8.7 s, import 11–26 s).
- Quotations: philosophy.md ("`synthesize` is exact; `to_sound` is a stated route back", "Heavy dependencies are optional"). modulation-targets.md D1 ("a GUI for drawing is left to TrackDraw, which would hand over the same blob list or grid"). texture/synth.py ("about 0.4 s per iteration per second of sound"). The to_sound docstring on noise carriers adding modulation.
- The Assmann et al. (1994) citation matches Crossref for doi 10.3758/BF03204661: 26(4), 431–436.
- 30 s limit: `MAX_DURATION = 30`, `MAX_RECORDING_S = 30`, "(max 30)" in index.html, and the "Be advised" note on Erase modulation.
- `START_DURATION = 2` and the 0.6 s Draw speech start. Stretching the word to 2 s and back to 0.6 s gives it back exactly (/tmp/review_app/rt.mjs, max difference 0).
- The D10 browser table grows linearly: 30 s / 10 s ratios are 2.8–3.6 for every tab.
- Recordings are kept out of links (`forLink`), and cross-references (draw_speech.md M6, C3, D4, D6, D10; erase_modulation.md E1; F6) exist.

## Possible memory items
None.
