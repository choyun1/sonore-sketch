# Adversarial review: docs/design/tabs/draw_modulation.md

Reviewer: a fresh Claude agent. This is still Claude checking Claude, so it can share the author's blind spots. It does not replace Cho's review.

Environment: sonore 0.11.0 (the version pinned by pyproject.toml, `sonore>=0.11,<0.12`), numpy 2.5.3, 4 cores. `python tools/measure_draw_modulation.py` was rerun in full (output in /tmp/review_draw_modulation/measure.txt). Scratch scripts are in /tmp/review_draw_modulation/. No repository file was edited.

Findings are ranked by how much they matter.

## 1. B3's harmonic-carrier contrast leaves out all of |rate| < 1 Hz, not just rate 0. With rate 0 alone left out, the harmonic carrier scores 8–9 dB, not 21–24 dB

**Claim (B3, "Added 2026-10-05"):** "At 3 s, with rate 0 left out (a harmonic complex has static spectral ripple of its own there), the drawn blobs stand 21–24 dB above the rest on harmonics at 100–200 Hz, against 26 dB on tones and 15 dB on noise [measure: the B-M4 comparison, one-off]."

**Evidence:** I used the B-M4 metric from the script's section 4 on `draw_modulation.synthesize` with B9's blobs, 3 s, seed 1 and no bands, and left out rate 0 only (/tmp/review_draw_modulation/harm.py, first version):

```
tones 100 28.7 dB
noise 100 14.7 dB
harmonic 100 9.1 dB
harmonic 150 8.3 dB
harmonic 200 7.6 dB
```

When |rate| < 1 Hz is left out instead (the window `tools/measure_loop.py` `contrast()` uses: `(np.abs(drawn.w_t) >= 1)`), the document's figures come back:

```
harmonic 100 23.0 dB
harmonic 150 22.2 dB
harmonic 200 20.9 dB
```

So the document describes the method wrongly. At 3 s that window also drops ±0.33 and ±0.67 Hz, and those cells hold most of the harmonic carrier's unwanted modulation. With them counted, the harmonic carrier is about 14 dB worse than the document says.

**What should change:** Say "|rate| < 1 Hz left out (the plane does not show it)". Name the script. Also say that the harmonic carrier puts strong modulation below 1 Hz that is not in the drawing (see finding 2).

## 2. On the harmonic carrier, the measured picture under the plane is scaled to a cell the plane cannot show

**Claim (B7 and B1):** the measured spectrum is shown "on the same axes, so drawn and heard can be compared by eye". B1 says the plane runs from 1 to 64 Hz on each side, with a seam at ±1 Hz.

**Evidence:** `measured_picture` takes its peak over every rate except 0 (`peak = level[:, np.abs(rates) > 0].max()`). In tab.js, the measured plot leaves the seam transparent and maps every other pixel to a rate of at least 1 Hz. I ran /tmp/review_draw_modulation/peak.py at 3 s, seed 1, without bands:

```
harmonic example peak at rate 0.33 dens 0.17 ; best visible cell is 11.0 dB below it
harmonic B9 peak at rate 0.33 dens 0.17 ; best visible cell is 15.1 dB below it
```

With the tab's default band (2 octaves at 500 Hz), the visible peak is 11.3 dB and 12.8 dB below the scale's top. On tones and noise, the peak is a visible cell (0.0 dB).

On the harmonic carrier, then, the brightest visible cell sits 11–15 dB below the top of the 40 dB color range, and the peak that sets the scale is never drawn.

**What should change:** Take the picture's peak over the rates the plane shows (|rate| ≥ 1 Hz). Or say in B7 that the harmonic carrier's strongest modulation is below 1 Hz and is not shown.

## 3. The built code lowers the depth silently, which B5 rejected

**Claim (B5):** "(b) the field, and the depth lowered silently to what fits" is rejected: "hiding it or changing it silently would confuse." The "As built" paragraph describes only the button.

**Evidence:** `src/sonore_sketch/draw_modulation.py` defines `NEAR_MISS = 0.9`. When sonore names a depth that is at least 90% of the one asked, `steps` retries at `min(fits, depth) * factor` and returns that sound without a word to the page. `test_a_near_miss_is_heard_at_the_depth_that_fits` tests this: a depth 5% too deep is heard, not refused. The document never mentions this behavior.

