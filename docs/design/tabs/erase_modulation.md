# The Edit modulation tab

The fifth and last tab of the app proposed in `../app.md` ("Edit a
modulation spectrum" in its table; the page labels it **Edit
modulation**): take a sound, show its modulation spectrum, paint a gain on
it, and hear the sound with that modulation removed. It reuses the
**Paint** primitive (`draw_spectrogram.md`) on the Modulation tab's plane
(`draw_modulation.md`). Its internal tab id was `edit` (now `erase_modulation`, since 2026-10-20).

On 2026-10-06 Cho renamed the tab "Erase modulation" on the page; this document
keeps its first name, "Edit modulation".

Status: decided (2026-10-06): Cho accepted E1–E9 as recommended, and the
tab is built (PR #33). E1 decides how a recording gets into the page for
both this tab and Filter recording (`erase_spectrogram.md`, built after it in PR #36).

Open issues: none. (#132 was fixed and #133 answered and built 2026-12-30.)

This project is AI-assisted: the document and `tools/measure_erase_modulation.py` were
drafted by Claude (Claude Code), for Cho to review.

## In short

The Draw modulation tab builds a sound from a modulation spectrum alone.
This tab goes the other way: it starts from a sound (a synthetic syllable
train, the Draw speech tab's sound, or a recording), shows its modulation
spectrum, and lets a person erase parts of it to hear what the sound
depends on, for example every rate above 4 Hz, or the downward sweeps.

What was built (PR #33, 2026-10-06): the source's modulation spectrum on
the Draw modulation tab's plane, a cut-only brush, and three presets that
paint a gain from 0 to −60 dB on a 193 × 48 grid, and synthesis with
sonore's `ModulationSpectrum.with_gain` and `to_sound` on the source's own
fine structure (or on tones or noise), with 0 to 20 iterations (default 5).
The result's measured modulation spectrum and spectrogram are drawn below
the plane, and a note says how much sonore clipped. The measurements
below show that on the source's own fine structure an erasure needs
iterations to take effect (11.6 dB less power at 6–40 Hz after 5
iterations, 2.5 dB without), and that boosting barely works.

## Terms

- **Modulation spectrum:** how much a sound's envelope changes at each
  temporal rate and spectral density, from sonore's
  `ModulationSpectrum.octave`.
- **Rate:** how fast the envelope changes in time, in Hz. On this plane
  the sign gives the direction of a sweep: positive rates sweep down in
  frequency, negative rates sweep up.
- **Density:** how fine the envelope's pattern is across frequency, in
  cycles per octave (cyc/oct). Density 0 is a change of the whole
  spectrum at once.
- **Fine structure:** the fast oscillation inside each frequency band, as
  opposed to the band's slow envelope. Here it is what carries the edited
  envelopes.
- **Carrier:** the sound whose fine structure carries the envelopes: the
  source itself, log-spaced tones, or noise.
- **Modulation phase:** the timing of each envelope component. The source
  carrier keeps the source's; tones and noise draw a new one at random
  (see the 2026-12-30 note under E5).
- **Iteration:** one more analysis and synthesis that brings the sound's
  own envelopes closer to the edited spectrum, in the manner of
  Griffin–Lim phase retrieval.
- **Clipping:** an edit can call for envelope values below zero; sonore
  sets them to zero and warns with the fraction of values it changed.
- **Syllable train:** a Klatt-synthesized sequence of syllables made by
  the app, at 4.5 syllables per second, used as the tab's own source.
- **Pyodide:** Python compiled to run in the browser, where the tab's
  Python half runs.

## Why

The Modulation tab builds a sound from modulation alone. This tab goes the
other way: it starts from a sound people know and takes modulation out.
With every rate above 4 Hz removed, speech is expected to blur into a murmur
that keeps its syllable rhythm, and with the downward sweeps removed
its formant transitions should change. The tab lets a reader hear which parts of
a modulation spectrum a sound depends on.

(2026-12-30: the murmur, the syllable rhythm, and the change in formant
transitions above are [untested]: no listen is recorded. The syllable
rhythm is measurably kept only on the source carrier. On tones, as the tab
makes them, "keep below 4 Hz" leaves a broadband envelope that correlates
−0.035 with the source's, against 0.726 when the tones keep the source's
modulation phase (the 2026-12-30 review's scratch script `checks.py`, in `docs/design/reviews/2026-12-30/erase_modulation/`, on a 2 s syllable
train; issue #133).)

## How the claims are verified

As in the other tab documents, every number is tagged **[measure]**
(printed by `tools/measure_erase_modulation.py`, which runs sonore 0.5.0 natively at
16 kHz, 100–6400 Hz, on a 4-core Linux cloud container, so it is not an
independent check), **[read]** (read from sonore's source, file named), or
**[estimate]** (basis given).

(2026-12-30: the tab now pins sonore 0.11 (`sonore>=0.11,<0.12`). The
2026-12-30 review reran `tools/measure_erase_modulation.py` on sonore
0.11.0. E-M2, the source rows of E-M3, the source values of E-M4, and all
of E-M5 came out the same. Four numbers moved: tones at 0 iterations
11.8 dB (was 11.3), tones at 5 iterations 12.4 dB (was 12.1), noise
2.3 dB (was 2.2), and sweeps removed on tones −11.6 dB (was −10.7). The
E-M1 timings could not be rechecked because the machine was loaded.)

There is no recording in the repository, so the measurements use a Klatt
"syllable train" made with the Speech tab's own Python. It has 4.5
syllables per second, formants moving from syllable to syllable, and F0
falling from 130 to 90 Hz (over its first 2 s and then held, since 2026-12-30, #135). A real sentence will differ in the numbers,
but probably not in which way they point [estimate].

## What sonore provides

All in `sonore/views/modulation.py` [read]:

- `ModulationSpectrum.octave(sound, bands_per_octave=12, f_lo, f_hi)`: the
  analysis, on the same grid as the Modulation tab's blobs.
- `.with_gain(g)`: every cell's amplitude times `g(rate, density)`. The
  gain is averaged over each `(rate, density)`, `(-rate, -density)` pair,
  since a real envelope's spectrum is the same at both.
- `.to_sound(carrier=sound, iterations=n)`: on the sound's own fine
  structure and modulation phase. Without an edit this rebuilds the sound,
  so an edit keeps the sound's timing wherever the gain is 1. `iterations`
  searches for a sound whose own envelopes come closer to the edited
  spectrum (Griffin–Lim style), each costing one analysis and one
  synthesis. `carrier="tones"` or `"noise"` replaces the fine structure.
  (2026-12-30: it replaces the modulation phase too. sonore 0.11.0's
  `to_sound` docstring says that with `"tone"`, or a Sound and `rng`, the
  phase "is drawn at random from `rng`", and the tab passes `rng=seed`
  (`erase_modulation.steps`). So on tones and noise the source's timing
  is not kept; issue #133.)
  (2026-12-30, later: Cho chose that tones keep the source's timing
  (#133). On tones the tab now takes the edited envelopes with the
  source's modulation phase (`to_envelopes(carrier=source)`) and puts
  them on tones; noise still draws its phase at random.)
- When an edit would need envelopes below zero, sonore clips them and
  warns, naming the fraction clipped.

## Measurements

**E-M1. Native times of analysis and synthesis on each carrier.** [measure] Warm median of three:

| Case | 1 s | 3 s | 10 s |
|---|---|---|---|
| analysis (`octave`) | 0.27 s | 0.49 s | 1.19 s |
| gain, on the source, 0 iterations | 0.90 s | 1.74 s | 4.75 s |
| gain, on the source, 5 iterations | 4.16 s | 7.22 s | 19.1 s |
| gain, on tones, 0 iterations | 0.34 s | 0.75 s | 2.49 s |
| gain, on noise, 0 iterations | 0.65 s | 1.32 s | 3.31 s |

By the Pyodide factor of 1.3–1.7 (`../app.md`, M2) [estimate], 5
iterations take about 5–7 s at 1 s and 25–32 s at 10 s in the browser.

(2026-12-30: the tab's own advisory (`app/erase_modulation/tab.js`, lines
72–73) says a 10 s sound with 5 iterations takes "about a minute" in the
browser and a 30 s one "about 3 minutes", twice this estimate at 10 s.
Neither figure was measured in Pyodide, and E-M1 stops at 10 s although
recordings may be 30 s long (E1). Both are estimates until the tab is
timed on an idle machine and in the browser.)

**E-M2. The unedited sound rebuilt on its own fine structure.** [measure] At 3 s,
the unedited spectrum on the source's own fine structure correlates 0.982
with the source (the error is 14.4 dB below it).

**E-M3. How much an edit removes on each carrier, with and without iterations.**
[measure] Removing every rate above 4 Hz (3 s), how much less power the
result has at 6–40 Hz and 0–4 cyc/oct than the source:

| Carrier | 0 iterations | 5 iterations | 20 iterations |
|---|---|---|---|
| the source | 2.5 dB | 11.6 dB | 14.7 dB |
| tones | 11.3 dB | 12.1 dB | |
| noise | 2.2 dB | | |

sonore's docstring reports the same pattern on a real sentence: about
15 dB on tones, 3–5 dB on the sentence's own fine structure, 16.5 dB
after 20 iterations [read].

(2026-12-30: sonore 0.11.0's `to_sound` docstring, in
`src/sonore/views/modulation.py`, now says that removing every rate above
4 Hz from a sentence "leaves 12.6-14.4 dB less power at 6-40 Hz on tones
(two talkers, five random modulation phases each), but only 2.5-4.2 dB
less on a noise's or the sentence's own fine structure"; its source is
sonore's `tools/check_modulation_carriers.py`. The 16.5 dB after 20
iterations still matches.)

(2026-12-30: the gains measured in E-M3 and E-M4 are idealized: the script
cuts with `abs(r) <= 4` and `r * d <= 0`, while the tab reads its byte mask
bilinearly in dB, so at exactly 4 Hz the tab's gain is 0.032, not 1
(gains 1.0, 0.0316, and 0.0 at 3.667, 4.0, and 4.333 Hz, from
the 2026-12-30 review's scratch script `checks.py`, in `docs/design/reviews/2026-12-30/erase_modulation/`). With the tab's own mask the
first synthesis clips 14.0% of envelope values, against 15.8% for the hard
gain. Reads beyond 64 Hz hold the edge column (the `gain` docstring: "the
axes hold their ends beyond the plane"), so a stroke on the 64 Hz edge
also cuts rates from 64 Hz up to the analysis's top rate, which the plane
does not show.)

**E-M4. A sweep direction can be removed.** [measure] Downward minus
upward sweep power at 2–16 Hz and 0.5–4 cyc/oct is +1.4 dB in the source.
After removing downward sweeps it is −4.2 dB on the source with 0
iterations, −14.5 dB with 5, and −10.7 dB on tones.

**E-M5. Boosting and cutting a band of rates.** [measure] A gain of ×2
(+6 dB) at 2–8 Hz gives +1.4 dB there, and ×4 (+12 dB) gives +2.0 dB, with
36% and 46% of envelope values clipped. Cutting the static ripple
(|rate| < 1 Hz, density above 0.5) lowers it by 5.5 dB. Every hard-edged
edit above was clipped by sonore by 15–31%, so the tab shows sonore's warning (E9).

## Proposed design

### Interface (sketch)

```
 Speech │ Spectrogram │ Filter recording │ Modulation │ Edit modulation   ▶ ■ ⤓ ⟲
 (2026-12-30: the tabs are now labeled Draw speech, Draw spectrogram,
  Erase spectrogram, Draw modulation, and Erase modulation, among others)
 Paint out parts of a sound's modulation spectrum and hear what is left.
┌───────────────────────────────────────────────────────┬────────────────┐
│ 6 ┤ source's modulation spectrum, magma              │ Source         │
│   │  ░░ painted cut: darkened, with an outline        │  syllables ▾   │
│ 0 ┤          ░░░░░░░░░       ┊┊       ░░░░░░░░░       │  Open file…    │
│   └──┬─────┬─────┬─────┬───┊0┊──┬─────┬─────┬─────┬── │ Brush          │
│    −64   −16    −4    −1   ┊ ┊  1     4    16    64 Hz│  size, softness│
├───────────────────────────────────────────────────────┤  cut −60 dB    │
│ what came out: the result's modulation spectrum       │  paint / erase │
├───────────────────────────────────────────────────────┤ Presets        │
│ the result's spectrogram (log frequency)              │  keep < [4] Hz │
├───────────────────────────────────────────────────────┤  no ↓ sweeps   │
│ result: waveform                                      │  no ↑ sweeps   │
└───────────────────────────────────────────────────────┴ Sound ─────────┘
                                                          carrier source ▾
                                                          iterations 5
```

- The plane is the Modulation tab's: signed log rate from 1 to 64 Hz on
  each side and density from 0 to 6 cyc/oct. It also has a narrow center
  strip for |rate| < 1 Hz, the static spectral shape, which can be edited
  too (E-M5).
- The painted gain is a Paint grid over that plane. It is shown by
  darkening the source's spectrum where it cuts, with an outline, so the
  source stays readable.
- Below the plane: what came out, the result's measured modulation
  spectrum, and the result's spectrogram on a log-frequency axis, as on
  the Modulation tab.

### Data model

A section in the version-2 page document:

```json
"erase_modulation": {
  "erase_modulation": 1, "source": "syllables", "carrier": "source", "iterations": 5,
  "seed": 1, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
  "columns": 193, "rows": 48, "floor_db": -60, "levels": "<base64 of deflated bytes>"
}
```

- **Columns:** 16 per octave on each side of the rate axis (96 per side)
  plus the center strip.
- **Rows:** 0 to 6 cyc/oct in steps of 0.125.
- **Cells:** one byte each, in dB of cut, as on the Spectrogram tab.
- **Reading the grid:** Python reads it bilinearly in dB at each analysis
  cell's (rate, density) and passes it to `with_gain`.
- **Link size:** a "keep below 4 Hz" mask is 88 characters of link, and
  six soft strokes are about 760 [measure: one-off, deflated as the
  Spectrogram tab does].
- **Recordings:** a recording itself never goes in a link (E1).

### Python side

`src/sonore_sketch/erase_modulation.py` with `synthesize(state)` (the recording comes
in the state, as `state["recording"]`),
registered in `page.TABS` and the worker's file list. It:

- makes or takes the source;
- analyzes it with `octave`;
- applies the gain with `with_gain`;
- synthesizes with `to_sound`;
- passes sonore's clipping warning back with the result, so the page can
  show it.

For the tab's own source (E1), it builds the syllable train with
`tracks.py`.

## Decisions

**E1. The source.**
(a) a Klatt syllable train made by the app, at the page's duration;
(b) the Speech tab's current sound;
(c) a recording opened from a file (and from the microphone later).
*Recommended:* all three, with (a) as the default. The Speech tab's
default is a single 0.6 s word, which has little modulation to edit, so
(a) makes the first Play worth hearing. It also needs no license and
follows the page's duration, so no other tab is stretched.

For recordings, this takes the parked Filter recording design's
recommendations, so the two tabs share them:
- open a file now, with the microphone in a later PR (F1);
- a recording is kept in memory and in saved files, never in links (F3);
- a recording sets the page's duration to its length, up to 30 s (F6; 10 s until 2026-10-14, app.md D10).

*What came of it (2026-10-06):* built as recommended, with the syllable
train as the default (`erase_modulation.py`, `app/sources.js`). A
recording is kept on the page document as 16-bit samples in base64 and
goes in saved files, never in links; it is opened from the tab's Source
box. The microphone came on 2026-10-29 (the Record button in
`app/sources.js`, `app/recorder.js`). Checked by
`test_the_speech_source_is_the_speech_tabs_sound`,
`test_a_recording_is_cut_or_padded_to_the_duration_and_resampled` and
`test_a_link_without_the_recording_says_to_open_it_again`
(`tests/test_erase_modulation.py`), the JS test "a recording sets the
duration and the source, goes in saved files and never in links"
(`tests/js/erase_modulation.test.mjs`), and `tools/check_page.py`.

**E2. The plane.**
*Recommended:* the Modulation tab's axes (signed log rate 1–64 Hz, density
0–6 cyc/oct), plus a center strip for |rate| < 1 Hz. Edits made on
Modulation and here then read the same way.

*What came of it (2026-10-06):* built as recommended. Checked by
`test_the_grid_is_the_designs` and the JS test "the grid's columns are the
Python half's"; the 2026-12-30 review confirmed that the Python and JS
grids match and that the bilinear read stays on its own side of the center
column.

**E3. Cut only, or cut and boost.**
(a) cut only, 0 to −60 dB, the floor meaning "removed";
(b) also boost, up to +12 dB.
*Recommended:* (a). E-M5: +12 dB painted gives +2 dB heard, with nearly
half the envelope values clipped, so a boost brush would not do what it
shows.

*What came of it (2026-10-06):* built as (a): the brush's Depth runs from
−60 to −1 dB (`app/erase_modulation/tab.js`), and there is no boost.
`test_a_partial_cut_is_an_amplitude_gain` checks that a partial cut is an
amplitude gain.

**E4. The mask grid.**
*Recommended:* 193 × 48 cells, as in the data model, stored as the
Spectrogram tab's grid is (P1, P6). A painted mask does not depend on the
source or the duration, so it can be kept while the source changes.

*What came of it (2026-10-06):* built as recommended: 193 × 48 one-byte
cells, deflated, and in base64 in the `levels` field, separate from
`source`. `test_the_grid_is_the_designs` and
`test_the_gain_reads_the_mask_with_its_mirror_image` check it; the
"keep below 4 Hz" mask is 88 characters (`EXAMPLE_LEVELS`, confirmed in
the 2026-12-30 review).

**E5. Carrier and iterations.**
*Recommended:* the source's own fine structure (default), tones, or noise,
and iterations from 0 to 20, default 5. E-M3 shows 5 iterations are what
make an edit audible on the source (11.6 dB vs 2.5 dB without). They cost
time (E-M1), so long sounds play on Play, with a "working" note and a
Stop that gives up by restarting the worker (as in `draw_modulation.md`, B4).

*What came of it (2026-10-06):* built with the three carriers and 0–20
iterations, default 5 (`CARRIERS` and `MAX_ITERATIONS` in
`erase_modulation.py`). Different from the recommendation: the worker does
not restart. Python runs one step at a time (the analysis, the first
synthesis, then each iteration), and a newer request stops the older one
at its next step (`app/worker.js`). Since 2026-10-14 the page names the
step it is on and warns that the tab is slow. Checked by
`test_doing_nothing_gives_the_source_back`,
`test_keeping_slow_rates_removes_the_fast_ones` and
`test_other_carriers_are_seeded`.

*What came of it (2026-12-30):* two corrections from the review. First,
"audible" above should read "measurable": E-M3 measures power at
6–40 Hz, and no listen is recorded [untested]. Second, tones and noise
draw a new modulation phase, so they lose the source's timing as well as
its fine structure (envelope correlation with the source 0.518 for tones
and 0.464 for noise with no edit, against 0.997 on the source). Tones that
keep the source's own phase (`to_envelopes(carrier=src).to_sound(carrier="tone")`)
correlate 0.934 with no edit, and after "keep below 4 Hz" remove 13.3 dB
with 0 iterations, more than the default source carrier with 5 (11.6 dB),
at about a third of the cost by E-M1 (the 2026-12-30 review's scratch script `checks.py`, in `docs/design/reviews/2026-12-30/erase_modulation/`,
2 s syllable train). That option was not considered here; issue #133.
*What came of it (2026-12-30, later):* Cho chose that the tones carrier
keep the source's timing ("all as recommended", #133), and it is built.
With nothing erased on the 2 s syllable train, the result's envelopes
correlate with the source's 0.906 at 0 iterations and 0.915 at 5, where
the random phase gave 0.358 and 0.369; the source carrier gives 0.978 and
noise 0.366 (`tools/measure_tones_timing.py`, a 1/4-octave filterbank of
its own, so its figures differ from the review's). Noise keeps a random
phase, as before.

**E6. Tools.**
*Recommended:*
- the Spectrogram tab's brush (size, softness, cut level, paint and
  erase);
- three presets: "keep rates below N Hz" (N in a field, default 4),
  "remove downward sweeps", and "remove upward sweeps";
- Clear.

The presets are the edits measured in E-M3 and E-M4;
the brush handles anything else. A preset replaces the
mask, and Undo brings the old one back.

*What came of it (2026-10-06):* built as recommended: the brush (Size,
Softness, Depth; a left drag paints, a right drag erases), "Keep below
N Hz" (N from 1 to 64, default 4), "No ↓ sweeps", "No ↑ sweeps", Clear, and
Undo. Checked by the JS tests "the starting mask and the presets are the
Python half's" and "a downward-sweep cut is the right side above density
0", and by `tools/check_page.py`. The 2026-12-30 review confirmed that a
downward glide train puts 18.3 dB more power at positive rates, so the
side that "No ↓ sweeps" cuts is the right one
(the 2026-12-30 review's scratch script `sweep.py`, in `docs/design/reviews/2026-12-30/erase_modulation/`).

**E7. Pictures.**
*Recommended:*
- the source's modulation spectrum on the plane;
- below it, the result's measured modulation spectrum and its
  log-frequency spectrogram.

Measuring the result costs one analysis (0.3–1.2 s natively, E-M1) after
each sound is made. The picture shows when an edit came out weaker than
painted, as E-M3 measured.

*What came of it (2026-10-06):* built as recommended: the result's
measured modulation spectrum, its spectrogram, and its waveform are drawn
below the plane. `test_the_page_result_holds_the_source_and_result_spectra_and_the_clipping`
checks the result, and `tools/check_page.py` checks that both planes are
drawn (more than 100 colors each).

**E8. Starting state.**
(a) no edit, so Play gives the source back;
(b) the "keep rates below 4 Hz" preset.
*Recommended:* (b), with Clear one click away. The first Play then
demonstrates the tab, as every other tab's starting drawing does.

*What came of it (2026-10-06):* built as (b): the tab starts on the
syllable train with the "keep below 4 Hz" mask (`EXAMPLE_LEVELS`), which
`tools/check_page.py` checks.

**E9. Clipping.**
*Recommended:* when sonore clips envelopes, say so in a note under the
plane ("12% of the envelopes were clipped: the result differs from what is
painted") and in the log, not as an error. A soft brush edge clips less
[estimate: clipping comes from sharp gain edges].

*What came of it (2026-10-06):* built as recommended: a note under the
plane gives the percentage and adds "A softer brush edge clips less", and
the log repeats it (`app/erase_modulation/tab.js`). Checked by
`test_the_clipping_warning_is_read_and_others_pass_on` and by
`tools/check_page.py`. That a softer edge clips less is still an
estimate.

*What came of it (2026-12-30):* the note reports the first synthesis
only. sonore's `iterate` clips without a warning, so `clipped_fraction`
sees only the 0-iteration pass. On the tab's starting state (3 s, source
carrier) the first synthesis clips 14% and iterations 1–5 clip 19.0%,
20.9%, 21.7%, 22.0%, and 22.1%, so the page shows 14% for a sound whose
envelopes were 22% clipped (the 2026-12-30 review's scratch script `clip_iter.py`, in `docs/design/reviews/2026-12-30/erase_modulation/`).
Issue #132.
*What came of it (2026-12-30, later):* #132. The note keeps the first
synthesis's figure and now says so, adding that the iterations clip
quietly and can clip more. Reporting the last pass instead was tried and
dropped: with nothing erased, one iteration rebuilds 10.9% of the
envelope values below zero, 3.0% below −0.1% of the peak and none below
−1% (2 s, the syllable train; `tools/measure_unedited_clipping.py`), so
the note would have shown clipping where nothing was erased.

## Order of work

After the decisions, each a PR for Cho:

1. Sources in the shell: the syllable train, the Speech tab's sound, and
   opening an audio file (decoded by the browser, kept in memory, and in
   saved files). The Filter recording tab will use these too.
2. The Edit modulation tab: the plane with the source's spectrum, the Paint
   mask, presets, `edit.py` and its tests, playback, and the page check.
   (2026-12-30: the module is `erase_modulation.py`.)
3. The measured result spectrum below the plane, and the clipping note.

All three steps were built in one PR (2026-10-06), since a source has
nothing to show it until the tab does and the measured result is small. As built: the recording is kept on the page
document as 16-bit samples in base64 (`recording`), and opened from the
tab's Source box rather than the shell's Open button, which stays for
saved drawings.

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its sources,
and sonore 0.11.0, given only the document and what it cites. This is
still Claude checking Claude, and it does not replace review by Cho.

Fixed in this document:
- The browser times in E-M1 contradict the tab's advisory and stop at
  10 s: a dated note under E-M1 states the contradiction and labels both
  as estimates; timing on an idle machine and in Pyodide is still to do.
- The [read] quotation of sonore's docstring in E-M3 is out of date: a
  dated note under E-M3 quotes the 0.11.0 docstring and its source script.
- The measurements are labeled sonore 0.5.0 and four numbers moved on
  0.11.0: a dated note under "How the claims are verified" gives the
  current pin and the four new numbers.
- Listening claims in "Why" and "audible" in E5 have no listener: "Why"
  and E5 now carry dated notes marking them [untested] and saying
  "measurable".
- The measured gains are idealized and the 64 Hz edge hold is unstated: a
  dated note under E-M3 says so, with the tab's gains at 4 Hz.
- `edit.py` and the old tab names: dated notes in "Order of work" and the
  interface sketch.

Filed as issues:
- Tones and noise draw a new modulation phase, so they lose the source's
  timing, and tones with the source's phase were not measured: #133 (notes
  under "What sonore provides", "Why", and E5).
- The clipping note reports the first synthesis only, while iterations
  clip more (14% shown, 22% after 5 iterations): #132 (note under E9).

The headings of E-M1, E-M2, E-M3, and E-M5 were reworded on 2026-12-30 to
say what each measures; they read "Speed: the sound's own fine structure
is slower than tones, and iterations multiply it", "Doing nothing gives
the sound back, closely", "On the source, an edit needs iterations to be
heard fully", and "Boosting barely works; cutting does".

Not taken up: none.

## References

- sonore: `src/sonore/views/modulation.py` (`octave`, `with_gain`,
  `to_sound`), and its design note
  `docs/design/views/modulation-targets.md` (C6, C7).
- `../app.md` ("Candidate tabs", "Drawing primitives", M1).
- `draw_spectrogram.md` (the Paint primitive), `draw_modulation.md` (the plane),
  `erase_spectrogram.md` on PR #14 (recordings: F1, F3, F6).
