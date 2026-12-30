# The Draw a room tab

A proposed tab: draw how long a room rings at each frequency (its RT60
curve, from low to high) and hear a sound played in that room. The room's
impulse response comes from sonore's `synth_ir`, which follows Traer &
McDermott (2016): noise in cochlear bands, each band decaying at its own
rate, which listeners cannot tell from a real room's (2026-12-30: that
was shown for the paper's own IRs, played the same in both ears, against
real rooms of 0.51 to 1.19 s; sonore's `synth_ir` docstring says its IRs
have not been tested with listeners). The tab lets the
reader bend the curve away from a real room's and hear when the room
stops sounding real.

Status: built (see "As built" at the end). Cho asked for this tab on
2026-10-28 ("draw a voice and draw a room sound nice") and accepted every
recommendation (R1-R11) the same day. The sonore change in R2 was
released in sonore 0.9.0 the same day.

This project is AI-assisted: the document and `tools/measure_draw_room.py`
were drafted by Claude (Claude Code), for Cho to review.

Open issues: none. (#128 was fixed 2026-12-30.)

## In short

Traer & McDermott (2016) found that real rooms share a pattern in how long
they ring at each frequency: mid frequencies ring longest, lows and highs
die sooner, and every band decays exponentially. sonore's `synth_ir` makes
a room's impulse response from that pattern, but it took only one RT60 and
four named shapes, so there was no way to hear a room whose RT60 curve the
reader draws, and so no way to find for oneself where a room stops
following the pattern.

What was built: a tab where the reader draws a room's RT60 curve at 64
points from 50 Hz to 8 kHz, starting from a real room, a flat room, or a
real room inverted, and hears a source (a clap or one of Quilt a sound's
sources) played in that room, in two channels with its whole tail. sonore
0.9.0 gained the one change this needed (`synth_ir` takes a drawn curve,
R2). The RT60 measured back from the room made is plotted over the drawing,
because the method cannot follow every drawing (V3).

## Terms

- **Impulse response (IR):** the sound a room gives back to one click; any
  sound played in the room is the dry sound convolved with it.
- **RT60:** the time, in seconds, a sound takes to fall by 60 dB after it
  stops. A room's RT60 differs by frequency; the curve drawn here is RT60
  against frequency.
- **Broadband RT60:** one number for a room's RT60; in sonore it is the
  median of the bands' RT60s.
- **Ecological profile:** sonore's name for the paper's real-room RT60
  curve, its regression over 271 measured rooms.
- **Inverted profile:** the real-room curve turned upside down (slow where
  real rooms are fast), one of the paper's atypical rooms.
- **Direct-to-reverberant ratio (DRR), dB:** the level of the sound that
  arrives straight from the source against the level of the room's tail;
  high when close to the source, low when far.
- **Schroeder decay:** an IR band's energy summed backward from the end,
  a smooth curve from which the RT60 is read.
- **Decorrelated tails:** two tails made from independent noise, one per
  ear, with the same decay.

## Why

Every other tab draws a sound, or where a sound is. This one draws the
space the sound is in. Traer & McDermott found that listeners hear
reverberation through a few statistics: the decay is exponential, and
mid frequencies ring longest while lows and highs die sooner. With
those changed, the room may no longer sound like a real one, which is what the tab lets a reader try [untested]. sonore's
`synth_ir` already has the paper's atypical rooms as named options
(`rt60_profile="inverted"` and others), but a drawn curve lets the reader
find the edge for themselves: flatten the curve, make the highs ring
longest, carve a notch at 1 kHz, and listen.

It also pairs with Draw path, whose room is a fixed living room (RT60
0.6 s).

## How the claims are verified

Every number is tagged **[measure]** (printed by
`tools/measure_draw_room.py`, which runs sonore 0.8.0 natively on one core,
as Pyodide has none to spare, on a 4-core Linux cloud container, one run
of best-of-3 timings; it is not an independent check), **[read]** (read
from sonore's source, named), or **[estimate]** (basis given). Nothing here
was timed in a browser. (2026-12-30: the tab now runs on sonore 0.11.0,
the pin in `pyproject.toml` and `SONORE_VERSION` in `app/worker.js`; the
script printed `sonore 0.11.0` when the review reran it, and V3 and V4
came out the same.)

## What sonore provides

- `so.synth_ir(rt60, fs, *, drr_db=None, n_channels=1, decay_shape=,
  rt60_profile=, drr_profile=, rng=)` [read: `sonore/spatial/reverb.py`].
  It splits Gaussian noise into 32 cosine bands (20 Hz to 16 kHz, capped at
  half the rate), multiplies each band by an exponential decay, and sums
  them. Each band's RT60 comes from `band_rt60s(rt60, freqs,
  profile=)`: the paper's regression on 271 rooms, scaled to the broadband
  `rt60` (the median over bands), or one of four named variants. Each
  band's starting level comes from the paper's fit for that `rt60` too.
  (2026-12-30: in sonore 0.11.0 the starting levels do not depend on the
  RT60. The paper's onset fits share one slope against RT60 across bands,
  -8.93 in all 35 of `_model()`'s fits, so `synth_ir` gives every room the
  intercepts' profile, as its source comment says.)
  `drr_db` adds a direct impulse at that direct-to-reverberant ratio;
  `n_channels=2` gives two independent tails with one direct sound.
- `so.measure_rt60(ir)` measures an IR's RT60 in 30 bands from 50 Hz to
  8 kHz, by a line through each band's Schroeder decay from -5 to -25 dB.
  (2026-12-30: it builds `cosine_filterbank(30, 50, 8000)` and returns the
  centers without the two edge bands, so the measured centers run from
  82 Hz to 7149 Hz at 16 kHz; review script
  `docs/design/reviews/2026-12-30/draw_room/asbuilt.py`.)
- `Sound.convolve(ir)` applies the IR; a mono sound and a two-channel IR
  give two channels.

**What is missing.** `synth_ir` takes one number for the RT60 and one of
four named shapes for how it varies with frequency. There is no way to
hand it an RT60 for each band, which is what a drawn curve is. The pieces
it uses inside (`_decay_envelopes`, and `_model()`, which loads the
paper's fits from sonore's data folder) are private. So the tab cannot be
built on sonore 0.8 without either copying `synth_ir`'s synthesis into
sonore-sketch and reading sonore's private data, which is what the
2026-10-13 audit removed from the other tabs, or not drawing at all. R2 is
about that.

## Measurements

**V1. Time to make the IR.** [measure] `synth_ir` at 16 kHz, one core:

| RT60 | IR length | mono | two channels |
|---|---|---|---|
| 0.3 s | 0.45 s | 0.02 s | 0.04 s |
| 0.6 s | 0.70 s | 0.02 s | 0.06 s |
| 1 s | 1.23 s | 0.06 s | 0.12 s |
| 2 s | 2.68 s | 0.11 s | 0.22 s |
| 4 s | 5.82 s | 0.23 s | 0.57 s |
| 8 s | 12.67 s | 0.80 s | 1.28 s |

The IR is as long as its slowest band takes to fall 60 dB, which is
longer than the broadband RT60 because the middle bands ring longest.

**V2. Time to apply the IR, and the tab's whole time.** [measure] Convolving a two-channel IR
with a 2 s source takes 0.002 to 0.012 s; with a 30 s source, 0.025 to
0.04 s, whatever the RT60. With `measure_rt60` for the check plot (R9,
0.02 s at 0.6 s, 0.4 s at 8 s), the whole tab at RT60 1 s costs about
0.2 s natively, and at 8 s about 1.7 s. In the browser that is about
0.3 s and 2 to 3 s [estimate: by the factor of 1.3 to 1.7 in `../app.md`,
M2], plus making the source itself, as on every tab. No progress steps are
needed.

**V3. A drawn curve comes out as drawn, within about 5 % in most bands.**
[measure] The drawn curves below go through a prototype of R2's change in
the measuring script (`drawn_ir`: the drawing read off at each band by
interpolating in log frequency and log RT60). Each IR's decay was measured
back with `measure_rt60` (up to 7 kHz) and compared with the drawing, band
by band, over three seeds:

| curve | median error | worst band |
|---|---|---|
| flat 1 s | 4 % | 25 % |
| a real room, 1 s | 4 % | 25 % |
| inverted, 1 s | 4 % | 43 % |
| boomy (3 s low, 0.3 s high) | 6 % | 25 % |
| bright (0.4 s low, 2 s high) | 5 % | 62 % |
| a notch (1 s, 0.2 s at 1 kHz) | 7 % | 27 % |
| cathedral, 6 s | 2 % | 10 % |
| dead, 0.15 s | 11 % | 72 % |

The worst bands are below about 300 Hz, where the bands are wide enough
that a slow band rings into a fast neighbor (the bright room's 195 Hz band
measures 33 % long; 2026-12-30: that is the mean over the three seeds,
which give +62 %, +22 %, and +16 % for the 196 Hz band, by
`docs/design/reviews/2026-12-30/draw_room/r8.py`), and in very short rooms, where a 20 dB fall lasts only
a few hundredths of a second and the fit has little to go on. On the real-room
curve the prototype is sonore's own `synth_ir` (V4), and it misses by as
much, so this is the method, not the prototype. It is why R9 plots what was measured on
top of what was drawn.

(2026-12-30: the table stops at 0.15 s, but the tab's axis goes down to
0.1 s. In the built tab a flat 0.1 s curve has 16 to 18 of 30 bands within
the page's 20 % note, against 22 to 24 at 0.15 s, over seeds 1 to 3, by
`docs/design/reviews/2026-12-30/draw_room/asbuilt.py`. The shortest rooms are the least
reliable, and the paper's rooms were fitted from 0.2 s up, so "A real
room" below 0.2 s is extrapolated, as sonore's `reverb.py` says.)

**V4. The change leaves sonore's own rooms alone.** [measure] Given the
paper's real-room curve as a drawing, the prototype gives `synth_ir`'s
samples to within 4e-15 (identical at 1 s; the rest is rounding from
going through logarithms). R2's change keeps the scalar path as it is, so
every existing call stays bit-identical.

## Proposed design

### Layout (sketch)

    [ Source: (Syllable train v)           [ Open a file... ]           ]
    [ Start from: (A real room v)  RT60 [1.0] s     [ New draw ]         ]
    [ Direct to reverberant ---o--- 0 dB                                 ]
    [ RT60 (log, 0.1-10 s)                                               ]
    [   drawn curve, measured RT60 as dots                               ]
    [   ------------------------------------------ 50 Hz ... 8 kHz (log) ]
    [ The room's impulse response (spectrogram)  ][ Result spectrogram   ]

### The sound

The curve is stored as RT60s at 64 frequencies spaced evenly in log
frequency from 50 Hz to 8 kHz. `synth_ir` reads it off at its own 32 bands
(R2), with two channels (R7) and the chosen direct-to-reverberant ratio
(R6), from a seeded draw (R10). The source, at the page's duration, is
convolved with it and brought to one RMS, as on the other tabs. The
result keeps the room's tail (R8).

## Decisions

**R1. The tab's name.** The others are verb-first. Candidates: (a) Draw a
room; (b) Draw reverberation; (c) Draw an echo.
*Recommended:* (a). It is the name Cho used, it is plain, and it says
what is drawn without the word "reverberation". (c) is wrong: there are no
echoes, only a smooth decay.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as "Draw a room", after Draw path,
with the link `#tab=draw-a-room`; the IR has no discrete echoes, so the
reason against (c) holds.

**R2. How a drawn curve reaches sonore.** (a) A change in sonore: the
`rt60` of `synth_ir` and `band_rt60s` also takes a pair `(freqs, rt60s)`,
read off at each band by linear interpolation in log frequency and log
RT60 and held flat past its ends. The broadband RT60 for the paper's
starting levels is the curve's median over the bands. With a pair,
`rt60_profile` must be left at "ecological" (anything else is refused, as
it would have nothing to reshape). A single number works exactly as now,
bit for bit (V4). This needs a sonore release (0.9) before the tab is
built. (b) sonore-sketch builds the IR itself from public pieces
(`cosine_filterbank`, `TemporalEnvelope`), copying `synth_ir`'s loop and
reading the paper's fits from sonore's data folder. (c) No drawing: an
RT60 number and sonore's four named profiles (real, inverted,
exaggerated, reduced), which works on sonore 0.8 today.
*Recommended:* (a). It is about 15 lines in `sonore/spatial/reverb.py`
plus tests (a pair giving the same samples as the number for the
ecological curve, a flat pair measuring flat, a refused profile), and it
is the kind of thing sonore's philosophy says belongs in sonore. (b) puts
synthesis code and private data back in sonore-sketch, which the
2026-10-13 audit took out. (c) is a different, smaller tab. The sonore
repository is not reachable from this session, so the sonore pull
request is a separate piece of work.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* released in sonore 0.9.0: `synth_ir` and
`band_rt60s` take `rt60=(freqs, rt60s)`, read by log-log interpolation
held flat at the ends, and refuse a profile other than "ecological".
`room()` in `src/sonore_sketch/draw_room.py` is `synth_ir` from the curve,
bit for bit (`tests/test_draw_room.py`,
`test_the_room_is_sonores_from_the_curve`), and V4 reproduces.

