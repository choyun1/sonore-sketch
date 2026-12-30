# Adversarial review: docs/design/tabs/draw_path.md

Reviewer: a fresh Claude agent. It was given the document, the code and data the document depends on, and the cited sources. This is Claude checking Claude, so it may share blind spots with the author. It does not replace a review by Cho.

Environment: sonore 0.11.0 and a 4-core container. The load average was about 17 during the runs, so absolute timings are noisy. Ratios measured within one run are reliable.

Scratch scripts are in /tmp/review_draw_path/. `tools/measure_draw_path.py` needs `h5py`, which is not installed. It was run in a venv at /tmp/review_draw_path/venv that adds `h5py`.

## Findings, most important first

### 1. Elevation -40°, the bottom of the track, is refused at azimuths 45°, 135°, 225° and 315°. The float32 positions in the shipped .npz cause it.

Claim ("What sonore provides"): "every elevation from −40° to 90° in 1° steps, at every azimuth in 1° steps, renders, and −41° and below is refused [measure: a sweep at 1.4 m]. So the tab keeps elevation within −40° to 90°."

Evidence:
- `tools/make_hrirs.py` stores `positions` as float32. After loading, the lowest ring sits at -40.00000118°, not at -40°.
- `draw_path.elevation_at` clips to exactly -40, and `withElevation` in model.js clamps to it. Dragging the track to its bottom therefore puts the source at exactly -40°.
- `python /tmp/review_draw_path/elev.py`, using `draw_path.hrirs()` (the shipped npz, padded):
  `elevation -40.0: 4 of 360 azimuths refused; first few [45.0, 135.0, 225.0, 315.0]`.
  The same result comes from the unpadded npz. -39.999° and above refuse nothing.
- The same sweep on the float64 SOFA (`venv/bin/python /tmp/review_draw_path/elev2.py`) refuses nothing. So the document's sweep holds for the SOFA file but not for the file the tab ships.
- End to end, `synthesize` with `elevation: -40` and `stroke: [[0, 1.0, 1.0]]` (a still source at 45° azimuth) raises sonore's raw error: "some directions fall in a gap in the measured directions, such as below the lowest measured elevation; cannot interpolate there". `[[0, 1.0, -1.0]]` does the same.
- A moving path hits this only at exactly 45.000° (1 of 2000 azimuths in 0.001° steps around 45°). The realistic trigger is therefore a single click at x = ±y with the elevation track at its floor.
- The sweep is tagged [measure], but `tools/measure_draw_path.py` does not print it. The document's own convention is that [measure] means "printed by tools/measure_draw_path.py".

What should change:
- Either store `positions` as float64 in `make_hrirs.py`, or clip elevation slightly inside the range (for example -39.99°).
- Add a test of `synthesize` at elevation -40 and azimuth 45°.
- Put the sweep in the measure script and run it on the shipped npz, not on the SOFA file.

### 2. The speed track shows speeds the sound does not move at: the 1/20 floor and the rescaling are not drawn.

Claims ("A speed track"): "the sound moves at c·r(s) ... and the track's axis is labeled in m/s". W8: "the track has a floor, 1/20 of its top".

Evidence:
- The track spans `SPEED_RANGE = [1/8, 8]`, a 64:1 range. The floor `SLOWEST = 1/20` of the fastest breakpoint therefore lies inside the range that can be drawn.
- `renderSpeed` in tab.js draws `speedPoints(state)`, the stored values without the floor. Its m/s labels are `relative * average`.
- `node /tmp/review_draw_path/floor.mjs` uses the default section with the track drawn as `[[0,1/8],[0.45,1/8],[0.55,8],[1,8]]` and a 2 s duration:
  - stored speed `[[0,0.45,0.55,1],[0.1699,0.1699,10.46,10.46]]`
  - `first half: track shows 0.52 m/s, sound moves at 1.59 m/s`, about 3 times faster than shown.
- `withSpeed` rescales after clamping, so a stored value (10.46) can exceed the track's top of 8. `speedPlot().y` does not clamp, so that part of the line is drawn above the plot area.
- The document says the floor exists, but not that the track will show something else where the floor applies.

What should change:
- Draw the floored curve, or make the floor at least the track's bottom, for example by making the track range 20:1 or the floor 1/64.
- Keep stored speeds within the drawn range after rescaling, or let the axis show them.
- Add a test that the plotted speed equals the speed of `timeline`.

### 3. Editing the speed track moves where on the path the elevation happens. This case is missing from W7.

Claim (A speed track): "Elevation stays on its time axis (W7 says why the speed track may not be on one)." W7 (a) is presented as the option where "each spot on the track is a fixed point on the path".

Evidence:
- `python /tmp/review_draw_path/checks.py`, section B, uses a straight 6 m pass with the elevation stepping to 60° at page time 0.5 s:
  - with no speed track, or an even one, the rise happens at azimuth 3°;
  - with speed `[[0,0.5,0.5,1],[4,4,0.5,0.5]]`, it happens at azimuth 53°.
- A user who lined up an elevation rise with a place on the path loses that alignment on every speed edit. W7 counts against option (b) that points slide under the cursor, but the chosen design gives the elevation track the same sliding.

What should change:
- State this trade-off in W7.
- Or consider putting elevation on the path's fraction too, or rescaling elevation times when speed changes.
- The strongest form of (b) also deserves a mention: keep the time-to-place mapping frozen during a drag and recompute on release. The document judges (b) only by the version where points slide during the drag.

### 4. A stroke through the head jumps 50 cm in one 10 ms step, and the top view does not show the jump.

Claims (Python side): "keep it at least 25 cm from the head center [estimate: a little more than KEMAR's head radius, so the path never passes through the head]". W3: "The top view shows this smoothed path, the one heard."

