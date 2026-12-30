# The Draw path tab

A proposed tab: draw where a sound goes around the listener with the mouse
or a pen, on a picture of the room seen from above, and hear it move, in
headphones, through sonore's `move_sound`.

Status: decided (2026-10-14). Cho chose W1 (b), the top view with an
elevation track, and accepted W2–W6 as recommended. Built
(2026-10-14): steps 1 to 4 of the order of work, on the same pull
request as this document. A speed track was proposed afterwards
(2026-10-14, "A speed track" below); Cho chose W7 (a), along the path,
and W8 stands at its recommendation. Built the same day.

Open issues: #156 (W9b). (#130 and #131 were fixed 2026-12-30; #151 and #152 were built 2026-12-30, W9 to W12.)

This project is AI-assisted: the document and `tools/measure_draw_path.py`
were drafted by Claude (Claude Code), for Cho to review.

## In short

sonore can render a sound moving around a listener, with each ear's
delay, level, and measured head-related filtering, but only from a path
written out as numbers. This tab lets a person draw the path instead: a
stroke on a top view of the listener sets where the sound goes, a track
below sets how high it is, and the result plays in headphones. The page
needs measured head responses it is allowed to serve, and a stroke drawn
with a mouse carries the pointer's steps and the hand's wobble.

What was built (2026-10-14): a Draw path tab that serves the MIT KEMAR
head responses with the page (1.2 MB), with the sound's travel time put
back so paths near the head render, smooths the stroke in time and in
shape, keeps elevation within the measured −40° to 90°, and renders at
32 kHz through `so.move_sound`. A speed track, laid out along the path,
was added the same day. The Python half is
`src/sonore_sketch/draw_path.py`, tested in `tests/test_draw_path.py`; the
page is `app/draw_path/`.

## Terms

- **HRIR** (head-related impulse response): the measured response from a
  sound at one direction to the entrance of each ear of a head or
  mannequin. A set of them, one per direction, is what makes a sound in
  headphones seem to come from a place.
- **KEMAR**: a standard acoustic mannequin of a head and torso, used for
  HRIR measurements. MIT KEMAR is one such set, measured at 1.4 m.
- **SOFA**: a standard file format for HRIR sets (read with `h5py`).
- **Azimuth** and **elevation**: the direction of a source around the
  head (degrees, 0° in front) and above or below ear height (degrees, 0°
  at ear height, 90° overhead).
- **ITD** and **ILD**: the differences in arrival time (microseconds) and
  level (dB) between the two ears.
- **Doppler**: the pitch shift of a sound whose distance to the ear is
  changing.
- **Cent**: a hundredth of a semitone, a unit of pitch difference.
- **RT60**: a room's reverberation time, in seconds, for the sound to fall
  by 60 dB. **Direct-to-reverberant ratio**: the level of the direct sound
  over the room's reflections, in dB.
- **CORS**: the web rule by which a server lets a page from another site
  fetch its files.
- **Pyodide**: Python compiled to run in the browser; the page runs sonore
  under it.
- **dBFS**: level in decibels relative to the largest value a sound file
  can hold.

## Why

