# The Scatter events tab

A sixth tab: one short event copied at random times, with a drawn rate and
sliders for how regular the timing is and how much each copy's level and
pitch vary. At a low rate the events stand apart; at a high one they pile up
into a texture. The tab plays the sound and plots the statistics that change
as they pile up. The sound comes from sonore's `so.event_train`, and the tab
follows the "From single events to a texture" section of sonore's
[Sound textures](https://choyun1.github.io/sonore/gallery/textures.html)
gallery page, with the reader moving the knobs. Its internal tab id was
`events` (now `scatter_events`, since 2026-10-20); its name on the page is **Scatter events** (E1).

Status: built (see "As built" and "Changes after the first build" at the end). Cho answered four questions
on 2026-10-14: add lowpass-filtered impacts such as claps to the events
(E2), build the rate sweep in as a drawn track (E3), the name (E1) and the
README tagline (E9); the rest was built as recommended, except E5 (see
"As built").

Open issues: none. (#126 was fixed 2026-12-30.)

This project is AI-assisted: the document and `tools/measure_scatter_events.py` were
drafted by Claude (Claude Code), for Cho to review.

## In short

A sound texture, such as rain or applause, is many similar events heard
together. One way to hear what that means is to start from one
short event and add copies until the single events disappear, and to hear
separately what the rate, the regularity of the timing, and the spread of
the copies' levels and pitches each do. sonore's `so.event_train` makes such
a sound, but only from code.

What was built (2026-10-14 and 2026-10-15): a tab, Scatter events, where
the reader picks one of four events (a chirp, a tone pip or harmonic
complex, a band of noise, or a lowpass-filtered impact), draws the rate as
a track from 1 to 1000 events per second, and sets three sliders: how
regular the timing is, and how much each copy's level and pitch vary. The
tab plays the sound and shows its spectrogram and its modulation
spectrogram. Each copy is made at its own pitch with sonore's functions,
rather than by sonore resampling the event; at 1000 events per second with
500 ms chirps and a 1200-cent spread, 2 s of sound went from 29.7 s to
1.3 s natively (one run, no script; see "Changes after the first build").
The sparsity plots
first planned (E7) were built and then replaced by the modulation
spectrogram the same day.

## Terms

- **Event:** the one short sound the tab copies, 10 to 500 ms long (the
  impact: eight decay time constants, at least 50 ms).
- **Rate:** the number of events per second at each moment, drawn as a
  track on a log axis from 1 to 1000.
- **Regularity (gamma shape k):** the gaps between events are drawn from a
  gamma distribution with mean 1 s (before the rate scales them) and shape
  k. At k = 1 the timing is random (Poisson); at k = 64 it is nearly
  regular. The gaps vary by about 1/√k of their mean.
- **Level spread:** the standard deviation, in dB, of a normal
  distribution from which each copy's level change is drawn (0 to 12 dB).
- **Cents:** a pitch interval; 100 cents is a semitone and 1200 cents an
  octave. **Pitch spread** is the standard deviation, in cents, of each
  copy's pitch shift (0 to 1200 cents).
- **Sampling rate (fs) and Nyquist frequency:** the page samples at
  16 kHz, so the highest frequency it can hold, the Nyquist frequency, is
  8 kHz. The code caps several frequencies at 0.45 fs, 7.2 kHz.
- **Envelope sparsity:** a band's envelope variance divided by its mean
  squared. It is high when events stand apart and low for noise.
- **Spectral centroid:** the power-weighted mean frequency of a sound, in Hz.
- **Modulation spectrogram:** how deeply each frequency band's envelope
  rises and falls at each modulation rate (Hz) over time, from sonore's
  `ModulationSpectrogram`. **Pooled depth** is that depth averaged over the
  bands. A cell is **valid** (measured) when its analysis window lies
  wholly inside the sound; the page shows the others in gray.

## Why

The other tabs draw a picture of a sound. This one has no picture to draw
beyond the rate: its point is what a few distributions do to a sound. A
texture is "many similar events", and one way to hear that is to start
from one event and add more until single events disappear. The rate,
the regularity of the timing, and the spread of levels and pitches each
change the sound in a different way, and each changes a different statistic.
A slider for each lets the reader change one at a time [untested: no listener named].

## How the claims are verified

Every number is tagged **[measure]** (printed by `tools/measure_scatter_events.py`,
which runs sonore natively at 16 kHz, 5 s renders, one run each, on a 4-core
Linux cloud container; it is not an independent check) or **[estimate]**.

(2026-12-30: `tools/measure_scatter_events.py` prints only V1, V2, and V3.
The numbers tagged [measure] in "As built", "Changes after the first
build", and "One window for every modulation rate" came from one-off runs
whose scripts were not kept, so they have no script to rerun. Some are
pinned by tests in `tests/test_scatter_events.py` (the window's rates, the
0.5 to 2.5 s valid span at 3 s, no invalid band cells, the 0.15 dB match);
the timings, the "6 of 28 bands" counts and the "±0.3 s" and "±0.14 s"
blur widths are not. The blur widths are also not defined: the document
does not say which measure of an event's spread in time they are. The
adversarial review below reran several of the timings.)

## What sonore provides

`so.event_train(event, duration, intervals, *, rate_scale, level_db,
pitch_cents, lead, rng)` copies `event` at onsets whose intervals are drawn
from `intervals` (a number or a SciPy distribution), on a clock that
`rate_scale` (a number or a `(times, values)` track) speeds up or slows down.
Each copy's level (dB) and pitch shift (cents) are drawn from `level_db` and
`pitch_cents`. A higher copy is also shorter, as a tape played fast is.
The statistics come from sonore's texture model (`TextureStats.measure`, in
`sonore.texture`), the same ones the gallery plots.
(2026-12-30: since the changes after the first build, the tab computes
sonore's `ModulationSpectrogram` instead of `TextureStats`; see
`modulation()` in `src/sonore_sketch/scatter_events.py`. The pin is now
`sonore>=0.11,<0.12` in `pyproject.toml`.)

**Speed depends on the sonore release.** In sonore 0.6, a pitch spread makes
renders slow, because each distinct pitch shift gets its own resampling
filter. sonore PR #195 (decided by Cho on 2026-10-14, option B1 of sonore's
`docs/design/sources/event-train-speed.md`) reads the event with a shared
windowed sinc instead. [measure] 5 s renders of the chirp:

| settings | sonore 0.6 | with PR #195 |
|---|---|---|
| 30/s, nothing spread | 0.01 s | 0.01 s |
| 300/s, level 6 dB, pitch 100 cents | 6.6 s | 0.16 s |
| 1000/s, level 12 dB, pitch 300 cents | 21.6 s | 0.46 s |
| 100/s, pitch 300 cents, rising track | 11.0 s | 0.24 s |

So the tab waits for the sonore release that carries PR #195, then raises
this project's pin to it (E10).

## Measurements

**V1. Render and statistics times for each event.** [measure]
With PR #195, render plus statistics for 5 s, by event:

| settings | chirp | tone pip | noise burst | impact |
|---|---|---|---|---|
| 30/s, nothing spread | 0.01 + 0.48 s | 0.01 + 0.31 s | 0.01 + 0.26 s | 0.01 + 0.25 s |
| 1000/s, nearly regular | 0.01 + 0.27 s | 0.01 + 0.24 s | 0.01 + 0.26 s | 0.01 + 0.29 s |
| 300/s, 6 dB, 100 cents | 0.16 + 0.33 s | 0.18 + 0.31 s | 0.16 + 0.25 s | 0.27 + 0.27 s |
| 1000/s, 12 dB, 300 cents | 0.46 + 0.44 s | 0.50 + 0.31 s | 0.53 + 0.25 s | 0.75 + 0.60 s |
| 100/s, 300 cents, rising track | 0.24 + 0.29 s | 0.27 + 0.28 s | 0.26 + 0.28 s | 0.41 + 0.57 s |

The slowest is about 1.4 s natively, so about 2 to 2.4 s in the browser
[estimate: by the factor of 1.3 to 1.7 in `../app.md`, M2]. That is fine on
releasing a slider, not while dragging one (E6).

