# The Draw a voice tab

A tenth tab: draw a voice's source and its filter separately, and hear them
put together. The source is what the larynx does: a pitch line over time
(where there is no line, there is no voicing) and how breathy the voice is.
The filter is what the vocal tract does: the spectral envelope, drawn as a
curve of level over frequency at a few moments and blended between them.
The sound comes from `so.source_filter_synthesize`, the harmonics-plus-noise
resynthesis sonore uses after its WORLD-style analysis (F0 track,
CheapTrick envelope, D4C aperiodicity).

Status: built, starting from a sound (S6) included (see "As built" at the end). Cho asked for
this tab on 2026-10-28, from the list of ideas for new tabs offered with
Match a texture, and accepted every recommendation (S1-S11) the same day.

Open issues: #123 and #153 (synthesis time at 30 s). (#124 and #125 were fixed 2026-12-30.)

This project is AI-assisted: the document and `tools/measure_draw_voice.py`
were drafted by Claude (Claude Code), for Cho to review.

## In short

The source-filter theory says a voice is a source (the larynx's pitch and
buzz or hiss) and a filter (the vocal tract's spectral envelope, which sets
the vowel), and that the two can be changed apart. No tab on the page let a
reader hear that directly: Draw speech draws a Klatt synthesizer's
resonances, not a free filter.

