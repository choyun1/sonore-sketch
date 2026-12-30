# Adversarial review: docs/design/tabs/draw_room.md

I reviewed the document against the code and data it depends on: src/sonore_sketch/draw_room.py, app/draw_room/model.js and tab.js, tools/measure_draw_room.py, the tests, sonore 0.11.0's `spatial/reverb.py` (the version installed and pinned), and the full text of Traer & McDermott (2016) from PMC5137703. My scratch scripts are in /tmp/review_draw_room/. I edited no repository file. This is still Claude checking Claude, so it may share blind spots with the author.

I found no serious problem with the core method. V3 reproduces, V4 reproduces, and the built tab follows the drawing as the document says. The findings below are ranked by how much they matter.

## 1. "A real room, inverted" is not sonore's inverted profile, except near 1 s

**Claim** (As built): "'Inverted' is sonore's `max + min - real`, scaled the same way." R4 also calls it "the paper's own example of a room listeners hear as wrong."

**Evidence.** The page takes max and min over its own 64 points (50 Hz to 8 kHz) in `model.js`, `startCurve`. sonore takes them over `synth_ir`'s 34 filter centers, which start at 20 Hz. sonore's real-room RT60 at 20 Hz is far below its value at 50 Hz: the 20 Hz fit slope is -0.12, against 0.91 at 52 Hz. So sonore's minimum, and with it the inverted curve, differs from the page's.

I compared the two on `synth_ir`'s bands at or above 50 Hz, with sonore's curve scaled to the same median (`node /tmp/review_draw_room/inv.mjs > /tmp/review_draw_room/inv.jsonl; python /tmp/review_draw_room/inv2.py`):

```
RT60 0.3 inv: page/sonore on bands >=50 Hz: 0.924..1.135, worst at 8000 Hz
RT60 1   inv: page/sonore on bands >=50 Hz: 1.008..1.013
RT60 3   inv: page/sonore on bands >=50 Hz: 0.980..1.616, worst at 570 Hz
RT60 10  inv: page/sonore on bands >=50 Hz: 0.368..3.684, worst at 490 Hz
```

At 3 s, the page's mid-frequency dip is 1.6 times as long as sonore's. At 10 s, clamping at the 10 s axis limit adds to the difference. The real-room start also differs at the 10 s end: 0.67 to 0.96 of sonore's, because its mid peak is clipped at 10 s. `tests/js/draw_room.test.mjs` checks only that the inverted curve dips in the middle at 1 s.

**Change.** Either say that the page's inverted curve is inverted over 50 Hz to 8 kHz and matches sonore's within about 1% only near 1 s, or compute it as sonore does, over sonore's bands. Also say that RT60 box values whose real-room curve goes past 10 s are clipped.

## 2. R8's "about 46 s" is wrong: the longest result is 40 s

**Claim** (R8): "At RT60 10 s and a 30 s source the result is about 46 s."

**Evidence.** The curve is clamped to at most 10 s at every point (`RT60_RANGE`). `synth_ir` makes the IR `decay_db * taus.max() / 60` long, so the IR is never longer than 10 s. Running a flat 10 s curve with a 30 s source (`python /tmp/review_draw_room/r8.py`) printed `longest possible result, s: 39.9999375`.

The 46 s figure looks like it came from scaling V1's scalar `synth_ir(8)` IR (12.67 s), whose slowest band is longer than the broadband RT60. The tab cannot build that. For the same reason, V1's and V2's 8 s rows time an IR longer than any IR the tab makes. That only makes them conservative.

**Change.** Say "at most 40 s". Optionally, note that the tab's IR is never longer than 10 s.

## 3. Claims about what listeners hear go beyond the paper and name no listener

**Claims:**
- Opening: `synth_ir` makes noise "which listeners cannot tell from a real room's".
- R7: "In headphones the decorrelated tails sound like a space around the listener; in mono the same room sounds narrower, as if heard through a doorway."
- R6: "leaves the source clear while the room is plainly audible."
- R10: different seeds give rooms "which sound the same."

**Evidence.**
- The paper's realism result was for its own IRs, played diotically, against real rooms of 0.51 to 1.19 s. It says: "Because the IR regularities we observed were monaural in nature, sound presentation was always diotic". It also says: "rooms were chosen from the surveyed locations with a range of T of 0.51—1.19 s". The result itself: "Listeners were unable to detect the ecological synthetic IRs as synthetic".
- sonore's own docstring (`synth_ir`): "In the paper, listeners could not tell IRs synthesized this way from real ones; sonore's have not been tested with listeners."
- The tab plays two independent tails (R7) and allows 0.1 to 10 s, both outside what the paper tested.
- The R6, R7 and R10 statements name no listener and no test.

**Change.** Attribute the realism claim to the paper's IRs under diotic presentation for 0.5 to 1.2 s rooms, and say sonore's IRs have not been tested with listeners. Either name who listened for R6, R7 and R10, or mark those statements as expectations to check by listening. R7's recommendation rests on its sound claim, so it should be marked untested.

## 4. The description of sonore no longer matches the sonore the tab runs on

**Claims:**
- "What sonore provides": "Each band's starting level comes from the paper's fit for that `rt60` too."
- R2: "The broadband RT60 for the paper's starting levels is the curve's median over the bands."
- "How the claims are verified": the script "runs sonore 0.8.0".
- As built: "on sonore 0.9.0".