(2026-12-30: V1 and V2 are superseded. They time render plus
`TextureStats`, which the tab no longer computes; it computes the
modulation spectrogram instead, and that pipeline's time is in no script.
They also did not reproduce: the adversarial review reran
`python tools/measure_scatter_events.py` on sonore 0.11.0, numpy 2.5.3, a
4-core Linux container, and got statistics of 0.52 to 0.96 s against the
0.24 to 0.60 s above, and a curve of 3.76 to 7.70 s per event against
1.95 to 2.43 s. The original run's sonore build and numpy version were not
recorded.)

**V2. The sparsity-against-rate curve costs about 2 s per event.**
[measure] Seven renders (1 to 1000 per second) and their statistics:
1.95 to 2.43 s, depending on the event. It is computed once per event and
kept (E7).

**V3. The impact's cutoff sets its color; its decay is set directly.**
[measure] Spectral centroid of the impact (white noise under an exponential
decay, then a 4th-order causal Butterworth lowpass so the onset stays
sharp): about 270 to 320 Hz at a 500 Hz cutoff, 900 to 1000 Hz at 2 kHz,
and 2400 to 2900 Hz at 6 kHz, for decay time constants of 2 to 30 ms.
(2026-12-30: the script prints 1022 Hz for a 30 ms decay at the 2 kHz
cutoff and 321 Hz at 500 Hz, so the ranges are about 270 to 320 Hz and
900 to 1020 Hz; adversarial review, `python tools/measure_scatter_events.py`
on sonore 0.11.0.)

## Proposed design