*What came of it (2026-12-30):* the tab moved to sonore 0.10.0 on
2026-10-29 and to 0.11.0 on 2026-12-21; `tests/test_fingerprints.py`
passed unchanged both times. In 0.11.0 no median of the curve is computed
for a pair, because the starting levels no longer depend on the RT60 (see
"What sonore provides"); the output is the same, since the onset fits'
common slope cancels, and V4 still reproduces (largest difference 3.6e-15
at 3 s).

**R3. How the curve is drawn.** (a) Freehand, as a track is drawn on Draw
speech: drag across, and each column takes the value under the pointer,
on a log-frequency axis from 50 Hz to 8 kHz and a log RT60 axis from
0.1 to 10 s; (b) eight points at the octave centers (63 Hz to 8 kHz)
dragged up and down, like an equalizer.
*Recommended:* (a). It is the page's way of drawing and makes notches and
bumps easy. Eight octave points would hide the fact that the curve can be
anything. 50 Hz to 8 kHz is what `measure_rt60` can check at 16 kHz; the
IR's bands below 50 Hz take the value at 50 Hz.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as recommended: freehand strokes set
64 points on log axes, 50 Hz to 8 kHz and 0.1 to 10 s
(`tests/js/draw_room.test.mjs`, the stroke and range tests;
`tests/test_draw_room.py`, `test_the_points_run_from_50_hz_to_8_khz_on_a_log_axis`).