**Evidence.**
- `pyproject.toml` pins `sonore>=0.11,<0.12`. `app/worker.js` has `SONORE_VERSION = "0.11.0"`. The `draw_room.py` docstring and the test fixture save `"sonore": "0.11.0"`. The measuring script printed `sonore 0.11.0`.
- In sonore 0.11.0, `synth_ir` no longer uses the RT60 for onset levels: "the paper's onset fits share one slope against RT60 across bands (Eq. S12), so once their median is removed the room's RT60 drops out: every room, and every curve, gets the intercepts' profile". I confirmed that all 35 onset slopes are equal (-8.93; `python -c` over `_model()`).
- No curve median is computed for a pair, so R2's sentence describes something that is not built. The output is the same, because the slope cancels: V4 still reproduces.
- The document has no dated line recording the move from 0.9 to 0.11.

**Change.** Add a dated "What came of it" line for the sonore upgrade. Note under R2 and "What sonore provides" that the onset profile does not depend on RT60. Update the script's docstring ("sonore 0.8's synth_ir takes one broadband RT60").

## 5. `measure_rt60`'s range is 82 Hz to 7.1 kHz, not 50 Hz to 8 kHz

**Claims:**
- "What sonore provides": "`so.measure_rt60(ir)` measures an IR's RT60 in 30 bands from 50 Hz to 8 kHz".
- R3: "50 Hz to 8 kHz is what `measure_rt60` can check at 16 kHz".

**Evidence.**
- `measure_rt60` builds `cosine_filterbank(30, 50, 8000)` and returns `filterbank.cfs[1:-1]`.
- In the built tab, the measured centers run from 82 Hz to 7149 Hz (`python /tmp/review_draw_room/asbuilt.py`: `f range 82-7149`).
- 7 of the 64 drawn points lie below 82 Hz and 2 lie above 7149 Hz, and none of them gets a dot.

**Change.** Give the measured range as 82 Hz to 7.1 kHz (band centers), and say that the lowest and highest points of the drawing are not checked. The 50 Hz to 8 kHz axis can stay.

## 6. The axis goes down to 0.1 s, below the paper's fit and below anything measured in V3

**Claim** (R3 and R4): RT60 axis and box from 0.1 s.

**Evidence.**
- sonore's `reverb.py`: "The rooms were fitted from a T of 0.2 s up (shorter ones were left out), so a shorter RT60 extrapolates."
- V3's shortest curve is 0.15 s.
- In the built tab, a flat 0.1 s curve gives only 16 to 18 of 30 bands within the page's 20% note, against 22 to 24 at 0.15 s (seeds 1 to 3; `python /tmp/review_draw_room/asbuilt.py`).

**Change.** Say that "A real room" below 0.2 s is extrapolated from the fit. Add the 0.1 s row to V3, or say that the shortest rooms are the least reliable.

## 7. "The bright room's 195 Hz band measures 33% long" is a three-seed average

**Claim** (V3): "(the bright room's 195 Hz band measures 33 % long)".

**Evidence.** By seed, the 196 Hz band's error is +62%, +22% and +16% (`python /tmp/review_draw_room/r8.py`). Their mean is 33%, and seed 1's +62% is the table's worst band.

**Change.** Say it is the mean over three seeds, with a range of 16 to 62%.

## Checked and held up

- V3's table reproduces exactly, to the rounded percentage (`OMP_NUM_THREADS=1 python tools/measure_draw_room.py`).
- V4 reproduces: identical at 1 s, with a largest difference of 3.6e-15 at 3 s, within the stated 4e-15.
- V1 and V2 timings are within about 1.5 to 2 times of the document on this container, with the same ordering. Machine noise is plausible. The tab-cost sums (0.2 s at 1 s, 1.7 s at 8 s) follow from the document's own numbers.
- R2 as built: sonore reads a pair by log-log interpolation, held flat at the ends, and refuses a non-ecological profile.
- `room()` is `synth_ir` from the curve, bit for bit (test passes).
- `measured()` removes the direct sound correctly: the results are identical at -20, 0 and +20 dB DRR.
- As built, the page follows the drawing. Most bands fall within 20% for real, flat, boomy, bright, notch and 10 s curves (24 to 30 of 30), with median errors of 3 to 9%.
- The clap result equals the IR, up to normalization (test).
- The result is the source length plus the IR length minus one sample, in two decorrelated channels (test).
- `realRoom` in JS matches sonore's ecological `band_rt60s` within 1e-5 (node test passes).
- Draw path's room is RT60 0.6 s (`ROOM_RT60 = 0.6`), and `move_sound`'s `drr_db` defaults to 0.0.
- The paper's facts hold:
  - 271 rooms: "of which 271 were measured".
  - Mid frequencies longest: "Mid frequencies reverberated longest whereas higher and lower frequencies decayed more rapidly".
  - The inverted profile was readily detected: "readily detected inverted frequency dependence as such for all three source types".
- R1's reason holds: the IR has no discrete echoes.
- The saved-state check refuses a wrong length, values out of range, a bad DRR, source or seed (tests), and the JS `check` mirrors it.
- All 14 Python tests and 11 JS tests for the tab pass.