Every tab so far draws a picture of the sound itself. This one draws where
the sound is. sonore can already render a source moving along any path
through measured HRIRs, with Doppler, distance, and a room
(`so.move_sound`, sonore's gallery page Moving sounds), but writing a path
as a `(times, points)` array is the opposite of playing with it. Drawing a
pass-by, a circle round the head, or a source that comes close and leaves,
and hearing it at once, is a quick way to hear what each cue does
[untested].

## How the claims are verified

As in the other tab documents, every number is tagged **[measure]**
(printed by `tools/measure_draw_path.py`, which runs sonore 0.6.0 natively on
a 4-core Linux cloud container, so it is not an independent check),
**[read]** (read from a source, named), or **[estimate]** (basis given).

(2026-12-30: the pin is now `sonore>=0.11,<0.12` in `pyproject.toml`, and
`tools/measure_draw_path.py` prints `sonore 0.11.0`; its output on 0.11.0
matches this document's W-M1 to W-M4 to the stated digits, by the
adversarial review below. Two numbers tagged [measure] are not printed by
that script: the 1° elevation sweep in "What sonore provides" and the
CORS request to raw.githubusercontent.com.)

## What sonore provides

- `so.move_sound(sound, trajectory, hrirs, *, room=None, drr_db=0, hop=5e-3)`
  renders a mono sound moving along a path [read:
  `sonore/spatial/spatialization.py`]. A `(times, points)` pair, `(N,)`
  times and `(N, 3)` Cartesian points in meters, interpolated linearly and
  held before and after, is exactly what a stroke becomes. Each ear reads
  the sound through its own smoothly changing delay, so distance changes
  give Doppler rather than comb filtering; a room tail (`so.synth_ir`) can
  be added at a chosen direct-to-reverberant ratio.
- It refuses a path that comes toward an ear faster than sound, and a path
  that comes closer than the HRIRs' own travel time allows (W-M1).
- `so.HRIRSet.from_sofa(path)` reads any SOFA `SimpleFreeFieldHRIR` file
  (needs `h5py`); `so.HRIRSet(irs, positions, fs)` builds a set from plain
  arrays, which needs nothing beyond NumPy. `HRIRSet.at` interpolates over
  directions, elevation included.
- Since sonore PR #194 (released in 0.7.0), `HRIRSet.at`
  and so `move_sound` refuse directions in a gap in the measurements, such
  as below the lowest measured elevation, instead of blending across it
  (sonore's `docs/design/spatial/elevation.md`). MIT KEMAR has the same
  hole as PKU-IOA: in sonore 0.7.0 every elevation from −40° to 90°
  in 1° steps, at every azimuth in 1° steps, renders, and −41° and below
  is refused [measure: a sweep at 1.4 m]. So the tab keeps elevation
  within −40° to 90°. (2026-12-30: this sweep holds for the float64 SOFA
  file, not for the file the tab ships. `tools/make_hrirs.py` stores the
  positions as float32, so the lowest ring loads at −40.0000012°, and on
  sonore 0.11.0 exactly −40° is refused at azimuths 45°, 135°, 225°, and
  315° and renders at the other 356 whole-degree azimuths; −39.999° and
  above refuse nothing. Measured by the adversarial review's
  `docs/design/reviews/2026-12-30/draw_path/elev.py` on `draw_path.hrirs()`; the sweep is not
  in `tools/measure_draw_path.py`. Issue #130.)
- `so.load_hrirs()` downloads PKU-IOA from sofacoustics.org, which a page
  cannot use (next section).

## Where the HRIRs come from

This is the tab's real cost. The page needs a measured set it may serve
itself or fetch from somewhere that allows it.

| Set | Directions | Distances | Elevation | Size | May sonore-sketch serve it? |
|---|---|---|---|---|---|
| MIT KEMAR, normal pinna (Gardner & Martin, 1995) | 710 | 1.4 m only | −40° to 90° | 1.17 MB SOFA [measure] | Yes: "provided without any usage restrictions", with a request to cite [read: sound.media.mit.edu/resources/KEMAR/hrtfdoc.txt] |
| SADIE II, KEMAR, or KU100 (Armstrong et al., 2018) | 8802 | one | yes | larger [estimate: 12× MIT's directions] | Yes, Apache 2.0, with the license file [read: york.ac.uk/sadie-project/database.html] |
| PKU-IOA (Qu et al., 2009), sonore's default | 793 per distance | 0.2–1.6 m, 8 shells | −40° to 90° | about 13 MB per distance [read: earlier investigation] | No: its terms of use are not published, so sonore only downloads the copy sofacoustics serves |
| A spherical head (ITD and ILD only) | any | any | none | none | Yes, but sonore has no such model; it would be new code, and it has no elevation |

Fetching from sofacoustics.org would need that server to send CORS headers.
This could not be checked: the cloud container's network policy refuses
the connection (HTTP 403 at the proxy, for both the PKU-IOA and the MIT
files). Even if it allows it, PKU-IOA costs 13 MB per distance per visit
and the page would depend on a server it does not control. GitHub's own
hosting does send `Access-Control-Allow-Origin: *` [measure: a request to
raw.githubusercontent.com; 2026-12-30: not printed by
`tools/measure_draw_path.py`, and not rerun], and the page's own files on GitHub Pages need
no CORS at all.

The synthesis server (`server/`) could use PKU-IOA, since it runs natively
and rendering there does not hand out the HRIRs. But then the same drawing
would sound different on the server and in the browser, which the app's
rule that a saved drawing makes the same sound in Python does not allow.

**So the recommendation is MIT KEMAR, served with the page,** converted
once to a compressed `.npz` of float32 arrays (1.24 MB at its own 44.1 kHz
and 512 taps [measure]), so the browser needs no `h5py`. It is the same
KEMAR mannequin as PKU-IOA, measured at one distance, with the same elevation
range (−40° to 90°) that sonore's elevation design note works with. What it lacks is distance:
nearer and farther than 1.4 m act through level (1/r) and travel time only,
with none of the near-field changes PKU-IOA measures below about 50 cm
[estimate].

## Measurements

**W-M1. MIT KEMAR as distributed only renders paths farther than about
1.2 m; with the travel time put back, any path renders.** [measure] Its IRs
start 0.63–1.32 ms in, so the 4.1 ms the sound took to travel 1.4 m was cut
off. `move_sound` treats a source nearer than 1.4 m as arriving earlier than
that, and below about 1.2 m the ear delay would be negative, so it refuses
("the path comes closer than sound can travel from it"). A line passing
100 cm in front is refused; 120 cm renders. Padding every IR with 1.4 m of
travel time (180 samples at 44.1 kHz) makes every distance down to 5 cm
render. This padding belongs in the tab's loader, not in sonore (W4).
(2026-12-30: reproduced on sonore 0.11.0 by `tools/measure_draw_path.py`,
in the adversarial review below.)

**W-M2. Strokes need smoothing, and 30 ms is enough.** [measure] A stroke
modeled as a hand drawing four minimum-jerk segments in front of the
listener (4 s, 1.5–3 m away, true peak speed 4.7 m/s), seen as the page
would see it: one pointer event per screen frame at 60 Hz, whole pixels of
a 600-pixel canvas 8 m across, frame time stamps against the hand's true
times scattered by 2 ms [estimate of event delivery jitter]. A 1 kHz tone
moved along it; the left ear's pitch with the slow Doppler (below 10 Hz)
removed, from 0.5 s to the last 0.5 s:

| Path | Peak speed | Pitch wobble, RMS | Pitch wobble, peak |
|---|---|---|---|
| a still source | 0 | 0.00 cents | 0.02 cents |
| the hand's true path | 4.69 m/s | 0.27 cents | 0.98 cents |
| raw events | 6.25 m/s | 2.10 cents | 10.4 cents |
| resampled every 10 ms, Gaussian SD 15 ms | 4.96 m/s | 0.52 cents | 2.4 cents |
| SD 30 ms | 4.78 m/s | 0.31 cents | 1.1 cents |
| SD 60 ms | 4.61 m/s | 0.30 cents | 1.0 cents |

Raw events give a path that changes speed at every event, 60 times a
second, which `move_sound` faithfully turns into a 60 Hz pitch flutter of
up to 10 cents; whether that is audible was not tested, but it is not in
the drawing. A 30 ms Gaussian brings it to the true path's level; 60 ms
adds nothing and would round corners more [estimate]. The wobble grows with speed, so
faster strokes gain more from it [estimate: the timing error is a fixed
fraction of each step].

**W-M3. Speeds faster than sound on an 8 m canvas.** [measure] Of
200 flicks across the whole canvas in 0.15–0.4 s (true peak speeds
38–100 m/s), `move_sound` refused none, raw or smoothed. The limit would
only matter on a canvas several times larger; the tab should still show
the refusal as a note ("this path moves faster than sound") rather than an
error. (2026-12-30: these flicks were rendered at their drawing time, but
the tab stretches every stroke to the page's duration, which can be as
short as 0.05 s (`MIN_DURATION` in `app/draw_speech/model.js`). Five
in-and-out strokes drawn over 5 s and played in 0.1 s reach a peak radial
speed of 529 m/s and are refused with the tab's note
(`docs/design/reviews/2026-12-30/draw_path/fast.py`). So the limit is reached through short
durations, not through the canvas's size.)

**W-M4. The other tabs' 16 kHz loses the strongest elevation cues.**
[measure] The median-plane HRTFs of MIT KEMAR (left ear, elevations −40° to
90° in 10° steps) spread across elevation by 1.6 dB (standard deviation,
averaged over the band) at 0.5–2 kHz, 1.7 dB at 2–4 kHz, 3.6 dB at
4–8 kHz, 5.6 dB at 8–12 kHz, and 4.7 dB at 12–16 kHz. At 16 kHz the sound
stops at 8 kHz, so the bands that change most with elevation are gone.
Elevation from a non-individual head is weak and confusable anyway
(Wenzel et al., 1993); cutting it at 8 kHz makes it weaker. So this tab
should run at 32 kHz (W5). (2026-12-30: this holds for sources that
have energy above 8 kHz. The adversarial review found the syllable train
made at 32 kHz has −140.9 dB re total above 8 kHz, the Draw speech example
−37.2 dB, and a recording is decoded at the page's rate
(`decodeAudio(file, state().fs)` in `app/sources.js`), so at 16 kHz it has
nothing above 8 kHz either. See W5.)

**W-M5. Render times at 16 and 32 kHz.** [measure] A straight pass, natively:
3 s takes 0.24 s at 16 kHz and 0.32 s at 32 kHz; 10 s takes 0.83 s and
1.08 s (median of three warm runs; the first run up to 0.3 s more). By the
1.3–1.7 factor between native and Pyodide (`../app.md`, M2) [estimate],
3 s at 32 kHz is about half a second in the browser, fine after each
stroke. The HRIR file is 1.2 MB, fetched once when the tab opens.
(2026-12-30: two corrections. The file is fetched the first time the tab
asks for a sound, as `app/worker.js` says and step 1 of the order of
work says, not when the tab opens. And these times cover only a dry
straight pass: in one run of `docs/design/reviews/2026-12-30/draw_path/timing.py` on a loaded
4-core container, the built `synthesize` on the default 3 s stroke took
0.89 s and 0.74 s dry and 2.84 s and 3.10 s with the room, about 3.5
times as long, and 14.8 s with the room at 30 s, all natively. The room
and long durations were not measured under Pyodide.)

## Proposed design

### Interface (sketch)

```
┌ … │ Draw path ────────────────────────────────────────── ▶ ■ ⤓ ⟲ ┐
│            front                                  │ Sound:       │
│        ·  ·  ·  ·  ·  ·                           │  syllables ▾ │
│     ·    ╭───╮ 2 m      ~~~~stroke~~~~>           │ Room:        │
│    ·     │ 1 │  ○ head (nose up, ears)            │  dry ▾       │
│     ·    ╰───╯ 1.4 m ring: measured here          │ Duration 3 s │
│        ·  ·  ·  ·  ·  ·                           │ Clear        │
│            back                                   │              │
├───────────────────────────────────────────────────┤              │
│ Elevation  90° ┊              ╱‾‾‾╲               │              │
│ (a track)   0° ┊────────────╱       ╲─────        │              │
│           −40° ┊                                  │              │
├───────────────────────────────────────────────────┤              │
│ result: the two ears' waveforms and spectrograms  │              │
└───────────────────────────────────────────────────┴──────────────┘
```

- **Top view.** The listener at the center, nose up, 8 m across, rings at
  0.5, 1, 2, and 4 m, and a marked ring at 1.4 m, where the HRIRs were
  measured. One stroke is one path; drawing again replaces it (a stroke
  is a performance, so editing points is not offered at first). A dot
  runs along the path while the sound plays.
- **Time.** The stroke keeps its own timing, how fast you drew each part,
  stretched to the page's duration, as every tab's drawing stretches with
  the duration (`../app.md`, Duration). Drawing slowly near the head and
  fast past it is how you make a source linger and then fly by.
- **Elevation** (W1, the fork for Cho) as a track below, on the same time
  axis, drawn with the Tracks primitive the Draw speech tab already has,
  from −40° to 90°, the measured range, flat at 0° until drawn.
- **Sound**: the sources the Erase tabs offer (syllable train, the Draw
  speech tab's sound, a recording), plus noise, which shows the spectral
  cues best [untested; noise has energy at every frequency the HRIRs
  shape, which is the basis].
- **Room**: dry, or a room tail (`so.synth_ir`) at a chosen RT60 and
  direct-to-reverberant ratio.
- **Headphones note**: the tab is meant for headphones, and says so.

### Data model

`{"draw_path": 1, "sonore": "0.8.0", "duration": 3.0, "fs": 16000, "source":
"noise", "room": "dry", "stroke": [[t, x, y], ...], "elevation": 0 or
[times, degrees]}`. As built, the page's `fs` stays the page's, and the
tab renders at 32 kHz whatever it says (W5). The raw stroke is stored (times in the stroke's own seconds, meters), not
the smoothed one, so the smoothing can change without breaking saved
drawings. (2026-12-30: the `"sonore"` field now holds the release the
page runs, 0.11.0 under the current pin; "0.8.0" above was the release
when this was written.)

### Python side

`sonore_sketch.draw_path.synthesize(state) -> so.Sound`, testable natively:
smooth the stroke (resample every 10 ms, Gaussian SD 30 ms), stretch it to
the duration, combine with the elevation track into `(times, points)`,
keep it at least 25 cm from the head center [estimate: a little more than
KEMAR's head radius, so the path never passes through the head], and call
`so.move_sound` with the padded MIT KEMAR set. The source is at RMS 1 and
the result is not normalized, so a near pass is louder than a far one;
the page scales both ears by one gain to a peak of −1 dBFS when it plays
or saves the sound, as it does every tab's.

(2026-12-30: two corrections to the 25 cm limit. First, 25 cm is about
three times KEMAR's head radius of roughly 8 cm [estimate, the review's
figure], not "a little more". Second, the limit is applied to each point
along the line to the head's center (`MIN_DISTANCE` in `trajectory`), so a
stroke straight through the head does not go around it: a line from
(−1, 0) to (1, 0) m drawn in 1 s jumps 0.50 m, from one ear's side to the
other, in one 10 ms step, against a median step of 0.02 m
(`docs/design/reviews/2026-12-30/draw_path/checks.py`, section E). The page's `timeline` in
`app/draw_path/model.js` does not apply the limit, so its dot crosses the
head on a path the sound does not take. Issue #131.)

### Changes sonore needs

None for the tab: `move_sound` takes the path as it is, and padding MIT
KEMAR with its travel time is a few lines in the loader. Two optional
sonore changes would make the same path work in a notebook without
copying that loader: an `"mit-kemar"` entry in `so.load_hrirs` (from
sofacoustics, with the travel time put back), and a clearer error when a
set's IRs lack their travel time. Neither is needed first.

## Decisions

**W1. How elevation is drawn.** This is the fork.
(a) **Top view only**, at ear height. The simplest tab; elevation is left
to sonore's gallery (the Up and down section on Binaural cues).
(b) **Top view plus an elevation track** over time, as sketched. Reuses the
Tracks primitive; one stroke and one track describe any path on the
measured sphere.
(c) **Two views**, top and side, each drawn on. Closer to drawing in 3D, but
one stroke sets only two coordinates, so the second view would edit the
first stroke's points, which is hard to make feel right.
*Recommended:* (b), built after (a): the top view first, the track as the
next step. Elevation is the least reliable cue here (W-M4), so it should not
hold the rest of the tab back, but a track is cheap once the tab exists.
*Decided (2026-10-14):* (b).
*What came of it (2026-10-14):* built as decided, the top view and the elevation track together
rather than one after the other: `elevation_at` and `trajectory` in
`src/sonore_sketch/draw_path.py` lift the path to the track's angle and
clip it to −40° to 90°, checked by
`test_the_elevation_track_lifts_the_path_on_its_sphere` and
`test_the_path_keeps_out_of_the_head_and_within_the_measured_elevations`
in `tests/test_draw_path.py`, and the tab's example plays in
`tools/check_page.py`.
*What came of it (2026-12-30):* the bottom of the track, exactly −40°, is refused at four
azimuths because the shipped positions are float32 ("What sonore
provides", note of this date; issue #130).

**W2. Which HRIRs.** MIT KEMAR served with the page, SADIE II, PKU-IOA
from the server only, or a spherical head. *Recommended:* MIT KEMAR, for
the reasons above. SADIE II if more directions turn out to matter.
*Decided (2026-10-14):* as recommended.
*What came of it (2026-10-14):* built as recommended: `tools/make_hrirs.py` converts the
SOFA file to `src/sonore_sketch/data/mit_kemar.npz` (1,245,057 bytes,
710 directions × 2 ears × 512 taps at 44.1 kHz, rechecked 2026-12-30), and
`app/worker.js` fetches it for this tab. SADIE II was not taken up.
*What came of it (2026-12-30):* the conversion stores positions as float32, which is what
makes −40° fall a hair below the lowest ring (issue #130).
*What came of it (2026-12-30, later):* fixed in #130. `tools/make_hrirs.py`
stores the directions as float64, so the ring loads at −40°, and
`tests/test_draw_path.py` renders −40° at the four azimuths.

**W3. Smoothing.** *Recommended:* resample every 10 ms and smooth with a
30 ms Gaussian (W-M2), applied in Python so a saved stroke is smoothed the
same way everywhere.
*Decided (2026-10-14):* as recommended. Amended the same day at Cho's
request ("smooth out the trajectory"): the 30 ms Gaussian takes out the
pointer's steps but not the hand's wobble, so the shape is then smoothed
along the path with a 15 cm Gaussian [estimate: 10 to 20 cm looked smooth
on a wobbly test stroke without rounding its corners much], mirrored
through each end so a straight end stays where it was drawn, and each
point keeps its time. A Smoothing slider sets that width from 0 to 50 cm
(`"smoothing"` in the section, 0.15 when absent). The top view shows this
smoothed path, the one heard.
*What came of it (2026-10-14):* built as amended: `smoothed` and `smooth_shape` in
`src/sonore_sketch/draw_path.py`, checked by
`test_smoothing_takes_out_the_pointers_steps_but_keeps_the_path` and
`test_the_shape_smoothing_takes_out_the_hands_wobble_and_keeps_straight_ends`.
The 15 cm width was set by looking at one test stroke, not measured
further.
*What came of it (2026-12-30):* with the 15 cm shape smoothing added, the W-M2 stroke has a
pitch wobble of 0.25 cents RMS and 1.05 cents peak, and its corners stray
at most 6.2 cm from the hand's true path (`docs/design/reviews/2026-12-30/draw_path/wobble_built.py`),
so the amendment does not undo W-M2. The top view shows the smoothed path
but not the 25 cm head limit, so on a stroke through the head it shows a
path the sound does not take ("Python side", note of this date; issue #131).
*What came of it (2026-12-30, later):* fixed in #131. `withSpeed` stores
each speed at least `SLOWEST` of the fastest and within the track's range
after rescaling, `speedPoints` draws a saved track with the same floor,
and `timeline` keeps the path 25 cm from the head's center as
`trajectory` does. `tests/js/draw_path.test.mjs` checks that the drawn
speed is the speed `timeline` moves at, within 0.02 octave.

**W4. Travel time.** *Recommended:* put the 1.4 m travel time back in the
loader (W-M1), not in sonore.
*Decided (2026-10-14):* as recommended.
*What came of it (2026-10-14):* built as recommended: `hrirs()` in
`src/sonore_sketch/draw_path.py` pads every IR with 1.4 m of travel time,
checked by `test_the_hrirs_have_their_travel_time_put_back` (onsets within
4.5 to 5.5 ms) and `test_a_path_close_to_the_head_renders`. Neither
optional sonore change was made.

**W5. Sampling rate.** *Recommended:* 32 kHz for this tab (W-M4, W-M5),
unlike the others' 16 kHz.
*Decided (2026-10-14):* as recommended.
*What came of it (2026-10-14):* built as recommended: the tab renders at 32 kHz whatever
the page's `fs` says, checked by
`test_the_path_renders_in_two_channels_at_the_tabs_rate`.
*What came of it (2026-12-30):* the reason holds for noise and the Draw speech sound, which
have energy above 8 kHz, but not for the syllable train (−140.9 dB re
total above 8 kHz) or for a recording, which is decoded at the page's
rate first (W-M4, note of this date). For those two sources 32 kHz adds
render time and no elevation cue. Whether to decode a recording at 32 kHz
for this tab is left for Cho (#151). (2026-12-30, later: answered under
W9 and W9b.)

**W6. Timing.** The stroke's own timing stretched to the page's duration,
or a constant speed along the drawn shape. *Recommended:* the stroke's own
timing; speed is half of what a moving sound is.
*Decided (2026-10-14):* as recommended.
*What came of it (2026-10-14):* built as recommended, checked by
`test_the_stroke_is_stretched_to_the_duration_and_keeps_its_pace`. The
same day the speed track below was added; with `"speed": null` the
drawing's own timing is kept (`test_no_speed_track_keeps_the_drawings_timing`).

## A speed track (2026-10-14)

Using the drawing's own timing (W6) worked, but Cho found it hard to
control: the hand's own speeding up and slowing down, at corners above
all, becomes the motion, and nothing on the page shows the speed. A
speed track under the top view, like the elevation track, makes the
speed something you see and edit.

- **What it holds.** Relative speed: faster here, slower there. Its
  scale is set by the duration: the page scales it so the trip from the
  start of the path to its end takes exactly the duration. With speed
  r(s) at arc length s along the path, the sound moves at c·r(s), where
  c = (∫ ds / r(s)) / duration, and the track's axis is labeled in m/s
  for the current duration, so changing the duration relabels the axis
  and leaves the shape alone.
- **Where it starts.** The speed you drew, smoothed as now (W3), so
  nothing changes until you edit the track. Drawing a new path resets the
  track to the new drawing's speed. An "Even speed" button sets it flat.
- **Seeing the place.** Hovering or drawing on the track puts a marker on
  the matching point of the path, and the playhead runs along both while
  the sound plays.
- **Elevation** stays on its time axis (W7 says why the speed track may
  not be on one).

**W7. The speed track's horizontal axis.** (a) **Distance along the
path**, from its start to its end: each spot on the track is a fixed
point on the path, so the marker under the cursor stays put while you
draw speed. It cannot show a pause, since standing still covers no
distance (W8). (b) **Time**, like the elevation track: the two line up,
but slowing one part pushes every later point to a later time, so the
point under the cursor slides while you draw. *Recommended:* (a).
*Decided (2026-10-14):* (a).
*What came of it (2026-10-14):* built as decided: `speed_times` in
`src/sonore_sketch/draw_path.py` and the speed track in
`app/draw_path/tab.js`, with an Even speed button; checked by
`test_an_even_speed_track_moves_at_one_speed_whatever_the_drawing`,
`test_a_slower_part_of_the_speed_track_takes_longer`, and
`test_the_page_puts_the_path_in_time_as_python_does`.
*What came of it (2026-12-30):* a trade-off this decision did not state. Because elevation
stays on page time while speed is laid out along the path, editing the
speed moves where on the path the elevation changes: on a straight 6 m
pass with elevation stepping to 60° at 0.5 s, the rise comes at azimuth
3° with an even speed and at 53° with speed `[[0,0.5,0.5,1],[4,4,0.5,0.5]]`
(`docs/design/reviews/2026-12-30/draw_path/checks.py`, section B). So the chosen design gives
the elevation track the sliding that counted against (b). Two options
not weighed here: put elevation on the path's fraction too, or keep (b)
but freeze the time-to-place mapping during a drag and recompute it on
release. Not taken up; for Cho (#152). (2026-12-30, later: Cho chose to put
elevation on the path's fraction too; built under W10 to W12.)

**W8. The slowest speed.** With (a), a speed of zero would take forever,
so the track has a floor, 1/20 of its top [estimate: slow enough to
hear as lingering, and it keeps one segment from taking nearly all the
duration]. A pause, if wanted, would be a separate "hold here" mark
rather than a speed. *Recommended:* the floor, and no hold mark until
asked for.
*What came of it (2026-10-14):* built as recommended: `SLOWEST = 1 / 20` in
`src/sonore_sketch/draw_path.py`, checked by
`test_the_speed_track_has_a_floor`; no hold mark.
*What came of it (2026-12-30):* the floor lies inside the track's drawn range (1/8 to 8,
a 64:1 range), and the track draws the stored speeds without it, so the
track can show speeds the sound does not move at: with the track drawn
at 1/8 for the first half and 8 for the second, over 2 s, it shows 0.52
m/s for the first half while the sound moves at 1.59 m/s
(`docs/design/reviews/2026-12-30/draw_path/floor.mjs`). Rescaling after clamping can also
store a speed above the track's top (10.46 here), drawn above the plot
area. Issue #131.

Data model: the paths section gains `"speed": null` (the drawing's own
timing, as saved drawings have) or `[fractions, speeds]`, breakpoints at
fractions of the path's length from 0 to 1 and relative speeds. The
Python side turns them into times along the smoothed path; the stroke's
own times then set only its shape. As built, the page keeps the stored
speeds scaled so that 1 is the average speed, interpolates them on a log
scale as the track shows them (from 1/8 to 8 times the average), and its
own timeline of the path matches the Python side's (`tests/test_draw_path.py`).

## Recordings at 32 kHz and elevation along the path (2026-12-30)

This section answers #151 and #152, which the adversarial review raised
under W5 and W7. Cho chose a direction for each on 2026-12-30: keep
recordings up to 32 kHz, and lay the elevation track along the path as
the speed track is. The decisions below are the details that choice
leaves open, for Cho to answer before the build.

**W9. The rate a recording is kept at.** A recording reaches the page in
two ways, and both keep it at the page's rate, 16 kHz, today. An opened
file is decoded at that rate (`decodeAudio(file, state().fs)` in
`app/sources.js`). A take from the microphone is resampled to it when
recording stops (`resample(samples, micFs, state().fs)` in
`stopRecording`), and the microphone is asked for that rate while
recording, so that Draw a voice can track the pitch live, which it does
only at the page's rate and up to 16 kHz (streaming.md, L7). Either way
the saved file stores 16-bit samples with their rate
(`"recording": {"name", "fs", "pcm16"}`). Python already resamples a
recording whose `fs` differs from the rate a tab asks for
(`sources.recording`), and Draw path asks for 32 kHz, so the Python
side needs no change. (a) Keep every recording at 32 kHz. (b) Keep it at
its own rate, capped at 32 kHz: a file at 16 kHz or below stays as it
is. (W9b takes up the microphone.) (c) Keep a 16 kHz copy for the other
tabs and a 32 kHz copy for Draw path.
*Recommended:* (b). A file at 16 kHz or below is then stored and heard
exactly as today on every tab, and only recordings that have something
above 8 kHz grow. (a) adds nothing for such files, since upsampling adds
no content above a file's own Nyquist frequency, and it would change
what the other tabs hear from them. (c) stores the recording twice.

What it costs [estimate: from the sizes, not measured]: a 30 s recording
at 32 kHz is 1.92 MB of samples (2.56 MB as base64) in a saved file,
against 0.96 MB (1.28 MB) today. The other tabs then resample such a
recording from 32 to 16 kHz with `scipy.signal.resample_poly` instead of
taking the browser's 16 kHz decode, so their sound from a newly opened
high-rate recording may differ slightly from today's; the build measures
that difference and lists it in `CHANGELOG.md`. A file saved before
keeps its 16 kHz recording and plays as it did.
*Decided (2026-12-30):* (b), as recommended (Cho, "yes all as
recommended").
*What came of it (2026-12-30):* built in `decodeRecording` in
`app/sources.js`. A browser does not say a file's own rate, so the page
decodes the file at 32 kHz, measures the share of its power above the
page's Nyquist frequency (`shareAbove`, a Kaiser-windowed sinc lowpass
set 300 Hz above it), and keeps the 32 kHz decode only if that share is
above −60 dB (`HIGH_SHARE_FLOOR`); otherwise it decodes the file at the
page's rate, as before. So a file at 22.05 or 44.1 kHz is kept at 32 kHz,
not at its own rate. `tools/measure_recording_rate.py`, in headless
Chromium 159 (one run, 3 s files), found −67.6 dB above 8 kHz for white
noise at 16 kHz and −68.3 dB for noise up to 7.8 kHz at 16 kHz, both kept
at 16 kHz, and −4.1 dB for white noise at 44.1 and 48 kHz, kept at 32 kHz.
Deciding took 0.43 s for 30 s at 44.1 kHz. The other tabs' copy of a file
kept at 32 kHz, which Python now resamples to 16 kHz, differs from the
browser's 16 kHz decode they took before by +0.13 dB or less below 4 kHz,
+0.9 dB at 5 to 6 kHz, +3.0 dB at 6 to 7 kHz, and +5.3 dB at 7 to 8 kHz
(white noise at 44.1 kHz): Chromium's own 16 kHz decode rolls off above
about 5 kHz, and `resample_poly` does not. This is more than the
"slightly" estimated above; it is in `CHANGELOG.md`. Another browser
resamples differently and was not measured. The size of a saved file
was not measured; the estimate above stands.

**W9b. A take from the microphone.** The recorder asks the browser to run
the microphone at the page's rate (`new AudioContext({ sampleRate })` in
`app/recorder.js`), so when the browser agrees, the take never has
anything above 8 kHz to keep. (a) Leave microphone takes at the page's
rate, so live pitch tracking stays as it is, and say in Draw path's hint
that a microphone take gives no height cues above 8 kHz. (b) Record at
the microphone's own rate, up to 32 kHz, and resample each block to the
page's rate for the live pitch and pictures in the page; this is untested
for speed, and the live pitch already falls behind above 16 kHz
(streaming.md, L7), so it may not keep up [untested].
*Recommended:* (a) now, with (b) as a ticket. (b) changes the live
recording path that streaming.md measured, for one tab's cue.
*Decided (2026-12-30):* (a), as recommended.
*What came of it (2026-12-30):* microphone takes are unchanged; (b) is
#156, and the README says that a take has no sound above 8 kHz.

**W10. How the elevation track is stored.** Today it is `"elevation"`,
a number of degrees or `[times, degrees]` over the page's time. A saved
page file or link does not carry the Draw path section's format number:
the number is added when the section is read (`tabState` in
`app/document.js`, `page.py`) and taken off when it is saved, so raising
it would not tell old files from new ones. Nor can the shape: a
`[times, degrees]` track over 1 s or less looks like
`[fractions, degrees]`. (a) Keep the key, store fractions, and raise the
page document's version from 3 to 4, with `upgrade` in both languages
converting older files. (b) A new key, `"elevation_along"`, a number or
`[fractions, degrees]`; a section with the old `"elevation"` is
converted and the old key dropped when it is opened, with no change of
version.
*Recommended:* (b). An old file can then never be read the wrong way,
whatever its version, and it needs no new page version. (a) keeps the
key's name but makes every reader of the document depend on the
version.
With elevation along the path, changing the duration no longer moves
it, so the code that stretches the elevation track when the duration
changes (`stretchSection` in `app/draw_path/model.js`) goes away.
*Decided (2026-12-30):* (b), as recommended.
*What came of it (2026-12-30):* built as `"elevation_along"` in
`src/sonore_sketch/draw_path.py` and `app/draw_path/model.js`; the page
converts an old section in `upgrade` (`app/document.js`) and Python in
`draw_path.upgrade`, which `trajectory` calls, so an old state is heard
the same either way. `stretchSection` is gone, checked by "the elevation
track stays where it is along the path when the duration changes" in
`tests/js/draw_path.test.mjs`.

**W11. Files and links saved with elevation in time.** They must keep
opening (AGENTS.md). A number of degrees needs no conversion. For a
track, the sound reads the elevation only at the smoothed path's own
points, on its 10 ms grid (`elevation_at(state, times)` in
`trajectory`). (a) Convert on opening with a breakpoint at each of
those points' fractions of the path, which gives the same elevation at
every point the sound uses, at the cost of up to about 3000 breakpoints
for 30 s. (b) Convert with about 200 evenly spaced breakpoints, which
are easier to edit but approximate. (c) Keep both kinds in the code for
good.
*Recommended:* (a), then the simplification a drawn elevation stroke
gets (`ELEVATION_TOLERANCE`, 1.5°), so the track stays editable; the
build measures how far that moves the elevation, and lists it in
`CHANGELOG.md`.
One case cannot be kept by any conversion. With `"speed": null`, a pause
in the drawing holds the sound at one place while time passes, and an
old track can change the elevation during that pause. Along the path
that change happens at a single fraction, so it becomes a step, and the
sound now jumps where it rose. A stroke of one point has a path of
length 0, so its track becomes one number: the elevation at the start.
The build counts how often this occurs in the examples and tests; it
cannot know about files people saved.
*Decided (2026-12-30):* (a), with the simplification, as recommended.
*What came of it (2026-12-30):* built in `draw_path.upgrade` and the
page's `upgradeSection`, which give the same track to 1e-4 of the path and
0.01° (`test_the_page_converts_an_old_track_as_python_does`). On a 6 m
pass with an old track over 2 s, with and without an uneven speed track,
the converted track has 5 and 6 breakpoints and stays within 1.21° and
1.35° of the old elevation at every point of the path; the test
(`test_an_old_elevation_track_is_laid_along_the_path_and_heard_within_the_tolerance`)
checks the bound, the 1.5° tolerance plus the rounding to 0.01°. A rise during
a pause becomes one step at most 2e-4 of the path wide
(`test_an_elevation_changed_during_a_pause_becomes_a_step`), and a path of
length 0 takes the first value. None of the app's examples or fixtures
holds an elevation track: they hold 0, which stays 0, and the
fingerprints did not move.

**W12. What the elevation track shows.** (a) The same horizontal axis
as the speed track, distance along the path, with the playhead running
along both. (b) Keep showing time, mapped from the path.
*Recommended:* (a), which is what Cho chose for #152: one axis for both
tracks, so the point under the pointer stays put while either is drawn.
It follows that the elevation cannot change while the sound stands
still (W11), which with the speed track's floor (W8) happens only with
`"speed": null` and a pause in the drawing.
*Decided (2026-12-30):* (a), as recommended.
*What came of it (2026-12-30):* built in `app/draw_path/tab.js`: the
elevation track is labeled in meters along the path, like the speed
track, and the playhead runs on both at the same place;
`test_the_elevation_stays_on_its_place_on_the_path_when_the_speed_changes`
checks issue #152's case, where the rise stayed halfway along with and
without the speed track that moved it to an azimuth of 53° before.

**Adversarial review of W9 to W12 (2026-12-30).** A fresh Claude agent
reviewed this section against the code it names, with only the
document and the code. This is still Claude checking Claude, and it does
not replace review by Cho. It found five points, all taken up above:
the first draft missed the microphone path in W9 and misdescribed the
live pictures; it proposed raising the section's format number, which
saved files do not carry (W10, now a new key); it missed elevation that
changes during a pause and the one-point stroke (W11); and it called an
exact conversion impossible, where breakpoints at the path's own points
give one (W11, now recommended). It also gave option (b) of W9 its
stronger form, which is now the recommendation. It confirmed the size
figures and that Python already resamples a recording to the tab's rate.

## Order of work

1. `tools/make_hrirs.py`: MIT KEMAR SOFA to
   `src/sonore_sketch/data/mit_kemar.npz`, with its citation and the MIT
   terms next to it. It sits in the package so that Python, the local
   engine, and the synthesis server find it; the worker fetches it the
   first time the tab makes a sound.
2. `sonore_sketch.draw_path` and its tests: stroke to `(times, points)`,
   smoothing, the head limit, `move_sound`.
3. The top view, playback with the moving dot.
4. The elevation track (W1 b).

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its
sources, and sonore 0.11.0, given only the document and what it cites. Its
scratch scripts are in `docs/design/reviews/2026-12-30/draw_path/` with its report. This is still Claude checking Claude, and it does
not replace review by Cho. It reproduced W-M1 to W-M4, the file sizes, the
MIT and SADIE II terms, the speed scaling formula, and all 27 tests in
`tests/test_draw_path.py`.

Fixed in this document:

- Editing the speed track moves where on the path the elevation happens,
  a case W7 did not state: the 2026-12-30 line under W7.
- The 32 kHz reason holds for noise and the Draw speech sound only, not
  for the syllable train or a recording: the notes under W-M4 and W5.
- Render times covered only a dry straight pass (the room takes about 3.5
  times as long), and the HRIR file is fetched on the first sound, not
  when the tab opens: the note under W-M5.
- "Faster than sound does not come up" was measured without the stretch
  to short durations: the note under W-M3.
- Stale version labels (sonore 0.6.0, 0.7.0, and "0.8.0" in the data
  model) and two [measure] tags the script does not print: the notes
  under "How the claims are verified", "What sonore provides", "Where the
  HRIRs come from", and "Data model".

Filed as issues:

- Exactly −40° is refused at azimuths 45°, 135°, 225°, and 315° because
  the shipped positions are float32; the review also asks for a test at
  that point and for the sweep to run on the shipped file: #130.
- The speed track does not draw the 1/20 floor, and rescaling can store
  speeds above its top: #131.
- A stroke through the head jumps 0.5 m in one 10 ms step and the page's
  dot does not follow the clamped path: #131. The review's point that
  25 cm is about three head radii, not "a little more", is answered in
  the note under "Python side".

The headings of W-M3 and W-M5 were reworded on 2026-12-30 to say what
each measures; they read "Faster than sound does not come up on an 8 m
canvas" and "Speed is fine at 32 kHz".

Not taken up:

- None. The review's suggestion to decode a recording at 32 kHz for this
  tab, and the alternatives it raises for W7, are recorded under W5 and
  W7 for Cho rather than decided here.

## References

Armstrong, C., Thresh, L., Murphy, D., & Kearney, G. (2018). A perceptual
evaluation of individual and non-individual HRTFs: A case study of the
SADIE II database. *Applied Sciences*, 8(11), 2029.

Gardner, W. G., & Martin, K. D. (1995). HRTF measurements of a KEMAR.
*The Journal of the Acoustical Society of America*, 97(6), 3907–3908.

Qu, T., Xiao, Z., Gong, M., Huang, Y., Li, X., & Wu, X. (2009).
Distance-dependent head-related transfer functions measured with high
spatial resolution using a spark gap. *IEEE Transactions on Audio, Speech,
and Language Processing*, 17(6), 1124–1132.

Wenzel, E. M., Arruda, M., Kistler, D. J., & Wightman, F. L. (1993).
Localization using nonindividualized head-related transfer functions.
*The Journal of the Acoustical Society of America*, 94(1), 111–123.
