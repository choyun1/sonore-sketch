# Bands on the Modulation tab: band-limiting the blobs

An addition to the Modulation tab (`draw_modulation.md`). Today the carrier fills
every band from 100 to 6400 Hz, so wherever a blob sits on the plane, the
sound covers the whole spectrogram. Cho asked (2026-10-05) for a way to
band-limit it, perhaps as drawn tracks: a time-varying filter like a
formant, with up to about five bands. This note designs that.

Status: decided (2026-10-05). Cho accepted every recommendation (K1–K7),
and, for K7, chose that the measured modulation spectrum be analyzed within
the bands. Built: steps 1 and 2 of the order of work, and the measured
plane (`draw_modulation.md`, B7) with K7's analysis within the bands (K-M4).

Open issues: #145. (#129 and #140 were fixed 2026-12-30.)

This project is AI-assisted: the document and `tools/measure_bands.py`
were drafted by Claude (Claude Code), for Cho to review.

## In short

The Draw modulation tab's carrier fills every band from 100 to 6400 Hz,
so whatever blobs are drawn on the modulation plane, the sound covers the
whole spectrogram. Cho asked for a way to confine the sound to drawn
regions of time and frequency, like formants, with up to about five
bands, so that a drawing can say both how the envelopes move and where in
frequency they do it.