What was built: a tab where the reader draws a pitch line, a breathiness
line, and a filter curve (48 points over 50 Hz to 8 kHz) at a few moments,
and sonore's `source_filter_synthesize` makes the voice. The reader can
also take the pitch and breathiness from another sound, or copy its
filter at one moment. Taking the source gives back the pitch and, since
2026-12-30, the breathiness (#124); D4C reads shares above about 0.1 high.

## Terms

- **F0**: the fundamental frequency of the voice, in Hz; the pitch line.
  0 means unvoiced.
- **Spectral envelope (the filter)**: the smooth curve of level (dB) over
  frequency that the harmonics and noise are shaped by.
- **Noise share (breathiness)**: the fraction of the power, from 0 to 1,
  that is noise rather than harmonics. sonore's aperiodicity ratio is its
  square root.
- **ERB scale**: a frequency scale spaced by the bandwidths of the ear's
  auditory filters (equivalent rectangular bandwidths); equal steps on it
  are roughly equal steps in hearing.
- **Moment**: a time, in seconds, at which a filter curve is drawn; the
  filter is blended between moments.
- **F0 track, CheapTrick, D4C**: the three WORLD-style analyses sonore
  provides (`so.f0_track`, `so.pitch_adaptive_envelope`,
  `so.band_aperiodicity`), which measure pitch, envelope, and aperiodicity
  from a sound.
- **Cents**: a hundredth of a semitone (1/1200 of an octave).

## Why

The source-filter theory of speech (Fant, 1960) says a voice is two things
that can be changed independently: a source that sets the pitch and the
buzz or hiss, and a filter that sets the vowel. This tab lets the reader
hear the two changed apart: raising the pitch line leaves the drawn curve as it
was, and redrawing the curve leaves the pitch as it was (V2 measures that
the sound follows the drawn curve; no listening test was run). A curve can also be drawn with no formant peaks at all, which no vowel's envelope has.

It differs from Draw speech, which draws the parameters of Klatt's (1980)
synthesizer: formant frequencies and bandwidths, each a resonance. Here the
filter is any curve at all, not a set of resonances, and the source has two
controls, not twenty.

`../app.md` listed "an F0 contour drawn over a recording and resynthesized
with WORLD" among its further ideas. S6 below covers that as a second step.

## How the claims are verified

Every number is tagged **[measure]** (printed by `tools/measure_draw_voice.py`,
which runs sonore 0.8.0 natively on one core, as Pyodide has none to spare,
on a 4-core Linux cloud container with Python 3.13, NumPy 2.5, and SciPy
1.18, one run each; it is not an independent check) or **[estimate]**. The
drawn voice it measures is the starting drawing proposed in S5: F0 from 130
down to 95 Hz with a rise in the middle, and the envelopes of /a/, /i/, and
/u/ (Peterson & Barney's male formants with Klatt's bandwidths, a -6 dB per
octave slope, held at 60 dB below the peak) at 10%, 50%, and 90% of the
sound, with 0.1% of the power noise, at 16 kHz.

(2026-12-30: the page now pins sonore 0.11 (`sonore>=0.11,<0.12` in
`pyproject.toml`), and the adversarial review reran
`tools/measure_draw_voice.py` on sonore 0.11.0 (output in the review's
scratch folder). V2 and V3 reproduce exactly; V1 is in range; V4 and V5
moved, as noted under each. The script's drawing is close to, not the same
as, the built one: its slope is -6 dB per octave from 100 Hz, where
`vowelLevel` in `app/draw_voice/model.js` is flat below 200 Hz and rounds
its points to 0.1 Hz. With the built example curves V2's table is the
same, except /u/'s noise maximum at 2.0 dB instead of 1.9.)

## What sonore provides

Everything the drawn tab needs is public in sonore 0.8, so it needs no new
sonore release. (2026-12-30: the page uses the same functions on the
pinned sonore 0.11.0.)

- `so.source_filter_synthesize(f0, envelope, aperiodicity, duration=, rng=)`
  makes harmonics on the F0 track carrying `S (1 - a)` and shaped noise
  carrying `S a`, where `S` is the envelope's power and `a` the noise
  share, on the aperiodicity's grid (5 ms hop).
- `so.SpectralEnvelope(power, t, f, fs=)` is an envelope made by hand: it
  reads power linearly in time and in dB over frequency, held beyond its
  ends. So a drawn curve's points, at the moments drawn, *are* the
  envelope; nothing app-side interpolates them. (2026-12-30: sonore
  reads it linearly in dB over both time and frequency, not linearly in
  power over time. `_GridView.__call__` in sonore's
  `views/spectral_envelope.py` interpolates the log, and halfway between
  0 and -20 dB it reads -10.0 dB, where linear power would give -3.0 dB.
  The built page agrees with sonore: `curveAt` in `model.js` blends in dB,
  and `test_the_filter_blends_between_moments` checks it.)
- `sonore.views.aperiodicity.Aperiodicity(ratio, t, fs, method)` is an
  aperiodicity made by hand, on the FFT grid. It also sets the synthesis
  grid, which a hand-made envelope with three moments could not.
- For S6: `so.f0_track`, `so.pitch_adaptive_envelope` (CheapTrick), and
  `so.band_aperiodicity` (D4C) measure all three from a sound, and
  `Aperiodicity.bands(..., envelope=)` averages the noise share into one
  number per time window. (2026-12-30: at 16 kHz D4C has a single band,
  centered at 3 kHz; below it the share is interpolated up from -60 dB at
  0 Hz, per sonore's `band_aperiodicity` docstring. A power-weighted
  average therefore reads the near-zero values below 3 kHz, where a
  vowel's power is; see S6 and #124.)

Two things to know:

- With an aperiodicity given, the noise share is whatever it says, also
  where the F0 is 0. Where the drawn F0 has a gap, the tab must set the
  share to 1, as sonore does itself when there is no aperiodicity;
  otherwise the gap is nearly silent [measure: RMS 0.009 in a gap against
  0.19 voiced].
- The harmonics start in cosine phase, so each period is a sharp pulse,
  "peakier than a voice's" in sonore's words (S7) [untested: no listener
  named].

## Measurements

**V1. Synthesis is about as fast as Klatt.** [measure] On one core, warm:
0.06 s for 0.6 s, 0.22 to 0.29 s for 2 s, 1.3 to 1.6 s for 10 s, and 5.1 to
6.4 s for 30 s, much the same with a 512- or 1024-point grid for the noise
(cold calls within 15%). In the browser that is about 0.3 to 0.5 s for 2 s
and 7 to 11 s for 30 s [estimate: by the factor of 1.3 to 1.7 in
`../app.md`, M2]. Klatt does 3 s in 0.28 s natively (M2), so this is
the same order.

(2026-12-30: on sonore 0.11.0 the review measured 0.26 to 0.37 s for 2 s
and 6.0 to 6.9 s for 30 s warm, on a loaded machine. The browser factor
of 1.3 to 1.7 is app.md's weaker figure, "one call, two different
machines". app.md's headless-Chromium table gives Draw speech 2.9 s for
30 s against M2's native Klatt rate of about 0.92 s per 10 s, a factor
near 1.0 at 30 s, though on sonore 0.7.0. The browser time is still not
measured for this tab (#123).)

**V2. The sound has the drawn envelope.** [measure] Steady vowels at
130 Hz, 2 s, the spectrum of the result against the drawn curve after
removing the overall level, 100 Hz to 6 kHz:

| vowel | harmonics alone: median, max | noise alone: median, max |
|---|---|---|
| /a/ | 0.3, 1.1 dB | 0.3, 2.8 dB |
| /i/ | 0.3, 1.0 dB | 0.3, 2.9 dB |
| /u/ | 0.3, 1.0 dB | 0.3, 1.9 dB |

Above 6.5 kHz the harmonics fade out (sonore's `harmonic_complex` fades
from 0.9 of 7.2 kHz); the noise does not. A check the other way round does
not work: CheapTrick measuring the moving drawn voice gives back the curve
to a median of 1.3 dB but a 90th percentile of 29 dB, because a 60 dB
fall from /a/'s F2 leaks into CheapTrick's three-period window. So the tab
should not draw a measured envelope of its result as a check.

**V3. 48 points make a curve.** [measure] The syllable train's CheapTrick
envelope kept at N points, equally spaced on the ERB scale from 50 Hz to
8 kHz, and read back as sonore reads an envelope, against the full one
(1025 points), 100 Hz to 7 kHz, voiced time windows:

| points | median | 90th percentile | max |
|---|---|---|---|
| 16 | 1.84 | 6.31 | 18.9 dB |
| 24 | 1.22 | 4.20 | 13.3 dB |
| 32 | 0.57 | 2.56 | 13.8 dB |
| 48 | 0.26 | 1.45 | 7.0 dB |
| 64 | 0.16 | 0.95 | 7.3 dB |
| 96 | 0.07 | 0.41 | 3.9 dB |

48 points copy a measured envelope to within 1.5 dB nine times in ten,
and are few enough to see and drag on a phone [untested: not tried on a phone].

**V4. Measuring a sound is slower than making one.** [measure] For S6.
On one core: the Draw speech tab's sound (0.6 s) takes 0.51 s for
`f0_track`, 0.04 s for CheapTrick, and 0.06 s for D4C; the syllable train
(2 s) 1.17, 0.12, and 0.17 s. `f0_track` is most of it, about 0.6 s per
second of sound, so 30 s would take about 18 s natively and 25 to 30 s in
the browser [estimate: linear in duration, then M2's factor]. sonore's other
aperiodicity, `harmonic_aperiodicity`, took 6.4 s for 2 s and is not
proposed.

(2026-12-30: this no longer reproduces on sonore 0.11.0, whose CHANGELOG
(0.10.0) says `f0_track` runs about twice as fast. Three single-core runs
of `tools/measure_draw_voice.py` gave `f0_track` 0.14 to 0.24 s for the
0.6 s sound and 0.53 to 0.65 s for the 2 s train, about 0.26 to 0.32 s
per second of sound, so about 8 to 10 s natively for 30 s [estimate:
linear in duration]. `harmonic_aperiodicity` took 11 to 13 s for 2 s.
The browser time is not measured (#123).)

**V5. Copy synthesis keeps the pitch.** [measure] The syllable train
measured (F0, CheapTrick, D4C) and rebuilt by `source_filter_synthesize`:
the rebuilt sound's F0, tracked again, is voiced where the original was in
95% of time windows and within 0.2 cents (median; 6.2 cents nine times in
ten) of it.

(2026-12-30: the script counts windows where voicing agrees in both
directions, unvoiced windows included, so the measure is "voicing agrees
in N% of windows". On sonore 0.11.0 it gives 98% of windows, and F0 within
0.2 cents (median) and 7.1 cents nine times in ten.)

## Proposed design

### Layout (sketch)

    [ Source                                                             ]
    [  Pitch     ~~~~~~~~~\___/~~~~~~~~\________      (log Hz, 50-500)    ]
    [  Breathy   ______________/‾‾‾‾\____________     (0-100% noise)      ]
    [  Filter    ▲ /a/          ▲ /i/          ▲ /u/  (moments: drag, add)]
    [ Filter at the chosen moment                                        ]
    [  dB  ^\_/\__/\___                     the other moments faint      ]
    [      +------------------------- frequency (ERB scale, 50 Hz-8 kHz)  ]
    [ Result spectrogram (shared)                                        ]

The two source lines share one time axis with the page's other tabs. The
moments of the filter are marks on that axis; choosing one shows its
curve below, which is drawn by dragging across it as Draw speech's tracks
are (the points under the pointer follow it).

### The sound

At the page's duration and rate, on a 5 ms grid with a 1024-point FFT:

- The F0 line, with 0 where it is erased, is the `f0` track.
- The breathiness line is the noise share `a`, the same at every frequency
  (S4), set to 1 wherever the F0 is 0; its square root is the
  aperiodicity's ratio.
- The curves are a `SpectralEnvelope` of their points' power at the
  moments' times, read by sonore linearly in time between moments and held
  before the first and after the last. (2026-12-30: linearly in dB, not
  in power; see "What sonore provides".)
- The noise is seeded (S10). The result is brought to one RMS, as on the
  other tabs.

## Decisions

**S1. The tab's name.** (a) Draw a voice; (b) Draw source and filter;
(c) Draw a vowel.
*Recommended:* (a), Cho's own words, verb-first like the others. Its risk
is being confused with Draw speech; the README line and the tab's first
sentence say the difference (the filter is a curve, not resonances).

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as "Draw a voice"; the README's tabs table
says how it differs from Draw speech.

**S2. How the filter is drawn.** (a) Envelope curves (dB over frequency)
at moments placed on the time axis, blended between moments; the page
starts with three and the reader can add, move, and remove them; (b) a
smooth envelope painted on time × frequency, as on Draw spectrogram;
(c) one curve for the whole sound.
*Recommended:* (a). A curve per moment is the filter as the theory draws
it, and blending between moments makes a diphthong or a word from a few
curves. (b) is Draw spectrogram again with the harmonics laid under it,
and (c) is (a) with one moment.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as recommended, starting with three moments;
a single moment is held over the whole sound ("As built").
`test_the_filter_blends_between_moments` checks the blend.

**S3. The curve's points and axes.** 48 points equally spaced on the ERB
scale from 50 Hz to 8 kHz (V3), on a dB axis 60 dB tall; a point dragged
below the axis sits at its floor.
*Recommended:* as stated. 32 points would do for drawn vowels, but 48
keeps a measured envelope (S6) to within 1.5 dB.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built with 48 points; `points()` in
`draw_voice.py` and the page's model give the same frequencies, and
`test_the_example_is_the_starting_voice_and_checks` checks the example's.

*What came of it (2026-12-30):* the 1.5 dB above is V3's 90th percentile;
the maximum is 7.0 dB. So 48 points keep a measured envelope to within
1.5 dB nine times in ten, 7 dB at worst (V3's table, which reproduces on
sonore 0.11.0).

**S4. What the source has.** (a) A pitch line (50 to 500 Hz on a log axis,
erased stretches unvoiced) and a breathiness line (the share of noise,
0 to 100%, the same at every frequency); (b) as (a), with the noise share
rising with frequency as in a real voice, by a fixed rule; (c) as (a), plus
a voice quality (Fant's Rd, from pressed to lax), as a slope added to the
filter.
*Recommended:* (a). What is drawn is what is heard: "30% of the power is
noise" needs no rule to explain. (b) invents a rule sonore does not have.
(c) would mix the source into the filter, which is the thing the tab
separates; it can come later if wanted.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as (a): a pitch line on a log axis and a
breathiness line, the same share at every frequency.
`test_breathiness_adds_noise_between_the_harmonics` and
`test_an_unvoiced_stretch_is_noise_and_the_pitch_moves_with_the_line`
check them.

**S5. The starting drawing.** (a) /a/, /i/, /u/ at 10%, 50%, and 90% of
the sound on a falling pitch with a rise in the middle, breathiness 0.1%
(the drawn voice measured above); (b) one /a/ on a flat 120 Hz;
(c) the Draw speech tab's word, measured (needs S6).
*Recommended:* (a). It moves, so the first sound already shows the filter
changing and the pitch changing separately.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built in `app/draw_voice/model.js` from the
vowels' formants, with the slope flat below 200 Hz ("As built"); the
example is `app/examples/draw_voice.json`, checked by
`test_the_example_is_the_starting_voice_and_checks`.

**S6. Starting from a sound.** (a) Not offered; (b) a Source list (as on
Quilt a sound) and "Take the source": the sound's F0 and its power-weighted
noise share become the two lines, which can then be redrawn; (c) (b), and
"Copy the filter here": the sound's envelope at the chosen moment becomes
that moment's curve (48 points, V3); (d) the whole measured envelope every
5 ms, which a few curves cannot hold.
*Recommended:* (c), built after the drawn tab. It lets the reader put one
sound's source under another's filter, which is the theory's strongest
demonstration, and keeps one way of holding the filter. Measuring is slow
at long durations (V4: about 25 to 30 s in the browser for 30 s), so it
runs once per Take or Copy, with the page's progress label, not on every
stroke. (d) would need a second kind of filter on the page.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as (c): the Source list, Take the source, and
Copy the filter here, measuring once per request (see "As built").
`test_a_drawn_voice_measured_gives_back_its_pitch_voicing_and_filter`
checks the pitch, voicing, and filter peak. Not timed in the browser.

*What came of it (2026-12-30):* Take the source gives back almost no
breathiness. A voice drawn at 130 Hz with a noise share of 0.05, 0.25, and
0.5 comes back at a median of 0.0000, 0.0001, and 0.0002 (review script
`breathy.py`, through `draw_voice.synthesize` and `measure_steps`), and
Draw speech's sound gives a median of 0 over 71 voiced windows. The cause
is D4C's single 3 kHz band at 16 kHz (see "What sonore provides"), read
by a power-weighted average. The test only asks for a median under 0.3, so
it passes. Tracked in #124. The "25 to 30 s" above rests on V4's sonore
0.8.0 timing; on 0.11.0 the native estimate is about 8 to 10 s for 30 s
(see V4), and the browser time is still not measured (#123).

*What came of it (2026-12-30, later):* fixed in #124. The share is now
D4C's averaged over the bands it measures (3 kHz to Nyquist), unweighted.
Over six drawn vowels (F0 100, 150, and 220 Hz, two seeds;
`tools/measure_breathiness_round_trip.py`), shares drawn at 0.01, 0.05, and
0.25 come back at medians of 0.010, 0.050, and 0.40 (0.31 to 0.52); the old
reading gave 0.0001, 0.0002, and 0.0012. A share of 0.5 comes back as 1,
and the F0 track finds only 38% of its windows voiced. D4C reading high
shares high is sonore's, not changed here.

**S7. The buzz.** sonore starts every harmonic in cosine phase, so each
period is a single sharp pulse, buzzier than a voice. (a) Accept it, as
sonore's own resynthesis does; (b) a small sonore change: pass
`harmonic_complex`'s `phases=` through `source_filter_synthesize`
(presets include "random" and "schroeder-"), with a choice in the tab;
(c) the tab builds the harmonics itself.
*Recommended:* (a) for this tab, and (b) raised with sonore separately if
Cho wants it. (c) would copy sonore's level bookkeeping into sonore-sketch.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as (a); the harmonics start in cosine phase
as sonore makes them. (b) was not raised with sonore in this work.
"Buzzier than a voice" is [untested: no listener named].

**S8. Duration.** The page's duration, up to 30 s (V1: about 7 to 11 s in
the browser at 30 s), without a slow note.
*Recommended:* as stated, one rule for every tab.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built: the tab uses the page's duration up to
30 s with no slow note. `test_the_voice_is_at_the_pages_duration_and_level`
checks the duration. The 7 to 11 s is still an estimate; see V1's
2026-12-30 note and #123.

**S9. Where it goes.** (a) Right after Draw speech, its neighbor in
subject; (b) last, after Match a texture.
*Recommended:* (a). Tab id `draw_voice`, link `#tab=draw-a-voice`. Its
sound is not offered as a source to other tabs in this step.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built after Draw speech, with tab id
`draw_voice` and link `#tab=draw-a-voice` (`app/share.js`, README).

**S10. The noise's seed.** (a) A fixed seed, saved, with no New draw
button; (b) a New draw button, as Scatter events has.
*Recommended:* (a). Only the breathy and unvoiced parts use the noise, and
a new draw of it is barely audible [untested: no listener named].

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built: a saved seed (1 in the example), no New
draw button; `check()` in `draw_voice.py` and `model.js` require a whole
number from 0 up, and `tests/test_fingerprints.py` pins the sound.

**S11. What is saved.** `{"draw_voice": 1, "sonore": "0.8.0", "duration",
"fs", "f0": [[times], [Hz, 0 unvoiced]], "breathiness": [[times],
[shares]], "filter": {"f": [48 Hz], "moments": [times], "db": [[48 per
moment]]}, "seed": 1}`, times in seconds, as Draw speech saves its tracks.
*Recommended:* as stated, with the frequencies saved, not implied, so a
later change to S3 still opens old files.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built, with the frequencies saved and checked
to be increasing ("As built"). (2026-12-30: the state the Python half takes
now carries `"sonore": "0.11.0"` (the `draw_voice.py` docstring); the page
saves the sonore version once for the whole document, not in this tab's
section (`app/document.js`).)

## Order of work

1. Cho answers S1-S11 (done, 2026-10-28).
2. The drawn tab (done): `src/sonore_sketch/draw_voice.py`, `app/draw_voice/`,
   tests (unvoiced gaps are noise; the result's spectrum follows a steady
   drawn curve, as V2), an output fingerprint, the worker's file list,
   the README's tabs table, a screenshot, and an example drawing.
3. S6 (c) (done): the Source list, Take the source, and Copy the filter
   here.
4. Time it in the browser (Cho, locally), to replace the [estimate]s in V1
   and V4. (2026-12-30: not done yet; #123.)

## As built

- `src/sonore_sketch/draw_voice.py` and `app/draw_voice/`. The pitch line
  holds 0 for unvoiced: between two breakpoints at 0 the voice is
  unvoiced, and between a voiced breakpoint and one at 0 the voiced one's
  pitch is held, so it never glides down to 0. Unvoice puts 0 at the
  stretch's ends and keeps the line's pitch 1 ms outside them.
- The filter's points are saved with each document (S11) and checked to be
  increasing, so a later change to S3 still opens old files. A single
  moment is held over the whole sound.
- The starting curves (S5) are made in `app/draw_voice/model.js` from the
  vowels' formants as resonances in cascade with a -6 dB per octave slope
  above 200 Hz (flat below, so the first formant is the peak), held at
  -60 dB. The vowel menu has five of Peterson & Barney's men's vowels.
- Clear leaves a steady 100 Hz through one flat curve at -30 dB, the
  middle of the axis, as Draw speech's Clear leaves a schwa.
- With a tenth tab the tab buttons' labels take two lines at 1280 px.
- `tests/test_draw_voice.py` checks the drawn filter is heard (V2), an
  unvoiced stretch is noise, breathiness fills between the harmonics, and
  the filter blends between moments; `tests/test_fingerprints.py` pins a
  1 s case with an unvoiced gap and rising breathiness.
- S6: the section saves its `source` (Draw speech's sound until one is
  chosen), which is not heard: the page leaves it out of the state it
  synthesizes (`soundState` in `app/document.js`), so choosing a source
  does not make the voice again. Take and Copy send the page's usual
  request with `"measure": true` and the source's own drawing or recording
  (`measureState`); `draw_voice.measure_steps` makes the source as Quilt a
  sound does and gives back its pitch, noise share, and filter every 5 ms.
  The page keeps the last measurement while the source's sound stays the
  same, so Copy after Take does not measure again.
- Taking the source: each voiced run of the pitch is simplified in Hz to
  within a quarter of a semitone at the run's lowest pitch, and each
  unvoiced run becomes 0 at its first and last window. (2026-12-30: the
  pitch line reads a 0 breakpoint followed by a voiced one as voiced from
  the 0 on, in both `pitchAt` and `draw_voice.pitch`, so a taken unvoiced
  run is heard one 5 ms window shorter than measured, and a single
  unvoiced window is not heard; review script `taken.mjs`. Tracked in
  #125.) (2026-12-30, later: fixed in #125; a time on a 0 breakpoint is
  now unvoiced in both, so a taken run keeps every window.) A line that would
  pass 2000 breakpoints is simplified more loosely, then its shortest
  voiced or unvoiced runs merged into their neighbors. The breathiness is
  taken from the voiced windows only (unvoiced ones are all noise when
  heard), within 0.02. (2026-12-30: the taken breathiness is near 0
  whatever the source; see S6's 2026-12-30 line and #124.)
- Copying the filter takes the measured window nearest the moment, read
  onto the section's points in dB over the ERB scale, with the loudest
  voiced window at 0 dB and the floor at -60 dB.
- Not yet timed in the browser: V1's and V4's browser figures are still
  estimates.

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its sources,
and sonore 0.11.0, given only the document and what it cites. This is
still Claude checking Claude and does not replace review by Cho.

Fixed in this document:

- sonore blends moments in dB, not linearly in power: dated notes in "What
  sonore provides" and "The sound".
- S3 dropped "nine times in ten" from V3: S3's 2026-12-30 line.
- V5's measure counts agreement in both directions: V5's 2026-12-30 note.
- The measured drawing differs slightly from the built starting drawing:
  the 2026-12-30 note in "How the claims are verified".
- V1's browser factor uses app.md's weaker figure: V1's 2026-12-30 note
  cites the headless-Chromium table too.
- V4, V5, and S6's timing were measured on sonore 0.8.0: dated notes under
  "How the claims are verified", V4, V5, and S6 give the 0.11.0 numbers;
  the browser timing itself is #123.

Filed as issues:

- Take the source gives back almost no breathiness (finding 1): #124;
  S6's 2026-12-30 line states it.
- A taken unvoiced run loses its last window (finding 4): #125; noted in
  "As built".
- Browser timing of measuring and synthesis (finding 2's browser part):
  #123.

Not taken up: none.

## References

- Fant, G. (1960). *Acoustic Theory of Speech Production.* Mouton.
- Klatt, D. H. (1980). Software for a cascade/parallel formant
  synthesizer. *JASA*, 67(3), 971–995.
- Morise, M., Yokomori, F., & Ozawa, K. (2016). WORLD: a vocoder-based
  high-quality speech synthesis system for real-time applications.
  *IEICE Transactions on Information and Systems*, E99-D(7), 1877–1884.
- Peterson, G. E., & Barney, H. L. (1952). Control methods used in a study
  of the vowels. *JASA*, 24(2), 175–184.