*What came of it (2026-12-30):* `measure_rt60` checks band centers from
82 Hz to 7149 Hz only, so 7 of the 64 points below 82 Hz and 2 above
7149 Hz get no measured dot (`docs/design/reviews/2026-12-30/draw_room/asbuilt.py`); the
50 Hz to 8 kHz axis stays.

**R4. Where the curve starts.** A "Start from" list redraws the curve: (a)
a real room (sonore's ecological profile), (b) flat, (c) inverted (a real
room upside down), with an RT60 box (the median, 0.1 to 10 s) that sets
the curve's overall length. The tab opens on a real room of 1 s.
*Recommended:* as stated. Starting on a real room and hearing it change
as you draw is the experiment; the inverted room is the paper's own
example of a room listeners hear as wrong. 1 s is a classroom or a small
hall, long enough to hear the shape at a glance. Changing the RT60 box
after drawing scales the drawn curve rather than replacing it.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as recommended, opening on a real
room of 1 s; see "As built" for how the real and inverted curves are made.
`tests/js/draw_room.test.mjs` checks the real room against sonore at 0.1
to 10 s, each start's median, and that scaling keeps the shape.

*What came of it (2026-12-30):* the page's inverted curve takes its max
and min over its own 64 points (50 Hz to 8 kHz), while sonore's takes
them over `synth_ir`'s bands from 20 Hz, where its real-room RT60 is far
lower. The two agree within about 1% only near 1 s: on sonore's bands at
or above 50 Hz the page's curve is 0.92 to 1.14 times sonore's at 0.3 s,
0.98 to 1.62 at 3 s and 0.37 to 3.68 at 10 s
(`docs/design/reviews/2026-12-30/draw_room/inv.mjs` and `inv2.py`); issue #128. Box values
whose real-room curve would pass 10 s are clipped at the 10 s axis limit
(0.67 to 0.96 of sonore's curve at 10 s). Below 0.2 s "A real room" is
extrapolated from the paper's fit (see the note under V3).

**R5. The source.** (a) Quilt a sound's list (the syllable train, rain,
the Draw speech tab's sound and the other drawn tabs' sounds, a file),
with "A clap" added at the top: one short click, so the room is heard
alone; (b) the same list without a clap.
*Recommended:* (a), starting on the syllable train. Speech is where
listeners know reverberation best [untested], and its gaps let the tail be heard.
The clap answers "what does this room sound like" in one second.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as recommended: the sources are "A
clap" then Quilt a sound's, starting on the syllable train. The clap is
one click 50 ms in, so the result is the IR itself
(`test_the_clap_is_one_click_so_the_result_is_the_room_itself`,
`test_the_source_can_be_another_tabs_sound`).