What was built: up to five bands, each a center-frequency track, a width
in octaves, and a level in dB, drawn on the spectrogram panel under the
plane. The sound is made as before and then passed through the bands as a
time-varying filter on a 20 ms STFT (`band_limit` in
`src/sonore_sketch/draw_modulation.py`). With bands, the measured plane is
analyzed within the bands, and the Iterations setting goes back and forth
between the blobs and the bands. With no bands the tab sounds as it did.
(2026-12-30: an adversarial review found that with iterations the bands'
gain is applied twice, #129; see "Adversarial review" below.)
*What came of it (2026-12-30):* the search step no longer gives the gain
back, so `band_limit` applies it once after each step (#129). With a 0 dB
and a −20 dB band, the two differ by 19.5 dB at 0 iterations, 20.6 dB at 1,
and 21.0 dB at 5 on tones (before: 19.5, 40.6, 41.0);
`docs/design/reviews/2026-12-30/bands/level_iter.py` measures it.

## Terms

- **Band**: a region of the spectrogram the sound is confined to: a
  center frequency that can move over time (Hz), a width (octaves), and a
  level (dB).
- **Gain**: the factor a band multiplies the sound's amplitude by at each
  time and frequency; 1 is unchanged, and the **floor** is the gain
  outside every band, −60 dB (a factor of 0.001).
- **Skirt**: the edge of a band, 1/6 octave wide on each side, where the
  gain falls from the band's level to the floor along a **raised cosine**
  (half a period of a cosine, shifted to run from 1 to 0).
- **Octave**: a doubling of frequency; widths and distances in frequency
  here are in octaves, measured on a log scale.
- **Carrier**: the sound the drawn envelopes are put on: tones (one per
  filterbank band), noise, or a harmonic complex on 100 Hz.
- **Blob**: a drawn patch on the modulation plane, whose axes are
  **rate** (how fast the envelopes move in time, Hz) and **density** (how
  fast they change across frequency, cycles per octave).
- **Modulation spectrum**: how much of each rate and density a sound's
  envelopes contain; the "measured plane" is the result's own.
- **STFT**: short-time Fourier transform, the spectrum of the sound in
  short overlapping windows (here 20 ms); its **bins** are its frequency
  steps, 50 Hz apart at 20 ms.
- **Iterations**: repeated passes that adjust the sound so its measured
  modulation spectrum comes closer to the drawing.
- **B-M4 contrast**: the measure of `draw_modulation.md`: measured power
  where the drawing is within 6 dB of its peak over where it is 30 dB or
  more below (dB). Higher means the blobs are heard more clearly.
- **Rejection**: the level inside a band over the level outside it (dB).
- **RMS**: root mean square, the sound's average level; the tab
  normalizes its output to RMS 1.

## Why

A modulation spectrum says how the envelopes move, not where in frequency
they are. Real sounds put their modulation in places: a vowel's syllable
rhythm rides on its formants, a bird's trill sits in one octave. With
bands, a drawing can say both: "4 Hz flutter, but only around 500 Hz and
2 kHz, and the upper band rising". In a 2-octave band, a blob at
1 cyc/oct puts two ripples inside the band, which sweep through it, where
without bands the ripples cover the whole range [untested: not listened to].

## How the claims are verified

As in `draw_modulation.md`: **[measure]** is printed by `tools/measure_bands.py`
(sonore 0.5.0 natively, 16 kHz, 100–6400 Hz, 12 bands per octave, the two
starting blobs, rng 1, on a 4-core Linux cloud container, so not an
independent check); **[read]** is read from sonore's source;
**[estimate]** gives its basis.

(2026-12-30: the project pins sonore `>=0.11,<0.12`, not 0.5.0, and the
numbers below were taken on earlier versions; where a re-run on sonore
0.11.0 moved them, a dated note says so. What the scripts measure:
`tools/measure_bands.py` writes its own copy of the gain formula for its
sections 1 to 3 (K-M1 to K-M3), by the same author as the tab's, and
imports the tab's code for section 4 (K-M4); `tools/measure_loop.py` and
`tools/measure_dominance.py` import the tab's code throughout. Their
numbers therefore measure the built tab rather than check its formulas
independently. The adversarial review of 2026-12-30 checked `band_gain`
against an independent implementation of "What a band is", with a script
of its own outside the repository; see the next section.)

## What a band is

A **band** is a center-frequency track (breakpoints in time, as on the
Speech tab, interpolated in log frequency and held past the ends), a
width in octaves, and a level in dB. Its gain is 1 (times its level)
within half the width of the center, falls along a raised-cosine skirt of
1/6 octave on each side, and reaches a floor of −60 dB. Several bands
combine by taking the largest gain at each time and frequency. With no
bands the tab sounds as it does now.

(2026-12-30: the adversarial review wrote this paragraph out as its own
code and compared it with the tab's `band_gain`: over 300 random cases
the largest difference was 5e-12 dB, and the skirt is −6.0 dB at its
middle and −60 dB 1/6 octave past the flat top. This holds for the sound
at 0 iterations. With iterations the gain is applied twice, so a band's
level, skirt, and floor are squared in the result; see K2 and #129.)
(2026-12-30, later: fixed in #129; with iterations the gain is now applied
once, as above.)

## Three ways to put the gain on the sound

- **envelopes**: multiply each carrier band's envelope by the gain at its
  center, before the fine structure goes under it. Exact, but it means
  writing out `to_sound`'s tones and noise routes in the page's Python
  (`to_sound` takes no gain), and iterations would pull the result back
  toward the unbanded target, since they re-impose the stored magnitudes
  [read: `ModulationSpectrum.to_sound`].
  (2026-12-30: this states the option more weakly than the built code
  shows. `_toward_blobs` in `src/sonore_sketch/draw_modulation.py` does
  the envelopes route in a few lines through sonore's public API
  (`to_envelopes(phase=...)`, a `TemporalEnvelope` times the subbands'
  fine structure, `to_sound()`), and its iterations impose the blobs
  relative to the gain, which answers the second objection. Speed does not
  separate the routes either: the review measured 0.40 s for the
  envelopes route against 0.77 s for plain synthesis at 3 s. See K1.)
- **subbands**: synthesize as now, analyze the result with the same cosine
  filterbank, multiply by a `so.Mask`, resynthesize.
- **stft**: the same with a 20 ms `so.STFT` and a gain per bin.

The last two are a time-varying filter after synthesis; they work on any
carrier, after iterations, and would work on a recording (the parked
Filter recording tab, `erase_spectrogram.md`) without change. `so.Mask` already does
the multiplying [read: `sonore/views/mask.py`].

## Measurements

**K-M1. Rejection of a static band by each route.** [measure]
Long-term level inside a static band at 1 kHz over the level half an
octave or more outside it, 3 s:

| Band | Carrier | envelopes | subbands | stft |
|---|---|---|---|---|
| 2 oct | tones | 52.7 dB | 54.4 dB | 53.7 dB |
| 2 oct | harmonic | 45.8 dB | 44.9 dB | 44.9 dB |
| 2 oct | noise | 57.8 dB | 57.7 dB | 57.4 dB |
| 1 oct | tones | 53.7 dB | 51.4 dB | 51.2 dB |
| 1/3 oct | tones | 53.5 dB | 54.3 dB | 54.1 dB |

The floor of −60 dB sets the limit; the routes differ by about 2 dB.

(2026-12-30: on sonore 0.11.0 these numbers do not reproduce. The review
re-ran `python tools/measure_bands.py`: tones, 2 oct, envelopes 52.7 dB,
subbands 40.1 dB, stft 40.0 dB; 1 oct 53.7 / 43.8 / 43.7 dB; 1/3 oct
53.5 / 49.5 / 49.4 dB; noise, 2 oct, subbands 52.2 dB and stft 52.5 dB.
The chosen stft route then trails the envelopes route by up to 12.7 dB,
not about 2 dB. The spread comes from the script's measure, a cosine
filterbank's long-term level over the whole 3 s. With a windowed spectrum
(Welch) instead, the review's own script measured the built stft route at
the floor on every carrier at 0 iterations: tones 59.1 / 59.9 / 60.2 dB,
harmonic 64.5 / 63.5 / 64.3 dB, noise 59.1 / 60.0 / 60.1 dB for 2, 1, and
1/3 octave; `tools/measure_loop.py`'s own 32 ms STFT measure gives 67.7
dB. So this table measures the measuring filterbank more than the
routes. The script imports nothing of the tab here, but its gain is a
copy by the same author.)

**K-M2. The blobs' contrast with static and moving bands.** [measure] The B-M4 contrast of `draw_modulation.md` (measured power where
the drawing is within 6 dB of its peak over where it is 30 dB or more
below), leaving out |rate| < 1 Hz, where a band's own spectral shape
lands; tones, 3 s. "Band only" analyzes just the band's own range.

| Case | whole range | band only |
|---|---|---|
| no band | 26.1 dB | |
| 2 oct at 1 kHz | 27.0 dB | 23.6 dB |
| 1 oct at 1 kHz | 24.0 dB | 21.5 dB |
| two 1/2-oct bands, 500 Hz and 2 kHz | 19.8 dB | |
| 1 oct gliding 500 → 4000 Hz (1 oct/s) | 10.0 dB | |

The envelopes and subbands routes give the same numbers to 0.1 dB. A
static band costs a few dB: a narrower band holds fewer carrier bands, so
the density axis is resolved more coarsely (a band *w* octaves wide
resolves density in steps of about 1/*w* cyc/oct [estimate: the width of
the analysis window in octaves]). A glide is a sweep, and a sweep is
modulation at low rate and some density, so the measured plane shows the
glide as well as the blobs. The drawing asks for that sweep, so the hint
under the plane says so (K7).

(2026-12-30: re-run on sonore 0.11.0 by the review, "no band" is 28.7 dB
rather than 26.1 dB; the other rows match within 0.2 dB. This table has
no stft row: the script measures only the envelopes and subbands routes
here, so it does not show that the route chosen in K1 keeps the blobs.)

**K-M3. The time each route takes.** [measure] Tones, one 1-octave
band, warm median of three:

| | 3 s | 10 s |
|---|---|---|
| plain synthesis | 0.24 s | 1.50 s |
| envelopes route (synthesis included) | 0.25 s | 1.62 s |
| subbands route (added to synthesis) | 0.55 s | 1.97 s |
| stft route (added to synthesis) | 0.03 s | 0.09 s |

(2026-12-30: timings depend on the machine. The review's re-run at 3 s on
a 4-core Linux container with sonore 0.11.0 gave plain synthesis 0.77 s,
the envelopes route 0.40 s, and the stft route 0.05 s, so the envelopes
route was not slower than plain synthesis there.)

**K-M4. The contrast measured within the bands.** [measure] The same contrast on the result's measured plane, tones,
3 s, analyzed over the whole range or within the bands
(`sonore_sketch.draw_modulation.measured`: each band's envelope divided by the gain
the bands gave it, relative to its mean, weighted by that gain):

| Band | whole range | within the bands |
|---|---|---|
| 1 oct at 1 kHz | 24.8 dB | 24.8 dB |
| 1 oct gliding 500 → 4000 Hz | 10.5 dB | 22.5 dB |
| 2 oct gliding 300 → 2400 Hz | 14.1 dB | 20.8 dB |

A static band changes nothing away from rate 0; a moving band's sweep
drops out, leaving the blobs blurred by the band's extent.

(2026-12-30: this section of `tools/measure_bands.py` imports the tab's
`measured` and `synthesize`, so it measures the built tab. The review
reproduced it on sonore 0.11.0: 25.0 / 25.0, 10.5 / 22.6, and 14.0 / 20.9
dB.)

## Proposed design

### Interface (sketch)

```
┌ plane: rate × density, blobs as now ─────────────────────┬──────────────┐
│                                                          │ Band 2 of 3  │
├──────────────────────────────────────────────────────────┤  width 1 oct │
│ 6400 ┤░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │  level 0 dB  │
│      │            ___●________●___                       │  Delete band │
│ 2000 ┤ ●━━━━━━━━━━━              ━━━━━━━━━━● (band 2)     │ Add band     │
│      │                                                   │              │
│  500 ┤ ●━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━● (band 1)    │              │
│  100 ┤░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │              │
│      └ result's spectrogram, log frequency, bands on top ┘│              │
└──────────────────────────────────────────────────────────┴──────────────┘
```

- The bands are drawn on the spectrogram panel already under the plane
  (time × log frequency, 100–6400 Hz), each as its center line with
  breakpoint circles and a translucent strip one width wide, so the
  drawing sits on what came out.
- Gestures follow the Speech tab: drag a circle to move it, click on a
  band's line to add a breakpoint, Delete removes the selected
  breakpoint (or the band, with the band selected and no point). "Add
  band" places a flat band, one octave wide, at a free frequency.
- The side panel edits the selected band's width and level. Up to five
  bands.

(2026-12-30: as built, `drawBands` in `app/draw_modulation/tab.js` fills a
flat strip of ±width/2 around the center, with a dashed edge; it draws
no skirt and no gain. The page also has Line and Freehand tools that lay
a stroke onto a band's track, or draw a new band outside every band.
`tools/check_page.py` adds a band, bends it, adds and removes a
breakpoint, draws a freehand band, and removes them.)

### Data model

An optional list in the `blobs` section; old links have none and sound as
before, so the section's format number stays 1:

```json
"bands": [
  {"points": [[0, 500], [0.6, 500]], "width": 1, "level": 0},
  {"points": [[0, 2000], [0.3, 2600], [0.6, 2000]], "width": 0.5, "level": -6}
]
```

Times stretch with the page's duration, as the Speech tab's tracks do.

(2026-12-30: the section is now `draw_modulation`, renamed from `blobs` on
2026-10-20 (commit 33d7b3e, "Name every tab by its label"); its format
number is still 1 (`FORMAT` in `src/sonore_sketch/draw_modulation.py`).
Old links without `bands` stay unbanded: the page reads
`opened.draw_modulation ?? defaultSection()` and Python
`state.get("bands", [])`, as the review checked.)

### Python side

`blobs.synthesize` applies the bands last, after the carrier and any
iterations, through `so.STFT` and `so.Mask`, then normalizes to RMS 1 as
now. The gain function and the track interpolation live in `blobs.py`, so no
new module needs adding to `files.json`, the worker's module list. The page draws the strips from the same formula
in JavaScript. Tests: rejection of a static band (K-M1, as a test), no
bands gives today's samples exactly, a saved state gives the same samples
in Python and from the page.

(2026-12-30: the module is `src/sonore_sketch/draw_modulation.py`, and
`blobs.synthesize` is now `draw_modulation.synthesize`; there is no
`blobs.py`. The page does not draw the strips from the same formula:
`app/draw_modulation/model.js` says that `band_gain` in Python is the
filter itself and the page only draws where the bands are. The tests are
in `tests/test_draw_modulation.py` (`test_no_bands_is_the_sound_as_before`,
`test_a_band_keeps_the_sound_inside_it`, `test_a_band_follows_its_track`,
`test_a_bands_level_is_heard_and_bands_combine_by_the_largest_gain`,
`test_bad_bands_are_refused`), and `tests/test_fingerprints.py` fixes two
banded cases with iterations.)

## Decisions

**K1. Where the gain goes.**
(a) a time-varying filter after synthesis, on a 20 ms STFT;
(b) the same on the cosine filterbank's subbands;
(c) on the envelopes before the carrier.
*Recommended:* (a). K-M1 and K-M2 show the three give the same sound to
within about 2 dB; (a) costs almost nothing (K-M3), works with every
carrier and with iterations, and would carry over to recordings. Its
50 Hz bins are coarse only below about 300 Hz, where a 1/3-octave band
spans two or three bins [estimate: bin spacing over band width].

*What came of it (2026-10-13):* built as recommended: `band_limit` in
`src/sonore_sketch/draw_modulation.py` applies the gain on a 20 ms
`so.STFT` through `so.Mask` after the carrier, then normalizes to RMS 1.
It was in the repository by 2026-10-13 (the merge of pull request #59, the
earliest commit that has it). `test_a_band_keeps_the_sound_inside_it`
asks for more than 40 dB of rejection on all three carriers.

*What came of it (2026-12-30):* the review found the support for (a)
out of date. On sonore 0.11.0 K-M1's measure puts the stft route up to
12.7 dB behind the envelopes route, and a windowed measure puts every
route at the floor, so the table does not separate the routes; K-M2
never measured the stft route; and the envelopes option is stronger than
stated, since `_toward_blobs` already does it through sonore's public API
(see the dated notes under K-M1, K-M2, and "Three ways"). What still
favors (a) is that it works on any carrier and would carry over to
recordings. The bins also matter more than stated: a 1/3-octave flat top
at 300 Hz is 69 Hz, 1.4 bins. Below about 200 Hz a narrow band can fall
between bins: for a 1/6-octave band at 125 Hz the largest gain on the 50
Hz bin grid is −60 dB, every bin sits at the floor, and after
normalizing to RMS 1 only 9.1% of the output power lies within the band
and its skirts (the review's script, using the tab's `band_gain` and
`synthesize`). `check()` accepts such bands (issue #140).
*What came of it (2026-12-30, later):* fixed in #140. On the STFT the
gain is applied on, a band's flat top now reaches at least half a bin
(25 Hz) either side of its center; the 1/6-octave band at 125 Hz keeps
73.9% of the power in the band and its skirts, where it kept 9.1%
(`lowband.py` above; `tests/test_draw_modulation.py`).

**K2. A band's shape.**
(a) a flat top with 1/6-octave raised-cosine skirts and a −60 dB floor;
(b) a formant resonance (as Klatt's, with its bandwidth in Hz), which
never silences what lies outside;
(c) a Gaussian in log frequency.
*Recommended:* (a), since the ask is to confine the sound: (b) leaves the
whole range audible a few tens of dB down. A formant-like look comes from
the drawing (moving centers, levels), not from the skirts.

*What came of it (2026-10-13):* built as recommended: `band_gain`, with
`BAND_SKIRT` 1/6 octave and `BAND_FLOOR_DB` −60 dB. The review's
independent implementation agreed within 5e-12 dB (see "What a band is").

*What came of it (2026-12-30):* with iterations, the shape is squared.
`_toward_blobs` multiplies the rebuilt envelopes by the gain, and the
`band_limit` after it multiplies by the gain again, so 1/12 octave into a
1-octave band's skirt the level relative to inside is −6.1 dB at 0
iterations and −14.8 dB at 5, and the floor doubles in dB (the review's
script on the tab's `synthesize`). Filed as #129.

**K3. Width.**
(a) one width per band, 1/6 to 4 octaves, default 1;
(b) a width track as well as a center track.
*Recommended:* (a) for now; (b) doubles the drawing for little gain, and
a band whose width should change can be split into two.

*What came of it (2026-10-13):* built as recommended: `BAND_WIDTHS` 1/6
to 4 octaves in Python and in `app/draw_modulation/model.js`; "Add band"
makes a band 1 octave wide (`newBand`, checked in `tools/check_page.py`);
widths outside the range are refused (`test_bad_bands_are_refused`). No
width track was built.

**K4. Level per band.**
(a) a level in dB per band, −40 to 0, constant over time;
(b) none: every band at 0 dB.
*Recommended:* (a): formants differ in strength, and it is one field.

*What came of it (2026-10-13):* built as recommended: `BAND_LEVELS` −40
to 0 dB, constant over time. `test_a_bands_level_is_heard_and_bands_combine_by_the_largest_gain`
checks that bands at 0 and −20 dB differ by 20 ± 3 dB, at 0 iterations.

*What came of it (2026-12-30):* with iterations the level is squared:
two half-octave bands at 0 and −20 dB differ by 19.5 dB at 0 iterations
and 40.6 dB at 1 (tones; 40.7 dB on noise), measured by the review as FFT
power within ±0.2 octave of each center; rerun in this session with the
same numbers. No test checks levels with iterations. Filed as #129.

**K5. How bands combine.**
(a) the largest gain; (b) the sum of their powers.
*Recommended:* (a): two overlapping bands then make one wider band
rather than a 3 dB bump where they cross.

*What came of it (2026-10-13):* built as recommended: `band_gain` takes
the largest gain over the bands; the same test as K4 checks that two
bands at one center give the larger gain.

*What came of it (2026-12-30):* the reason holds where flat tops
overlap. Where two bands' skirts only meet, the largest gain dips to
−6.0 dB at the crossing, where a sum of powers would dip to −3.0 dB (the
review's script on the formula); so (a) leaves a deeper notch there.

**K6. Where they are drawn.**
(a) on the spectrogram panel under the plane, as sketched;
(b) on a panel of their own.
*Recommended:* (a): the drawing lies on its result, and the tab keeps one
time × frequency view.

*What came of it (2026-10-13):* built as recommended: the bands are
drawn on the spectrogram panel (`drawBands` in
`app/draw_modulation/tab.js`) as flat strips one width wide, without the
skirts; `tools/check_page.py` drives the gestures.

**K7. What the measured result shows.**
With bands drawn, a one-line hint says that moving bands add modulation
of their own (K-M2).
*Recommended:* as stated.

*Added (2026-10-05, Cho):* a band confined in time and frequency cannot
leave the whole sound's modulation spectrum as drawn (a moving band is
itself a sweep), so the blobs are read as the modulation *inside* the
bands, and the bands' motion as a layer of its own, as formants carry a
syllable rhythm. When the measured modulation spectrum is built (B7), it
is analyzed within the bands, following them, so it shows what the blobs
drew. Searching for a sound that meets both whole-sound constraints at
once (alternating between the bands and the blobs, as Griffin & Lim do)
was considered and not chosen: it can only partly cancel a band's motion.

*What came of it (2026-10-13):* built. The hint (`.band-motion` in
`app/draw_modulation/tab.js`) shows when a band moves and says that it
adds modulation of its own. The measured plane is analyzed within the
bands (`measured` in `src/sonore_sketch/draw_modulation.py`; K-M4), and
`test_within_the_bands_a_moving_band_does_not_hide_the_blobs` checks it.
The search between the bands and the blobs was later built as the
Iterations setting with bands ("Going back and forth", below).

## Going back and forth (added 2026-10-05)

Cho asked whether the blobs and the bands could constrain each other in a
loop. With bands drawn, the Iterations setting now does that: impose the
blobs on the sound's envelopes *relative to the bands' gain* (as
`measured` reads them, so the bands' motion is not what the blobs fight),
give the gain back, put the bands on again, and repeat
(`sonore_sketch.draw_modulation._toward_blobs`). Without bands, iterations are
`to_sound`'s, as before; the harmonic carrier takes them only with bands
(K-M5b, below).

*What came of it (2026-10-13):* built as `_toward_blobs` and the loop in
`steps`; `test_with_bands_iterations_pull_the_sound_toward_the_blobs_and_the_bands_still_hold`
asks for 2 dB of contrast gained at 5 iterations and 40 dB of rejection.
The harmonic carrier refuses iterations without bands, in Python and on
the page (`test_without_bands_iterations_are_refused_on_the_harmonic_carrier`).

*What came of it (2026-12-30):* the gain is applied twice in this loop,
so with iterations a band's level and skirts are squared (#129; see K2
and K4).

**K-M5. The contrast within the bands after 10 iterations of each loop.** [measure]
`tools/measure_loop.py`: the B-M4 contrast within the bands, 3 s, the
starting drawing, at 0 and 10 iterations. "now" is iterations on the whole
range, then the bands; "naive" alternates without dividing out the gain;
"within" is what the tab does.

| Band | carrier | 0 | now 10 | naive 10 | within 10 |
|---|---|---|---|---|---|
| none | tones | 26.1 | 35.0 | | |
| 1 oct at 1 kHz | tones | 24.8 | 25.3 | 31.5 | 30.4 |
| 1 oct gliding 500→4000 Hz | tones | 22.5 | 23.0 | 27.3 | 26.9 |
| 2 oct gliding 300→2400 Hz | tones | 20.8 | 21.0 | 23.3 | 28.3 |
| 1/2 oct at 500 Hz and 2 kHz | tones | 20.7 | 21.0 | 25.1 | 23.7 |
| 1 oct at 1 kHz | noise | 13.7 | 21.2 | 29.6 | 28.7 |
| 1 oct gliding 500→4000 Hz | noise | 14.9 | 20.1 | 23.9 | 27.0 |

After 10 iterations a static 1-octave band rejects 62.5 dB now, 44.4 dB
naive and 74.2 dB within: the naive loop lets the band leak, which is why
it was not chosen. An iteration costs about what one of `to_sound`'s does
(1.2 s against 1.05 s at 3 s in the cloud container).

(2026-12-30: `tools/measure_loop.py` imports the tab's code, so these
numbers measure the built tab. Three corrections from the review. First,
the "within" loop applies the bands' gain twice, once in `_toward_blobs`
and again in the `band_limit` that follows it, so from the first
iteration a band's skirt and floor are squared (#129). A floor of −60 dB
cannot give the 74.2 dB above; the "within" rejection reflects the
squared gain, not a band that holds better. Second, the "now" column can
no longer be produced: the script's "now" ("after") method calls the
tab's `synthesize` with iterations, which with bands now runs the
"within" loop, so on sonore 0.11.0 its "after" and "within" rows are the
same (for example 25.0, 26.5, 27.9, 29.3, 29.8 dB for 1 oct at 1 kHz) and
both reject 67.7 dB, against "naive" 43.6 dB. Third, numbers that moved
on sonore 0.11.0: noise at 0 iterations, 1 oct at 1 kHz is 14.8 dB (not
13.7) and the gliding band 15.7 dB (not 14.9); tones "within" at 10 for 1
oct at 1 kHz is 29.8 dB (not 30.4). The re-measure waits on #129.)

*What came of it (2026-12-30, later):* remeasured after #129 was fixed,
with `python tools/measure_loop.py` on sonore 0.11.0 (3 s, the starting
drawing, one run on the cloud container). The contrast at 0 and 10
iterations, with the "after" rows equal to "within" as before:

| Band | carrier | 0 | naive 10 | within 10 |
|---|---|---|---|---|
| none | tones | 28.7 | | 34.7 |
| 1 oct at 1 kHz | tones | 25.0 | 31.0 | 31.0 |
| 1 oct gliding 500→4000 Hz | tones | 22.6 | 27.4 | 29.6 |
| 2 oct gliding 300→2400 Hz | tones | 20.9 | 23.3 | 27.2 |
| 1/2 oct at 500 Hz and 2 kHz | tones | 20.7 | 25.4 | 25.4 |
| none | noise | 14.8 | | 23.5 |
| 1 oct at 1 kHz | noise | 14.8 | 29.5 | 29.5 |
| 1 oct gliding 500→4000 Hz | noise | 15.7 | 24.2 | 27.3 |
| 2 oct gliding 300→2400 Hz | noise | 13.5 | 21.3 | 25.0 |
| 1/2 oct at 500 Hz and 2 kHz | noise | 11.9 | 23.7 | 23.7 |

With the gain applied once, the static bands give the same numbers for
"naive" and "within" at every iteration count in this run, and "within"
is ahead only for the gliding bands, by 2.2 to 3.9 dB at 10 iterations.
Why the two loops agree on static bands has not been checked. After 10
iterations the static 1-octave band rejects 43.6 dB in all three
methods, so the 74.2 dB and 67.7 dB above came from the squared gain,
and the naive loop does not leak more than the others. An iteration
takes 1.12 s ("within") against 1.18 s ("after") at 3 s, warm, median of
3. The "none" row at 0 iterations (28.7 dB for tones) differs from the
26.1 dB above; the cause was not looked into.

**K-M5a. The contrast over 50 rounds of the loop.** [measure]
The same contrast run to 50 rounds (the loop of `blobs._toward_blobs`;
columns are rounds 0, 10, 20, 50):

| Band | tones | noise |
|---|---|---|
| none (`to_sound`'s iterations) | 26.1, 35.0, 36.7, 38.9 | 14.7, 23.7, 25.5, 27.3 |
| 1 oct at 1 kHz | 24.8, 30.4, 30.7, 30.7 | 13.7, 28.7, 29.5, 30.2 |
| 1 oct gliding 500→4000 Hz | 22.5, 26.9, 27.5, 27.9 | 14.9, 27.0, 27.7, 28.2 |
| 2 oct gliding 300→2400 Hz | 20.8, 28.3, 29.1, 29.7 | 12.8, 27.4, 28.6, 29.6 |
| 1/2 oct at 500 Hz and 2 kHz | 20.7, 23.7, 23.8, 23.9 | 11.4, 22.6, 23.0, 23.4 |

No case went backwards. With bands, 10 rounds give 85–95% of what 50
do, and the level reached falls with the bands' width (about 24 dB for
half-octave bands, 28–31 dB for one or two octaves), as a band *w* octaves
wide resolves density only in steps of about 1/*w* cyc/oct (K-M2).
Without bands the search keeps climbing slowly.

(2026-12-30: the function is now `sonore_sketch.draw_modulation._toward_blobs`;
there is no `blobs.py`. No script in `tools/` prints rounds 20 or 50:
`tools/measure_loop.py` runs 0, 1, 2, 5, and 10 iterations, so this table
has no script to reproduce it from [no script]. The review's own driver
of the tab's code reproduced the tones, 1 oct gliding row: 22.6, 27.0,
27.6, 28.0 dB. The summary range is also wrong: taken as the share of the
gain over round 0 that 10 rounds reach, from this table's own numbers, it
is 81–95% (1 oct gliding, tones: (26.9 − 22.5)/(27.9 − 22.5) = 81%; 2 oct
gliding, tones: 84%; the others 87–95%), not 85–95%. All of these carry
the squared gain of #129.)

**K-M5b. On the harmonic carrier, iterations help only with bands.**
[measure] The same contrast, harmonic carrier on 100 Hz, B9's blobs, 3 s,
at 0, 1, 2, 5, and 10 iterations: with no bands (`to_sound`'s step on the
harmonic fine structure) 23.0, 15.9, 17.1, 19.6, 21.9 dB, worse than none;
with a 1-octave band gliding 500→4000 Hz (the loop) 18.8, 22.7, 23.9,
26.0, 26.8 dB. Several harmonics share each carrier band and beat at F0,
and without bands that beating keeps pulling the modulation phase away
[inferred]. So the page offers Iterations on the harmonic carrier only when
bands are drawn (Cho, 2026-10-06).

(2026-12-30: no script in `tools/` runs the harmonic carrier through
iterations; `tools/measure_loop.py` takes only tones and noise [no
script]. The review's own driver of the tab's code reproduced these
numbers exactly on sonore 0.11.0. The test
`test_with_bands_iterations_work_on_the_harmonic_carrier_too` asks for a
gain of 2 dB at 5 iterations.)

**K-M6. The blobs' share of the result's modulation power.** [measure] `tools/measure_dominance.py`:
the blobs' share of the result's modulation power over the whole range,
|rate| 1–64 Hz, tones, 3 s (the bands-alone power over the result's,
taken as the bands' share; a fit of blobs alone plus bands alone agrees
within about 10 points):

| Band | depth 0.2 | 0.2, 10 iterations | depth 0.05 |
|---|---|---|---|
| 1 oct static | 100% | 100% | 100% |
| 1 oct gliding 1/3 oct/s | 89% | 98% | 33% |
| 1 oct gliding 1 oct/s | 44% | 80% | 5% |
| 2 oct gliding 1 oct/s | 60% | 84% | 9% |
| 1/2 oct up and down 2 oct/s | 4% | 43% | 0% |

A static band's shape lands at rate 0, which the plane leaves out.

(2026-12-30: `tools/measure_dominance.py` imports the tab's code, so it
measures the built tab. The review's re-run reproduced the shares within
1 point, and printed the fit's residuals, which this section left out:
62–75% of the result's norm in all six cells with static bands or the
1/3 oct/s glide at depth 0.2 (for example "1 oct static at 1 kHz 100% /
91% (70%)"). The script's docstring says the residual is large for static
bands. The fit therefore supports the shares only weakly there.)

## Order of work

1. Python: the gain, `synthesize` with bands, tests (rejection, no bands
   unchanged).
2. The page: bands on the spectrogram panel, gestures, side panel, the
   page's own gain for the strips, the page check adding a band and
   hearing it. The Edit modulation work then under way touches
   `app/draw_modulation/`; this step goes after it lands, or is rebased onto it.

(2026-12-30: both steps are built. In step 2 the page draws no gain of
its own: the strips are flat, ±width/2 (see "Interface").)

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its
sources, and sonore 0.11.0, given only the document and what it cites.
This is still Claude checking Claude and does not replace review by Cho.

Fixed in this document:
- K-M1's rejection measures the filterbank, not the routes, and does not
  reproduce on 0.11; K1's "within about 2 dB" does not follow: dated notes
  under K-M1, K-M2, and K1 give the 0.11 numbers and the windowed measure.
- Option (c), envelopes, was rejected in a weaker form than the built
  code shows: dated note under "Three ways" and K1's 2026-12-30 line.
- Numbers that moved on sonore 0.11 (K-M2 "no band", K-M3 timings, K-M5
  noise and "within"): dated notes under each table.
- K-M5a's "85–95%" should be 81–95% of the gain over round 0: dated note
  under K-M5a.
- Stale names (`blobs.py`, `blobs.synthesize`, `blobs._toward_blobs`) and
  the claim that the page draws the strips from the same formula: dated
  notes under "Python side", K-M5a, "Interface", and "Order of work".
- K-M6's fit leaves 62–75% residual for static bands and the slow glide:
  dated note under K-M6.
- K5's reason holds only where flat tops overlap (−6 dB where skirts
  meet): K5's 2026-12-30 line.

Filed as issues:
- With iterations the bands' gain is applied twice, squaring level,
  skirts, and floor: #129.
- A narrow band below about 200 Hz falls between the STFT's 50 Hz bins
  and the sound fills the whole range: #140 (K1's 2026-12-30 line).
- K-M5a, K-M5b, and K-M5's "now" column have no script in `tools/` that
  produces them (`measure_loop.py` has no 20 or 50 rounds, no harmonic
  carrier, and its "after" now runs "within"): #145; the
  numbers are marked [no script] here.

The headings of K-M1 to K-M6 (all but K-M5b) were reworded on 2026-12-30
to say what each measures. They read "All three routes reject about the
same: 45–58 dB", "Static bands keep the blobs; a moving band adds
modulation of its own", "The STFT route is nearly free", "Measured within
the bands, a moving band no longer hides the blobs", "The loop gets back
most of what the bands cost", "It levels off, at a ceiling set by the
bands' width", and "Which dominates the whole sound: the blobs, unless the
bands move fast or the blobs are shallow".

Not taken up: none.

## References

- `draw_modulation.md` (the Modulation tab, B-M4, B7), `erase_spectrogram.md` (Filter recording,
  parked).
- sonore: `sonore/views/mask.py` (`Mask`), `sonore/frames/gabor.py`
  (`STFT`), `sonore/views/modulation.py` (`to_sound`).