Evidence:
- `checks.py`, section E: a line from (-1, 0) to (1, 0) drawn in 1 s gives `largest step 0.500 m between t=0.500 and 0.510 s (50 m/s); median step 0.0200 m`. The points go `[-0.25,0],[-0.25,0],[0.25,0],[0.25,0]`.
- The radial clamp in `trajectory` flips the source from one ear to the other within one grid step, a 15 dB level change (1.4/0.25) included.
- `timeline` in model.js does not apply `MIN_DISTANCE`, so the dot on the top view crosses the head on a path the sound does not take.
- Separately, 25 cm is about three KEMAR head radii (roughly 8 cm), not "a little more". This is an [estimate] with no stated source, so the reviewer only flags the wording.

What should change:
- Route a path around the head along the 25 cm circle instead of clamping each point radially, or state that it jumps.
- Make the page's dot follow the clamped path.

### 5. W5's reason for 32 kHz holds for the noise source only.

Claim (W-M4/W5, and the module docstring): the tab renders at 32 kHz "since the cues that change most with elevation lie above the 8 kHz the page's 16 kHz reaches".

Evidence:
- Syllable train made at 32 kHz: `energy above 8 kHz -140.9 dB re total`, so nothing is there (the inline script in this review).
- The Draw speech example at 32 kHz has -37.2 dB above 8 kHz.
- A file is decoded at the page's rate (`decodeAudio(file, state().fs)` in app/sources.js, an `OfflineAudioContext` at `fs`). At 16 kHz it then holds nothing above 8 kHz after resampling to 32 kHz.
- So for 2 of the 4 sources, 32 kHz adds render time and no elevation cue.

What should change:
- Say this in W5.
- Consider decoding a file at 32 kHz for this tab.

### 6. Render-time claims (W-M5) cover only a dry tone on a straight line. The room option, which the tab offers, was not measured.

Claim (W-M5): "3 s at 32 kHz is about half a second in the browser, fine after each stroke."

Evidence:
- The rerun of `tools/measure_draw_path.py` printed `move_sound 10 s at 32 kHz ... median 1.51 s`, against the document's 1.08 s. This difference is within the noise of a loaded machine, so it is not an objection by itself.
- Within one run (`python /tmp/review_draw_path/timing.py`, repeated twice), the built `synthesize` on the default stroke at 3 s takes:
  - dry: 0.89 s and 0.74 s (two repeats);
  - room: 2.84 s and 3.10 s.
- So the room option takes about 3.5 times as long. At 30 s, the room render took 14.8 s natively.
- W-M5 also says the HRIR file is "fetched once when the tab opens". app/worker.js says "fetched the first time that tab asks for a sound", which matches the document's own Order of work, step 1.

What should change:
- Measure `synthesize` with the room and at the 30 s maximum.
- Fix the "when the tab opens" wording.

### 7. "Faster than sound does not come up" (W-M3) was measured without the stretch to the page's duration.

Claim (W-M3): "Faster than sound does not come up on an 8 m canvas."

Evidence:
- The script renders the flicks at their drawing time. The tab stretches every stroke to the page's duration, whose minimum is 0.05 s (`MIN_DURATION` in draw_speech/model.js).
- `python /tmp/review_draw_path/fast.py`: five in-and-out strokes toward the head, drawn over 5 s, played at duration 0.1 s, are refused (peak radial speed 529 m/s) with the tab's friendly message.
- The handling is right, but the stated conclusion is wider than what was measured.

What should change:
- Say that the limit is reached through short durations.

### 8. Stale versions and labels

- "runs sonore 0.6.0": the pin is now `sonore>=0.11,<0.12`, and the script prints `sonore 0.11.0`.
- The data model example has `"sonore": "0.8.0"`.
- "[measure: a request to raw.githubusercontent.com]" and the 1° elevation sweep are tagged [measure] but are not printed by the named script.

## Checked and held up

- W-M1 reproduces: refused at 100 cm and rendered at 120 cm as distributed, rendered down to 5 cm padded. IR onsets are 0.63–1.32 ms. The padded onsets fall in 4.5–5.5 ms (test passes). 1.4 m at 343 m/s is 180 samples at 44.1 kHz.
- The W-M2 table reproduces to the stated digits (raw 2.10/10.38 c; 30 ms 0.31/1.09 c; peak speeds 6.25/4.78 m/s).
- W-M2 run through the built `smoothed` with the 15 cm shape smoothing: wobble 0.25/1.05 c, and corners stray at most 6.2 cm from the hand's true path. The amendment does not undo the measurement.
- W-M3: 0/200 refused, raw or smoothed, at true peak speeds of 38–100 m/s.
- W-M4 band spreads reproduce: 1.6, 1.7, 3.6, 5.6 and 4.7 dB.
- Sizes: SOFA 1.17 MB; npz 1.24 MB, with the shipped file at 1,245,057 bytes; 710 × 2 × 512 at 44.1 kHz.
- MIT terms: quoted correctly ("It is provided without any usage restrictions"); 710 locations from -40° to 90° (hrtfdoc.txt).
- SADIE II: 8802 points for both KEMAR and KU100, Apache 2.0 (York database page).
- Speed scaling: the formula c = (∫ds/r)/duration is right. `withSpeed` scales so the time-averaged speed is 1, as stated. The Python and JS timelines agree (test passes).
- All 27 tests in tests/test_draw_path.py pass.
- `move_sound` refuses faster-than-sound and too-close paths as described (sonore spatialization.py).
- Playback peak of -1 dBFS (app/audio.js `PLAYBACK_PEAK`).