**R6. Direct sound.** A slider for the direct-to-reverberant ratio, from
-20 dB (far away) to +20 dB (close), default 0 dB, passed to `synth_ir`
as `drr_db`.
*Recommended:* as stated. 0 dB is `move_sound`'s default and leaves the
source clear while the room is plainly audible [untested]. The ratio is one number
for the whole IR, as in sonore; a drawn ratio by frequency would be a
second curve and a second sonore change, not worth it now.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as recommended, -20 to +20 dB,
default 0 dB (`move_sound`'s `drr_db` does default to 0.0).
`test_a_louder_direct_sound_makes_less_room` checks that a louder direct
sound leaves less of the tail; the measured dots are the same at -20, 0,
and +20 dB, because the direct sound is taken out first. No one has yet
listened to check that 0 dB leaves the source clear.

**R7. Channels.** (a) Two independent tails, one in each ear, with the
same direct sound (`n_channels=2`), played in stereo as Draw path's
result is; (b) mono.
*Recommended:* (a). In headphones the decorrelated tails sound like a
space around the listener; in mono the same room sounds narrower, as if
heard through a doorway [untested]. It costs 2x on the IR (V1), well under a second.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as recommended, two independent tails
with one direct sound (`test_the_result_is_two_channels_and_keeps_the_rooms_tail`).

*What came of it (2026-12-30):* the recommendation rests on how the two
tails sound, which no one has checked by listening, and the paper played
its IRs the same in both ears, so its result says nothing about two
independent tails.

**R8. The tail.** (a) The result runs on until the room has died away
(the page's duration plus the IR's length), as Draw path's result with a
room already does; (b) the result is cut to the page's duration, with a
short fade.
*Recommended:* (a). The tail is the point of the tab, and cutting it off
at the end of the source would hide the last word's decay, the part most
worth hearing. At RT60 10 s and a 30 s source the result is about 46 s.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as recommended: the result is the
source's length plus the IR's minus one sample
(`test_the_result_is_two_channels_and_keeps_the_rooms_tail`).

*What came of it (2026-12-30):* the longest result is 40 s, not about
46 s. The curve is held at 10 s or less at every point (`RT60_RANGE` in
`app/draw_room/model.js`), so the tab's IR is never longer than 10 s; a
flat 10 s curve with a 30 s source gave 39.9999 s
(`docs/design/reviews/2026-12-30/draw_room/r8.py`). The 46 s seems to have come from V1's
scalar 8 s IR (12.67 s long), which the tab cannot make; for the same
reason V1's and V2's 8 s rows time a longer IR than the tab makes, so
they overstate its cost.

**R9. The plots.** The drawing, with the RT60 measured from the IR made
(`measure_rt60`) as dots over it; the IR's spectrogram, which shows each
frequency's decay as a slope; and the result's spectrogram beside it.
*Recommended:* as stated. The dots keep the tab honest where the method
cannot follow the drawing (V3, at low frequencies and in very short
rooms) instead of implying every wiggle is heard.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as recommended; see "As built" for
the dots and the note counting bands within 20%.
`test_the_measured_rt60_follows_the_drawing` and
`test_the_page_returns_the_room_and_its_measured_rt60` check them. On the
review's real, flat, boomy, bright, notch, and 10 s curves, 24 to 30 of 30
bands came within 20%, with median errors of 3 to 9%
(`docs/design/reviews/2026-12-30/draw_room/asbuilt.py`).

**R10. New draw.** The IR's noise is seeded; "New draw" picks a random
seed (`app/seed.js`), as Scatter events, Quilt a sound, and Match a
texture do. Different seeds give different rooms with the same curve,
which sound the same [untested].
*Recommended:* as stated.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as recommended
(`test_the_seed_changes_the_room_and_the_same_seed_gives_the_same_sound`
checks that the samples change with the seed and repeat with it). That
different seeds sound the same has not been checked by listening.

**R11. What is saved.** `{"draw_room": 1, "sonore": "0.9.0", "duration",
"fs", "source", "rt60": [64 numbers, s], "drr_db": 0, "seed"}` plus the
source's own section (`draw_speech`, `recording`, or `drawing`), as Quilt a
sound saves it. The 64 frequencies are fixed (R3), so only the RT60s are
saved.
*Recommended:* as stated.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as recommended; `check` in
`src/sonore_sketch/draw_room.py`, mirrored in `app/draw_room/model.js`,
refuses a wrong length, out-of-range values, a bad DRR, source, or seed
(`test_check_refuses_what_it_cannot_use`, and "bad sections say what is
wrong" in `tests/js/draw_room.test.mjs`). (2026-12-30: files are now saved
with `"sonore": "0.11.0"`.)

## As built

- `src/sonore_sketch/draw_room.py` and `app/draw_room/`, on sonore 0.9.0,
  whose `synth_ir` and `band_rt60s` take `rt60=(freqs, rt60s)` (R2). The
  tab sits after Draw path; its link is `#tab=draw-a-room`.
- "A real room" on the page is sonore's `band_rt60s` (ecological) for the
  RT60 asked for, scaled so the curve's median is that RT60 exactly, since
  sonore's own median comes within about 6% of it. The page holds the
  paper's fit at its 30 frequencies up to 8.6 kHz and reads it as sonore
  does; `tests/js/draw_room.test.mjs` checks it against sonore at 0.1 to
  10 s. "Inverted" is sonore's `max + min - real`, scaled the same way.
  (2026-12-30: the page takes max and min over its own 64 points rather
  than sonore's bands, so it matches sonore's inverted curve within about
  1% only near 1 s; see R4's second "What came of it" line and #128.)
  (2026-12-30, later: #128. The page keeps inverting over its own 64
  points, which is the curve it shows, and now says so in the Start from
  list ("inverted (over 50 Hz to 8 kHz)") and in `model.js`;
  `tests/js/draw_room.test.mjs` checks the inversion at 1, 3, and 10 s.)
- The RT60 box is the median of the 64 points drawn (R4). Clear makes the
  curve flat at that median.
- The clap (R5) is one click 50 ms in, so the result is the room's impulse
  response itself (`tests/test_draw_room.py` checks it).
- The dots (R9) are `so.measure_rt60` of the room made, with the direct
  sound taken out first (the unit impulse `synth_ir` puts at the start); a
  note under the plots counts the bands within 20% of the curve.
- `tests/test_draw_room.py` checks that the room is sonore's from the
  curve, that the result keeps the whole tail in two independent channels,
  that a boomy curve measures boomy, and that the direct sound's level
  moves the share of the tail; `tests/test_fingerprints.py` pins a 1 s
  case. (2026-12-30: the fingerprint is a boomy room, `np.geomspace(2.0,
  0.3, 64)`, whose median is 0.77 s, not a 1 s case; it has been so
  since the tab was added, in `tests/test_fingerprints.py`.)
- (2026-12-30) The tab runs on sonore 0.11.0 since 2026-12-21, by way of
  0.10.0 on 2026-10-29; neither move changed its sound
  (`tests/test_fingerprints.py` passed without a new fixture).
- Not yet timed in the browser: V2's browser figures are still an
  estimate.

## Order of work

1. Cho answers R1-R11 (done, 2026-10-28).
2. R2 (a): the sonore pull request (`synth_ir` and `band_rt60s` take a
   pair, with tests and a CHANGELOG line) and a sonore release.
3. The tab: `src/sonore_sketch/draw_room.py`, `app/draw_room/`, the
   freehand curve, tests, an output fingerprint, the worker's file list,
   the README's tabs table, and sonore-sketch's sonore pin raised.
4. A screenshot and an example drawing, as for the other tabs.
5. Time it in the browser (Cho, locally), to replace the [estimate] in V2.

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its sources,
and sonore 0.11.0, given only the document and what it cites. This is
still Claude checking Claude and does not replace review by Cho. It found
no serious problem with the core method: V3 and V4 reproduce, and the
built tab follows the drawing.

Fixed in this document:

- R8's "about 46 s" is wrong; the longest result is 40 s. Answered by R8's
  2026-12-30 line.
- Claims about what listeners hear go past the paper and name no
  listener. Answered by the dated note in the opening paragraph, the
  [untested] marks in R6, R7, and R10, and R7's 2026-12-30 line.
- The description of sonore no longer matches 0.11.0 (versions, onset
  levels, R2's median). Answered by the notes in "How the claims are
  verified" and "What sonore provides", R2's 2026-12-30 line, and the
  dated item in "As built".
- `measure_rt60` covers 82 Hz to 7.1 kHz, not 50 Hz to 8 kHz. Answered by
  the note in "What sonore provides" and R3's 2026-12-30 line.
- The axis goes down to 0.1 s, below the paper's fit and below V3.
  Answered by the dated paragraph under V3 and R4's 2026-12-30 line.
- The bright room's "33 %" is a three-seed mean. Answered by the dated note
  in V3.

Filed as issues:

- The page's inverted curve matches sonore's only near 1 s, and box
  values past 10 s are clipped: #128 (also noted in R4's 2026-12-30 line
  and under "As built").
- `tools/measure_draw_room.py`'s docstring still describes sonore 0.8's
  `synth_ir` (part of the review's finding 4): corrected in the same pull request
  as this section.

The headings of V1 and V2 were reworded on 2026-12-30 to say what each
measures; they read "Making the IR is fast" and "Applying it is faster
still".

Not taken up: none.

## References

- Traer, J., & McDermott, J. H. (2016). Statistics of natural
  reverberation enable perceptual separation of sound and space.
  *Proceedings of the National Academy of Sciences*, 113(48),
  E7856–E7865.
  [doi:10.1073/pnas.1612524113](https://doi.org/10.1073/pnas.1612524113)