### Layout (sketch)

    [ Event: (chirp) (tone pip) (noise burst) (impact)   event knobs ... ]
    [ Rate track: events per second over 5 s, log axis 1 to 1000        ]
    [ Regularity ---o---   Level spread ---o---   Pitch spread ---o---   ]
    [ New draw ]  [ Play ]
    [ Spectrogram with playhead                                          ]
    [ Sparsity by band ]   [ Sparsity against rate, with this sound's dot ]

### The sound

Five seconds at 16 kHz, like the other tabs' defaults. The intervals are
`stats.gamma(k, scale=1 / k)` (mean 1 s, k from the regularity slider), and
the drawn rate track is passed as `rate_scale`, so the track *is* the rate
in events per second at each moment. `lead` is the event's length, so the
start is as dense as the rest. The result is brought to one RMS before
playback, as the gallery does, because the power grows with the rate.

## Decisions

**E1. The tab's name.** The other tabs are named verb-first ("Draw
speech", "Erase modulation"). Candidates: (a) Scatter events; (b) Repeat an
event; (c) Pile up events; (d) Sprinkle events; (e) Draw event rate, since
the rate is now drawn; (f) Draw a texture, which promises the most and is
only true at high rates.
*Recommended:* (a). It says what the tab does (copies scattered in time)
and fits the verb-first names.

*Decided (2026-10-14):* (a), Scatter events.

*What came of it (2026-10-14):* the tab is labeled Scatter events on the
page. Its internal id was `events` until 2026-10-20 and is now
`scatter_events`; files saved with the old id still open
(`src/sonore_sketch/page.py`, which maps `events` to `scatter_events`).

**E2. The events.** (a) chirp 2 to 6 kHz (the gallery's), tone pip,
noise burst, and an impact; (b) only the chirp and the impact.
Cho asked for lowpass-filtered impacts such as claps.
*Recommended:* (a), each with its own knobs: the chirp's lowest and highest
frequency, the tone pip's frequency, an event length of 10 to 100 ms for
these three, and for the impact a decay time constant (2 to 50 ms) and a
lowpass cutoff (300 Hz to 8 kHz; V3). The impact lasts eight time
constants, at least 50 ms. Every event is made with sonore's own functions
(`so.exponential_chirp`, `so.pure_tone`, `so.gaussian_noise`,
`so.butter_filter`), so the tab adds no formulas.

*What came of it (2026-10-14):* built as recommended: four events, the
impact lasting eight time constants and at least 50 ms. On 2026-10-15 the
length range became 10 to 500 ms, the tone pip gained a harmonic complex,
and the noise burst became a band with two sliders (see "Changes after
the first build"). Each copy at a shifted pitch is now made by the tab
from these functions, with its frequencies times the pitch ratio. Tested
in `tests/test_scatter_events.py` (each event renders; the impact's length;
the cutoff sets the color; the pip and the noise band).

*What came of it (2026-12-30):* parts of two ranges do nothing. The code
caps the impact's cutoff and the noise band's top at 0.45 fs, 7200 Hz
(`_event_at` in `src/sonore_sketch/scatter_events.py`), so a cutoff from
7.2 to 8 kHz gives the same sound as 7.2 kHz, and the default noise band is
really 100 Hz to 7.2 kHz. A noise band whose lowest frequency is 7200 Hz or
more renders silence with no message; the adversarial review's
`docs/design/reviews/2026-12-30/scatter_events/cap.py` showed both (issue #126).

**E3. The rate.** Cho asked for the rate sweep as a track. (a) The drawn
track is the rate, events per second over time, on a log axis from 1 to
1000, drawn with the Tracks primitive (`draw_speech.md`); a fresh tab has a flat
track at 10 per second. (b) A rate slider plus a drawn track that scales
it.
*Recommended:* (a). One control instead of two, and a flat line is the
constant-rate case.

*What came of it (2026-10-14):* built as recommended: the drawn track is
`event_train`'s `rate_scale`, from 1 to 1000 per second, flat at 10 on a
fresh tab, and Clear brings it back to 10. Tested in
`tests/test_scatter_events.py` (`test_the_track_is_the_rate`, and the rate
limits in `test_bad_states_are_refused`) and in `tools/check_page.py` (a
rate stroke).

**E4. The sliders.** Regularity, the gamma shape k from 1 (Poisson) to 64
(nearly regular), log scale; level spread, a normal standard deviation from
0 to 12 dB; pitch spread, a normal standard deviation from 0 to 300 cents.
New draw changes the seed. *Recommended:* these ranges; a wider pitch
spread costs more (V1).

*What came of it (2026-10-14):* built with these ranges; Cho then widened
the pitch spread to 600 cents (2026-10-14) and to 1200 cents (2026-10-15).
The regularity tooltip says the gaps vary by about 1/√k of their mean,
which is the coefficient of variation of a gamma distribution with shape k.
Range limits are tested in `test_bad_states_are_refused`, and the widest
spread with the longest events in
`test_the_widest_pitch_spread_and_longest_events_render`.

**E5. Duration and sampling rate.** 5 s at 16 kHz, fixed. *Recommended*: fixed.
Shorter renders save little (the cost follows the number of distinct pitch
shifts, not the duration) and make the statistics noisier.

*What came of it (2026-10-14):* not built as recommended: the tab follows
the page's duration (0.05 to 30 s, 2 s by default) and its 16 kHz sampling
rate, for the reasons in "As built".

**E6. When it renders.** (a) On releasing a slider or finishing a stroke,
plots updated, sound played only on Play (as `../app.md` D10 does for the
other tabs); (b) while dragging. *Recommended:* (a); V1 rules out (b).

*What came of it (2026-10-14):* built as (a): sliders apply on release
(their `change` event in `app/scatter_events/tab.js`; the page's hint says
so). As on the other tabs, sounds up to 3 s also play on each change, and
New draw plays. Checked in `tools/check_page.py` (a slider, New draw).

**E7. The plots.** The spectrogram with a playhead; the envelope sparsity
of each band (var / mean² of its envelope), with Gaussian noise's value as a
dashed line; and the sparsity against rate (V2), the gallery's curve for the
chosen event with nothing spread, computed once per event and kept, with a
dot for the current sound when its track is flat. The last plot is a
one-way view: it says nothing about rhythm or onsets, and its caption says
so, as the gallery's does. *Recommended:* these three.

*What came of it (2026-10-14):* built as recommended, with the curve on
3 s renders and averaged over the event's own bands ("As built"). The same
day Cho chose to replace both sparsity plots with the modulation
spectrogram ("Changes after the first build"), so this decision is
superseded; the sparsity computation is no longer in
`src/sonore_sketch/scatter_events.py`. The modulation pictures are tested
in `tests/test_scatter_events.py` (`test_the_modulation_*`).

**E8. What is saved.** The event and its knobs, the track's breakpoints,
the three sliders, and the seed, with the sonore version, as the other tabs
save their state. *Recommended:* this.

*What came of it (2026-10-14):* built as recommended; the saved state is
listed in the docstring of `src/sonore_sketch/scatter_events.py`, and
drawings saved before the 2026-10-14 and 2026-10-15 changes open with the
new knobs at their defaults. Tested in `tests/js/scatter_events.test.mjs`
(a document saved before the tab existed opens with the starting events).

**E9. The README tagline.** Cho agreed to reword it. Now: "Draw on a
picture of sound and hear the result." Proposed: "Draw on a picture of
sound, or move a few sliders, and hear what sonore makes of it." The
paragraph under it gains one clause for this tab, and the tab count goes
from five to six. *Recommended:* change it in the PR that builds the tab,
so the README never describes a tab that is not there.

*Decided (2026-10-14):* the tagline becomes "A visual front end for
sonore's sound synthesis.", changed in the PR that builds the tab.

*What came of it (2026-10-14):* the README opens with that tagline. Its
tab count has since grown with later tabs (twelve on 2026-12-30). *What came of it (2026-12-30, later):* the tagline was taken out of the README in pull request #150, under Cho's rule that public text is written in full sentences; the README now opens with a paragraph that says what the page is.

**E10. The sonore release.** The tab needs a sonore release with PR #195
(E3's track uses `rate_scale`, already in 0.6; the speed needs #195).
*Recommended:* build the tab against sonore's main branch locally, and
merge it after that release, raising the pin from `sonore>=0.6,<0.7` in the
same PR.
That release also carries sonore PR #191, which made public the
modulation hooks the Draw and Erase modulation tabs read privately today;
against sonore's main branch 19 of this project's tests fail on
`_modulation_phase` [measure: `python -m pytest`, 2026-10-14]. So the pin
change also needs those tabs moved to the public hooks.

*What came of it (2026-10-14):* sonore 0.7.0 carried PR #195 and the
public modulation hooks, and the pin moved to it in this project's PRs
#65 and #67 before the tab was built ("As built"). The pin has since moved
with each release; on 2026-12-30 it is `sonore>=0.11,<0.12`
(`pyproject.toml`).

## Order of work

1. sonore: merge PR #195 and release (Cho).
2. This project: the tab (`src/sonore_sketch/scatter_events.py`, its page section,
   tests), the pin, and the README (E9, E10).
3. A screenshot and an example drawing, as for the other tabs.

## As built

Built on sonore 0.7.0, which carries PR #195 and the public modulation
hooks; this project's pin moved to it before the tab was built (PRs #65
and #67), so E10 needed nothing more here.

- **E5 changed: the tab follows the page's duration.** Every other tab and
  the page around it (the duration box, the waveform, the status line)
  work on the page's duration, so a fixed 5 s render would have left the
  duration box doing nothing on this tab and the waveform at the wrong
  length. The cost of following it: at the page's starting 0.6 s (2 s since
  2026-10-14), a few events and a noisier statistic. Sounds up to 3 s play on each change, as
  on the other tabs. The sampling rate is the page's, 16 kHz.
- **The sparsity curve uses 3 s renders,** not the gallery's 10 s or the
  5 s measured in V2: on its own, so it does not change with the duration.
  [measure, native, one run each] the first sound for an event, its curve
  included, took 1.9 to 2.1 s; a later one at 1000/s with 12 dB and 300
  cents, 0.7 to 1.2 s, for a 3 s sound. The curve is kept for the last
  eight events (`events._reference`, an LRU cache), so moving a copies
  slider never remakes it; moving an event knob does. (2026-12-30: the
  curve and `events._reference` are gone with the sparsity plots; the
  module is now `scatter_events`, and the cache that remains,
  `functools.lru_cache(maxsize=8)` on `_event`, keeps the last eight
  events themselves.)
- **What the plots average over.** The curve and the red dot are the mean
  of the band sparsity over the event's own bands, those where Gaussian
  noise filtered by the event comes within 10 dB of its strongest band
  [estimate: a threshold chosen to pick the chirp's 2 to 6 kHz; it gave
  6 of 28 bands for the chirp, 2 for the 1 kHz pip, 20 for the noise burst,
  and 16 for the impact]. Only bands under 0.45 times the sampling rate are
  plotted: the texture model runs at 20 kHz, and above the page's 8 kHz
  there is nothing to measure.
- **The impact's noise is always seed 0,** so New draw (a new seed) moves
  the copies without changing their shape, and the curve stays valid.
- Clear puts the rate back to a flat 10 per second, the tab's only
  drawing; the event and the sliders stay, as other tabs keep their
  settings.
- Tested in `tests/test_scatter_events.py` and `tests/js/scatter_events.test.mjs`, and in
  the page check (`tools/check_page.py`: a rate stroke, a slider, New draw,
  Clear, and the impact, each made and heard).

## Changes after the first build (Cho, 2026-10-14)

Cho tried the built tab and asked for changes; one choice was made on a
decision card (the plots), the rest were asked for directly.

- **The sparsity plots are replaced by the modulation spectrogram** (Cho
  chose "Replace both"). The wait Cho noticed was the sparsity-against-rate
  curve: [measure, native, one run] the sound itself took 0.01 s, the
  curve 1.7 to 2.2 s, made on the first sound of a visit and again on every
  event change; a later 3 s request took 0.22 s. Cho also found both plots
  hard to read. In their place: sonore's `ModulationSpectrogram`, with the
  gallery's settings, as the depth pooled over bands (rate by time, under
  the spectrogram) and the band by rate depth at one moment, which follows
  the playhead as on the gallery's page. [measure, native, one run each]
  render plus modulation spectrogram for a 3 s sound: 0.3 to 0.7 s across
  the four events at 100/s with a 600-cent spread. E7 above is superseded.
  (2026-12-30: the adversarial review's `docs/design/reviews/2026-12-30/scatter_events/speed.py`,
  one run each on sonore 0.11.0, gave 0.35 to 0.65 s for the same case.
  No script in `tools/` prints this number.)
- **Pitch spread goes up to 600 cents** (was 300; E4).
- **Pitch spread goes up to 1200 cents and events up to 500 ms** (were 600
  cents and 100 ms; Cho, 2026-10-15; E2, E4). Length is now on a log slider
  (10 to 500 ms). Every slider on the page also has a box to type its value in.
- **Each copy is made at its own pitch** (Cho, 2026-10-15). sonore's
  `event_train` resamples the event once for each distinct pitch shift (a
  windowed sinc, widened going up), and with a wide spread nearly every
  copy has its own, so 1000/s with 500 ms chirps and 1200 cents took 29.7 s
  for 2 s of sound. The tab now hands `event_train` a function of the pitch
  ratio that makes the copy with sonore's own functions: the frequencies
  times the ratio, the length divided by it, as the resampled copy would
  be; what would rise above Nyquist is left out, as the resampling filters
  it. [measure, native] 1.3 s for those 2 s; at 30 s, 63 s became 14 s for
  the noise burst and 62 s became 4.7 s for the chirp. Tonal copies match
  the resampled ones within 0.15 dB (tests/test_scatter_events.py); noise copies
  are scaled to the same power. Without a pitch spread the sound is
  unchanged.
  (2026-12-30: the 0.15 dB match is tested only for a 2 to 6 kHz chirp, a
  1 kHz pip, and a 300 Hz harmonic complex. Near the Nyquist frequency the
  two differ more, because sonore's resampling sinc rolls off above about
  0.42 fs while the tab keeps a tone or chirp up to fs/2. The adversarial
  review's `docs/design/reviews/2026-12-30/scatter_events/nyq.py` gave, for one copy against
  the unshifted event: 7400 Hz shifted up 100 cents, made 0.0 dB and
  resampled -3.9 dB; 7000 Hz up 300 cents (above Nyquist), made silent and
  resampled -12.5 dB. Its `power.py` gave 1.16 dB for a 1 kHz complex of 30
  harmonics at +500 cents. The tab also cuts harmonics and noise at
  0.45 fs but tones and chirps at fs/2, so the events do not share one
  ceiling. Issue #126.)
  *What came of it (2026-12-30, later):* #126. The ceiling is one constant,
  `CEILING` (0.45 fs). A noise band wholly above it is refused with a
  message naming the ceiling, instead of playing silence; the sliders keep
  their ranges, so files saved with 7500 Hz still open, and the From, To,
  and Cutoff tooltips say that settings above the ceiling sound the same.
  Tones and chirps still go up to fs/2, and the 0.15 dB match above still
  holds only for the cases named.
  (2026-12-30: at the default 2 s, the slowest case is the noise burst,
  not the chirp. At 1000/s, 500 ms, and 1200 cents, the review's `speed.py`
  gave 4.2 s natively for 2 s of noise bursts, against 1.2 s for the
  chirp, one run each, so about 5 to 7 s in the browser [estimate: by the
  factor of 1.3 to 1.7 in `../app.md`, M2]. For 30 s of noise bursts it
  gave 9.8 s made and 85.5 s resampled, against the 14 s and 63 s above.)
- **The tone pip is a pure tone or a harmonic complex** (F0 and 1 to 30
  harmonics, those above 0.45 times the sampling rate left out), since a
  single frequency alone said little (E2).
- **The noise burst is a band of noise,** its lowest and highest frequency
  set by two sliders (a 4th-order Butterworth bandpass, before the Hann
  window); by default 100 Hz to 7.5 kHz. (2026-12-30: the code caps the
  band's top at 0.45 fs, 7.2 kHz, so the default band is really 100 Hz to
  7.2 kHz; see E2's second line and issue #126.)
- **Regularity is explained on the page:** its slider is labeled
  "random" and "regular" at its ends, and its tooltip says the gaps vary
  by about 1/√k of their mean.

Saved drawings from before these changes open with the new knobs at their
defaults.

### One window for every modulation rate

Cho noticed that the pooled picture always took a U shape. With the
gallery's bank each rate's window is three cycles long, so the cells that
cannot be measured are the first and last 1.5/rate seconds. [measure, one
3 s chirp train] nothing below 1 Hz was valid, 4 Hz was valid from 0.38 to
2.62 s and 64 Hz from 0.04 to 2.96 s, which draws a U on the log rate axis.
Cho chose to try one window for every rate, as in an STFT. [measure, same
sound] a 1 s window gives rates 2 to 64 Hz
in 1 Hz steps, half a second gray at each end at every rate, and each event
blurred over about ±0.3 s; 0.5 s gives 4 to 64 Hz, 0.25 s gray and
±0.14 s. A 2 Hz floor is about the rate of a musical beat, and speech's
rhythm peaks near 5 Hz (Ding et al., 2017), so the tab uses 1 s; but the
page's sounds run from 0.05 to 30 s (2 s by default; 0.6 s until 2026-10-14), and a 1 s window
leaves a shorter sound all gray. So the window is a third of the sound, at
most 1 s, and at least two cycles of 64 Hz; the slowest rate holds two
cycles in it. [measure] 0.6 s: rates 10 to 64 Hz, valid from 0.1 to 0.5 s;
3 s: 2 to 64 Hz, valid from 0.5 to 2.5 s.

(2026-12-30: the rates lie on a grid of whole multiples of 1/window, so
the top rate is not always 64 Hz. The adversarial review's
`docs/design/reviews/2026-12-30/scatter_events/mod.py`, rerun on sonore 0.11.0, gave: 0.6 s,
rates 10 to 60 Hz, valid from 0.1 to 0.5 s; 2 s, the default, rates 3 to
63 Hz, valid from 0.34 to 1.66 s, so a third of the pooled picture is
gray; 0.1 s, one rate (60 Hz); 0.05 s, one rate (64 Hz). The page's hint,
"up to 64 times a second", is exact only when the window divides into
64 Hz evenly. `tests/test_scatter_events.py` checks only that the top rate
is between 60 and 64 Hz. The gallery-bank numbers in the first paragraph
of this section, 0.38 to 2.62 s at 4 Hz and 0.04 to 2.96 s at 64 Hz,
come from no kept script.)

Cho also found the pooled picture hard to compare with the spectrogram, as
it was narrower and its time axis did not line up. It now runs under the
spectrogram at its full width, on the same time axis, and the band by rate
picture stands in its own column beside the two.

Cho then asked for no gray strips at the pictures' edges. The axes now run
from the outer cells' edges, so there is no empty strip above 64 Hz or
below the slowest rate. The tab uses 16 bands instead of 24: the lowest
kept band, at 166 Hz, is 72 Hz wide, so no rate is faster than a band is
wide [measure: every measured window is valid in every band and rate, 0.6
and 3 s]. Near the ends, where the window runs off the sound, the band by
rate picture shows the nearest window that was measured.

## Event rate box, and the pooled picture's rate line (2027-01-01)

Cho could not find where to set the rate: the only way was to drag on the
rate track, and the only hint was the side panel's last line. Cho accepted
an **Event rate** box and slider at the top of Copies (project chat,
2027-01-01). It sets the whole track to one rate, from 1 to 1000 per
second, kept to three significant digits as a drawn rate is; the track can
be drawn over afterwards. Two choices the offer left open were made here:

- **While the drawn rate varies, the box is empty** (its placeholder reads
  "drawn") and the slider sits at the drawing's geometric mean over time
  (sampled at 200 moments), so it starts from the middle of what was drawn.
  Showing one number there would claim a rate the sound does not have.
- **"Rate back to 10/s" is removed:** typing 10 does the same, and Clear
  still makes the rate a flat 10 per second.

Cho also found the dashed drawn rate on the pooled modulation picture
unhelpful, since the rate track reaches 1000 per second and the picture
stops at 64 Hz, so the line is off the top for most rates. The line is
removed from the pooled picture (the coordinator's suggestion, not yet
confirmed by Cho at the time of writing). A second axis for it was not
used: the line means something only on the picture's own rate axis, where
a regular train's peak sits on it, and the rate track above already shows
the rate on the same time axis. The dashed line on the band by rate
picture, at the moment shown, stays: it is drawn only when the rate is
within that picture's axis.

Tested in `tests/js/scatter_events.test.mjs` (the slider's range and steps,
a typed rate, the box's empty state) and `tools/check_page.py` (a typed
rate is kept and heard). No sound changes.

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its sources,
and sonore 0.11.0, given only the document and what it cites; its scratch
scripts were in `docs/design/reviews/2026-12-30/scatter_events/`. This is still Claude
checking Claude and does not replace review by Cho. It confirmed, among
other things, the copies' power scaling, the 30 s chirp timings, the 3 s
window and its valid span, the band widths, the Ding et al. (2017)
citation, and the regularity tooltip.

Fixed in this document:

- Most [measure] numbers after V3 come from no kept script: the dated note
  under "How the claims are verified" says which, which are pinned by
  tests, and that the blur widths are not defined.
- V1 and V2 time a pipeline the tab no longer runs and did not reproduce
  (0.52 to 0.96 s, 3.76 to 7.70 s): the dated note after V1 marks them
  superseded, and the note after the modulation timing gives the review's
  0.35 to 0.65 s for the current pipeline.
- The slowest case at the default 2 s is the noise burst (4.2 s natively):
  dated note under "Each copy is made at its own pitch".
- Short sounds' rate ranges (60 Hz, not 64, at 0.6 s; the default 2 s case;
  one rate under 0.2 s): dated paragraph at the end of "One window for
  every modulation rate".
- V3's "900 to 1000 Hz" is 900 to 1020 Hz: dated note under V3.

Filed as issues:

- The 0.15 dB match holds only away from the Nyquist frequency, and the
  events do not share one ceiling: #126 (copies near Nyquist), with a dated
  note at the claim.
- The impact's cutoff above 7.2 kHz and the noise band's top above 7.2 kHz
  do nothing, and a noise band wholly above 7.2 kHz is silent: #126, with
  E2's second line and a note at the noise burst's default.

The heading of V1 was reworded on 2026-12-30 to say what it measures; it
read "Every setting renders fast enough to follow the sliders".

Not taken up: none.

## References

- Ding, N., Patel, A. D., Chen, L., Butler, H., Luo, C., & Poeppel, D.
  (2017). Temporal modulations in speech and music. *Neuroscience &
  Biobehavioral Reviews*, 81, 181–187.
  [doi:10.1016/j.neubiorev.2017.02.011](https://doi.org/10.1016/j.neubiorev.2017.02.011)

- McDermott, J. H., & Simoncelli, E. P. (2011). Sound texture perception
  via statistics of the auditory periphery: evidence from sound synthesis.
  *Neuron*, 71(5), 926–940.
  [doi:10.1016/j.neuron.2011.06.032](https://doi.org/10.1016/j.neuron.2011.06.032)
- sonore: `docs/design/sources/event-texture.md` (the measured statistics)
  and `docs/design/sources/event-train-speed.md` (the speed).