**What should change:** Add a dated "What came of it" line to B5 that names the 10% rule and why it exists (Cho hit "at most 0.2 fits" at 0.2). Either have the page say "heard at depth X", or record that Cho accepted a silent lowering of up to 10%.

## 4. The reason given for the 0.005 margin is wrong: the depth that fits does not depend on the depth asked

**Claim (B5, "As built"):** "the limit moves by a few thousandths with the depth asked for (the page check saw 0.27 named at 0.95, then 'at most 0.261' at 0.27)". tab.js `failed()` repeats this.

**Evidence:** In sonore, `from_blobs` scales the magnitudes linearly with `rms_depth`, and the random phase does not depend on depth. So `fits = depth * mean / max(mean - rebuilt)` cancels the depth. I ran /tmp/review_draw_modulation/depth.py (tones; 2 and 3 s; seeds 1–3; three drawings; depths 0.95, 0.5, 0.3, 0.27). Every row names the same depth at every depth asked, for example:

```
B9 3.0 1 0.95:0.258 0.5:0.258 0.3:0.258 0.27:0.258
three 3.0 2 0.95:0.226 0.5:0.226 0.3:0.226 0.27:0.226
```

The 0.27 then 0.261 observation must have come from a different draw or state, such as a New draw, which picks a random seed. The margin is still sensible, because sonore prints the depth to 3 significant figures and rounding up could fail. The stated cause is not the reason.

**What should change:** Give rounding as the reason, and drop "moves with the depth asked" in the document and in the tab.js comment.

## 5. Iterations cost far more than "about the number of iterations" times

**Claim (B4):** "it multiplies the time by about the number of iterations (B-M1)."

**Evidence:** The document's own B-M1 table gives 5 iterations on tones as 2.98 / 0.07 = 43 times at 1 s and 15.0 / 0.85 = 18 times at 10 s. My rerun gives 7.05 / 0.139 = 51 times and 42.7 / 1.25 = 34 times. sonore's docstring says "each iteration costs one analysis and one synthesis", and the analysis (0.26–1.09 s in B-M1) costs more than a tones synthesis. At the field's maximum of 10 iterations on 10 s, the document's own numbers give roughly 0.85 + 10 × (1.09 + 0.85) ≈ 20 s natively. That is an estimate, roughly 26–34 s with the 1.3–1.7 Pyodide factor.

**What should change:** Say that each iteration adds about one analysis plus one synthesis, which is 20–40 times the plain tones time for 5 iterations. Give the worst case (10 iterations, long durations).

## 6. B4 and B6 describe things the built page does differently

- **B4:** "`to_sound` reports no progress, so the page cannot count iterations, and Stop gives up by restarting the worker [read: `to_sound` takes no callback]." The built `draw_modulation.steps` runs the iterations itself, one at a time, and yields `(i + 2) / (iterations + 1)` with `shared.iteration_text` after each. The worker forwards `{type: "step", fraction, text}` messages (app/worker.js lines 12 and 222), and app/engine.js line 245 "stops the running one between steps". `test_steps_report_progress_and_give_the_same_sound` tests this. The page does count iterations.
- **B6:** "a 'New draw' button that adds 1 to it." tab.js line 312 calls `randomSeed(state.seed)`, which app/seed.js describes as "a whole number below SEED_LIMIT [100000] ... never the one in use". The seed is random, not +1.

**What should change:** Add dated "What came of it" lines to B4 and B6.

## 7. B-M2's measurement passes by construction: its search box is about the blob's width

**Claim (B-M2):** "The energy lands where the blob is", and peaks "wander within the blob's width ... so these are not errors."

**Evidence:** `peak_near` searches only ±3 Hz and ±0.6 cyc/oct around each blob. For the 8 Hz blob that is 5–11 Hz, about the one-standard-deviation range of 5.7–11.3 Hz that the document quotes. So any sound reports a peak "near" each blob. I ran /tmp/review_draw_modulation/box.py on a drawing with a single blob at (−16 Hz, 3 cyc/oct), far from both B9 blobs:

```
1.0 [(1.0, 0.0, 33.48), (7.0, 1.01, 21.01)]
3.0 [(4.0, 0.0, 20.97), (9.67, 0.51, 22.12)]
```

The script reports "peaks" at (4.0 Hz, 0) and (7.0 Hz, 1.01) with nothing drawn there. The test `test_a_blob_is_heard_where_it_is_drawn` searches widely (|rate| 1–40 Hz, density ≤ 4), so it does support the claim, for one blob with rate_width 0.3. The table does not.

Also, the document's own 0.6 s row (density 1.35 for a density-1 blob of width 0.25) lies 1.4 standard deviations away, not "within the blob's width".

**What should change:** Search the whole plane (excluding |rate| < 1), as the test does, or cite the test in place of the table.

## 8. Several numbers no longer reproduce on the pinned sonore, and the document still says 0.5.0

**Claim ("How the claims are verified"):** the numbers come from the script, "which runs sonore 0.5.0".

**Evidence:** The pin is `sonore>=0.11,<0.12`, and the installed version is 0.11.0. Rerunning the script gives these differences:

- B-M2, 0.6 s row, 8 Hz blob: the document has "10.00 Hz, 1.35"; the rerun gives "6.67 Hz, 0.85".
- B-M2, 10 s row, 4 Hz blob: the document has "4.30 Hz"; the rerun gives "3.80 Hz".
- B-M4, tones, 0 iterations: the document has 25.2 dB; the rerun gives 28.5 dB. B4's "25 → 33 dB" becomes 28.5 → 33.1. That is 4.6 dB, not about 8 dB, so the main argument for iterations is weaker.
- B3's "26 dB on tones" is 28.7 dB now.
- B-M1 times are 1.3–7 times slower here (for example, the analysis takes 1.87 s against 0.26 s at 1 s). This may be load on this machine, so I do not count it as a failure.

B-M3 (0.342 and 0.252) and the noise rows of B-M4 (14.7 and 21.6 against 14.6 and 21.7) do reproduce.

**What should change:** Rerun the script on the pinned sonore, update the tables, and record the version that was used.

## 9. Smaller points

- **"What sonore provides" misreads `to_sound`.** The document has `.to_sound(carrier="tones"|"noise"|Sound, ...)` [read]. sonore 0.11.0's signature is `carrier: Literal["tone"] | Sound`, and its docstring says "there is no `"noise"` carrier here". The tab builds the noise carrier itself (`shared.modulation_carrier`).
- **The data model omits fields.** It leaves out `f0` and `bands`, which the built state has (see the docstring of src/sonore_sketch/draw_modulation.py).
- **Order of work, step 2, uses an old name.** It names `blobs.py`; the module is `draw_modulation.py`.

## Checked and held up

- `from_blobs`'s symmetrization `(p(r,d) + p(−r,−d))/2` matches sonore (`np.roll(power[::-1, ::-1], 1, axis=(0, 1))`) and model.js `power()`. The JS fixture tests pass (`node --test tests/js/draw_modulation.test.mjs`: 11 of 11).
- Grid: rates ±500 Hz in steps of 1/duration, and densities up to 5.915 cyc/oct at 12 bands per octave over 100–6400 Hz (36 densities).
- The ModulationBlob definition, the rate-0 refusal text and the refusal message format match the sonore source.
- B-M3: 0.342 (one blob) and 0.252 (three blobs) reproduce exactly, and the default depth of 0.2 fits.
- sonore's docstring does give "about 0.28 for a one-blob target".
- B-M2's width figure: 8 × 2^±0.5 = 5.66–11.31 Hz is correct.
- B-M1's Pyodide estimates (4–5 s; 20–25 s) follow from the table and app.md M1's factor of 1.3–1.7.
- B9's change: the example blob (2 Hz, 0.5 cyc/oct) fits depth 0.2 for seeds 1–3 at every duration tried (0.5–30 s).
- B8: the note below 2 s is built (`COARSE_BELOW_S = 2`).
- Picking order (selected blob's handles, then the nearest center within 8 px, then the smallest enclosing ellipse) matches tab.js `pick()`.
- The harmonic carrier refuses iterations without bands, as B3 and bands.md K-M5b say.
- `python -m pytest -q tests/test_draw_modulation.py`: 45 passed.
