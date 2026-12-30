# The Painted tab, and the Paint primitive

The second tab of the app proposed in `../app.md`: paint level on a time ×
log-frequency plane with a brush, and hear a sound whose spectrotemporal
envelope is the painting. The brush, grid, and canvas it is built on are the
**Paint** primitive (`../app.md`, "Drawing primitives"), which the Mask and
Edit tabs will reuse; this document designs both, and leaves what is
particular to Mask and Edit to their own documents.

On 2026-10-06 Cho renamed the tab "Paint spectrogram" on the page, and on
2026-10-13 "Draw spectrogram", so that every tab that adds is "Draw"; this document
keeps its earlier names. (2026-12-30: in prose it does, "Painted" and
"Tracks"; its data model and Python-side section were later rewritten with
the ids used since 2026-10-20, `draw_spectrogram` and `draw_speech`.)

Status: decided (2026-10-05). Cho accepted every recommendation except
P3's frequency range, which goes down to 100 Hz; the numbers below are
measured at that range. Built: step 1 of the order of work below, then steps 2
and 3 together, so the tab arrived audible.

Open issues: none. (#134 was fixed and #142 answered 2026-12-30: a link carries only the tab shown, app.md D8.)

This project is AI-assisted: the document and `tools/measure_paint_grid.py`
were drafted by Claude (Claude Code), for Cho to review.

## In short

People read spectrograms, but there was no way in the app to draw one and
hear it. This tab lets a user paint level with a brush on a plane of time
against log frequency and hear a sound whose spectrotemporal envelope is the
painting. The brush, grid, and canvas under it (the Paint primitive) were
meant to be shared with later painting tabs.

What was built: a grid of 72 rows (12 per octave, 100–6400 Hz) by 256
columns that stretches with the duration, each cell one byte of level in
whole dB down to a 60 dB floor that means silence. The page stores the grid
itself (deflated, then base64) in its saved files and links. Python reads
the grid between cell centers bilinearly, as an amplitude, and hands it to
sonore's `ripple_sound` on one of three carriers: tones, harmonics of F0
(the default, at 50 Hz), or noise. The tab starts from "sonore" written by
hand on the harmonic carrier. Code: `src/sonore_sketch/draw_spectrogram.py`
and `app/draw_spectrogram/`; tests: `tests/test_draw_spectrogram.py`,
`tests/js/draw_spectrogram.test.mjs`, and the Draw spectrogram part of
`tools/check_page.py`.

## Terms

- **Spectrotemporal envelope**: how loud each frequency is at each moment,
  the thing a spectrogram pictures.
- **Log frequency, octave**: frequency on a scale where each doubling is the
  same distance; one octave is a doubling (100 to 200 Hz).
- **Cell, row, column**: one square of the painted grid; a row is a band of
  1/12 octave (a semitone), a column is 1/256 of the duration.
- **dB (decibel)**: a level relative to the loudest, 20·log10 of an
  amplitude ratio; −20 dB is a tenth of the amplitude.
- **Floor**: the lowest painted level, −60 dB; a cell at the floor is
  silent.
- **Carrier**: the sound the painting shapes: log-spaced tones (20 per
  octave), harmonics (multiples) of a fundamental F0 in Hz, or noise.
- **F0**: the fundamental frequency of the harmonic carrier, in Hz.
- **Bilinear interpolation**: reading between four neighboring cells by
  weighting each by its nearness, in time and in frequency.
- **Deflate, base64**: a lossless compression (the zlib format), and a way
  of writing bytes as text characters (4 characters per 3 bytes) so they
  fit in a link.
- **Cold, warm**: the first call of a function in a fresh process, and later
  calls once its code and caches are loaded.
- **Pyodide**: Python compiled to run in the browser; the page runs sonore
  under it.
- **Nyquist**: half the sampling rate (8 kHz at 16 kHz); no frequency above
  it can be represented.

## Why

Tracks lets you draw the parameters of a voice. Painted is one step up in
abstraction (`../app.md`, D7): you draw the spectrogram itself, the picture
people already read, and hear it. It is the most direct way to ask "what
does this shape sound like?": a glide, a gap in a band, a chord of noise
bands, a formant transition without a voice behind it.

## How the claims are verified

As in `draw_speech.md`, every number is tagged **[measure]** (printed by
`tools/measure_paint_grid.py`, which runs sonore 0.5.0 natively at 16 kHz on
a 4-core Linux cloud container, so it is not an independent check),
**[read]** (read from sonore's source, file named), or **[estimate]** (basis
given).

(2026-12-30: the pin is now `sonore>=0.11,<0.12` (`pyproject.toml`). At
sonore 0.11.0, `python tools/measure_paint_grid.py` reproduces P-M2 and
P-M3 exactly; P-M1's times are from sonore 0.5.0 and no longer reproduce, as
the note under P-M1 says.)

## What sonore provides

`so.ripple_sound(pattern, duration, fs, f_lo=250, f_hi=8000,
carrier="tones", ...)` already does the synthesis [read:
`sonore/sources/ripples.py`]:

- `pattern` may be any function `f(t, x)` of time [s] and octaves above
  `f_lo`, returning a non-negative envelope; a painted grid read between its
  cells is such a function. Nothing upstream is needed.
- The envelope multiplies each carrier component linearly (an amplitude, not
  dB), and the result is normalized to RMS 1, so only the painting's
  relative levels matter.
- Carriers: `"tones"` (log-spaced tones, 20 per octave by default),
  `"harmonic"` (harmonics of `f0`, so it sounds pitched), `"noise"`,
  `"low-noise"`, or a recording.
- `f_hi` must be below Nyquist, and a painting that is silent everywhere
  raises `ValueError("cannot normalize silence")` [measure: called with an
  all-zero pattern]. The tab must say "nothing painted yet" rather than
  show that as an error.
  (2026-12-30: a painting that is not blank can still come out silent. On
  the harmonic carrier sonore makes sound only at multiples of F0, so a
  stroke between two harmonics and far from both gives nothing, and
  `synthesize` and the page's `blocked()`, which check only the grid, pass
  sonore's "cannot normalize silence" through as an error. Shown with one
  row painted at 0 dB (row 3, about 124 Hz, columns 100–139) at F0 50 Hz
  and 100 Hz by the 2026-12-30 review's `silent_harm.py`; filed as #134.)
  (2026-12-30, later: fixed in #134; a painting that gives silence is
  refused with "nothing painted near a harmonic of F0".)

## Measurements

**P-M1. Synthesis times, natively, up to 10 s.** [measure] A 72 × 256 grid with a dozen soft strokes,
16 kHz, 100–6400 Hz, first call (cold) and median of the next three (warm):

| Carrier | 1 s cold | 1 s warm | 3 s cold | 3 s warm | 10 s cold | 10 s warm |
|---|---|---|---|---|---|---|
| tones | 0.114 s | 0.069 s | 0.415 s | 0.210 s | 2.184 s | 1.003 s |
| harmonic | 0.038 s | 0.030 s | 0.152 s | 0.111 s | 0.966 s | 0.624 s |
| noise | 0.103 s | 0.094 s | 0.796 s | 0.423 s | 3.974 s | 2.481 s |

By the factor of 1.3–1.7 between native and Pyodide (`../app.md`, M2)
[estimate], 10 s on noise would take about 5–7 s in the browser, cold. D10's rule
already covers this: below about 3 s of sound, play when a stroke ends;
above it, play on Play with a progress note. Cho's local Pyodide run can
replace the estimate.

(2026-12-30: the table was measured at sonore 0.5.0 and stops at 10 s, but
the app's limit is now 30 s (`MAX_DURATION = 30.0` in
`draw_spectrogram.py`; app.md, D10, 2026-10-14). Rerun at sonore 0.11.0 on
the same machine type by the review, `tools/measure_paint_grid.py` gives
10 s cold as 0.865 s on tones, 0.496 s on harmonic, and 1.664 s on noise,
against 2.184, 0.966, and 3.974 s above; the machine is shared, so these are
one run each. One native run at 30 s on the script's typical painting took
5.1 s on tones, 2.3 s on harmonic, and 8.0 s on noise (review, 2026-12-30);
by the 1.3–1.7 factor, noise at 30 s would take about 10–14 s in the
browser [estimate]. The only browser measurement is app.md D10's, on the
harmonic example alone with Pyodide 314.0.7 and sonore 0.7.0: 1.4 s at 10 s
and 4.8 s at 30 s. Tones and noise from 10 to 30 s in the browser are not
measured.)

**P-M2. The level of a painted hole in the result.** [measure] A flat field at
0 dB with a hole one octave wide (400–800 Hz) and 0.4 s long; the hole's
level in the result, against the same band outside it:

| Carrier | painted −20 dB | painted −40 dB | painted silence |
|---|---|---|---|
| tones | −20.0 dB | −40.0 dB | −101.2 dB |
| harmonic | −20.0 dB | −40.0 dB | −126.7 dB |
| noise | −20.4 dB | −40.4 dB | −101.2 dB |

So a painted level can be shown and believed in dB, and "silence" really is
silent, with every carrier. The noise carrier comes out 0.4 dB deeper than
painted [measure; cause not investigated].

(2026-12-30: the review repeated the −20 dB hole with noise seeds 1 to 8
(`depth.py`) and found depths from −17.9 to −20.6 dB, while tones gave
−20.0 dB every time; so the 0.4 dB is seed 1's draw, not a bias. Moving the
hole to other octaves with 12 seeds each (`range2.py`), noise ranged from
−14.9 to −22.7 dB in the bottom octave (100–200 Hz) and from −17.8 to
−22.9 dB in the next two (200–800 Hz), while the depth of the power averaged over the 12
seeds was within 0.6 dB of −20. So "believed in dB" is measured only as
this: exact on tones and harmonics in the 400–800 Hz band, and within a few
dB on noise for one painting's seed, up to about 5 dB off in the bottom
octave. The "silence" column is the measurement's floor, not the sound's:
it moves with the seed (−94.5 to −112 dB) and with the analysis window
(−102 to −116 dB with a Blackman-Harris window), so it should read "below
the measurement floor, about −100 dB with a 0.3 s Hann window". A silent
cell is exactly silent because sonore's envelope is 0 there, which
multiplies the tones, harmonics, or noise bands by 0 [read:
`sonore/sources/ripples.py`].)

**P-M3. The length of a painting in a link.** [measure] The grid
quantized to whole dB (one byte per cell, 60 levels), deflated and
base64url-encoded: 56 characters blank, 4758 for a dozen soft strokes, and
18 434 for the worst case (random cells). Browsers take links far longer
than that [estimate: Chrome's limit is 2 MB], but some chat apps cut long
links, so a big painting is better saved as a file (`../app.md`, D8).

(2026-12-30: these are the sizes of the `levels` field alone, and the
script encodes it as base64url without padding, while the page writes
standard base64 (`btoa` in `app/draw_spectrogram/model.js`). The link the
page builds (`app/share.js`) is `#state=` and the base64url of the whole
page document's JSON, which holds every tab's section, so `levels` is
base64-encoded a second time and about 7 kB of the other tabs comes with
it. Measured by the review with the page's own `encodeState`
(`link2.mjs`): 13 338 characters for the typical painting and 31 572 for
the worst case; the page without the painting is 6991.)

## Proposed design

### Interface (sketch)

```
┌ Tracks │ Painted │ Mask │ Blobs │ Edit ─────────────────── ▶ ■  ⤓ ⟲ ┐
│ 6400 ┤░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│ Brush          │
│      │░░░░▓▓▓▓▓▓░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│  size  ●  ─○── │
│ 1600 ┤░░░░▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░░░░░░░░░░░░░│  soft  ─○──    │
│      │░░░░░░░░░░░░░░░░▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░░░░░░░│  level −12 dB  │
│  400 ┤░░░░░░░░░░░░░░░░░░░░░░░▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░│  ◉ paint ○ erase│
│  100 ┤                                            │ Sound          │
│      0 s                                    1.0 s │  carrier tones ▾│
├───────────────────────────────────────────────────┤  f0 (harmonic) │
│ result: waveform and spectrogram (the shell's)    │  100–6400 Hz   │
└───────────────────────────────────────────────────┴────────────────┘
```

- The canvas shows the painting in a gray or color scale of dB, on the
  same axes as the result spectrogram below it, so the two can be compared
  by eye. Frequency is logarithmic, labeled in Hz.
- Dragging paints; the brush's outline follows the pointer. Right-drag or
  the erase mode paints silence. Undo and redo take whole strokes, as
  Tracks does now.
- A stroke ends on pointer up, which commits it to history and (below the
  D10 threshold) plays it.

### The Paint primitive

- **Grid.** Rows are equal steps in octaves from `f_lo` to `f_hi`; columns
  are equal fractions of the duration, so changing the duration stretches
  the painting, as `../app.md` ("Duration") requires. Cells hold a level in
  dB from 0 down to a floor; at the floor a cell is silent.
- **Reading between cells.** Bilinear interpolation of the amplitude
  (`10^(dB/20)`, 0 at the floor), so the envelope is continuous and a
  column step does not click [inferred, not measured]. This happens in
  Python, in `pattern(t, x)`, the same function a notebook would use.
- **Brush.** A disc of a given radius (in cells) with a soft edge (a
  Gaussian falloff), that moves each cell toward the brush's level by the
  falloff's weight, once per pointer sample along the stroke, spaced by a
  fraction of the radius so a fast stroke is not dotted. Erase is the same
  brush at the floor. As built, the edge is a raised cosine, and a stroke
  keeps each cell's largest weight and moves the cell once when it ends,
  so going over a spot twice in one stroke does not darken it twice.
  (2026-12-30: the built size is the brush's diameter in screen pixels,
  turned into separate row and column radii in cells (`brush()` in
  `app/draw_spectrogram/tab.js`), so in cells the brush is an ellipse whose
  shape follows the canvas's aspect ratio.)
- **Canvas.** A `<canvas>` (not SVG: 18 432 cells), drawn as an image of
  the grid scaled to the plot, with SVG axes over it as in Tracks.
- The Mask and Edit tabs reuse all of this with a different meaning for a
  cell (a gain in dB on a recording's spectrogram or modulation spectrum)
  and a background picture under the painting.

### Data model

The page document gains a section per tab. Today a document is the Tracks
state with its duration and sampling rate; after this change:

```json
{
  "app": "sonore-sketch", "version": 2,
  "duration": 1.0, "fs": 16000, "tab": "draw_spectrogram",
  "draw_speech":  { "params": { ... } },
  "draw_spectrogram": {
    "f_lo": 100, "f_hi": 6400, "rows_per_octave": 12, "columns": 256,
    "floor_db": -60, "carrier": "tones", "f0": 100, "seed": 1,
    "levels": "<base64 of deflated bytes, one per cell: 0 = 0 dB ... 60 = floor>"
  }
}
```

A version-1 document (a Tracks link made before this change) opens as a
version-2 document with a default Painted section, so old links keep
working. Duration and sampling rate move up to the page, where
`../app.md` puts them.

(2026-12-30: as built, documents are version 3 (`VERSION` in
`app/document.js`) and carry a `"sonore"` key with the version that made
them; version-1 and version-2 documents still open. The tab's defaults are
`"carrier": "harmonic"` and `"f0": 50` (`DEFAULTS` in
`app/draw_spectrogram/model.js`), and `levels` is standard base64. The
section's fields are otherwise as above; `src/sonore_sketch/draw_spectrogram.py`
gives the Python side's form.)

### Python side

`src/sonore_sketch/draw_spectrogram.py` with `synthesize(state) -> so.Sound`, the
same contract as `tracks.py`, registered in `page.TABS`; it decodes the
grid, builds the bilinear `pattern(t, x)`, and calls `so.ripple_sound`.
Tests: the decoded grid round-trips, a hole comes out at its painted depth
(P-M2, as a test), a blank grid is reported as "nothing painted", and a
saved state gives the same samples in Python and from the page (as for
Tracks).

(2026-12-30: built as `src/sonore_sketch/draw_spectrogram.py`; the module
planned as `painted.py` in "Order of work" has that name, and the Tracks
module is now `draw_speech.py`, after the 2026-10-20 renaming. The tests named here are
in `tests/test_draw_spectrogram.py`.)

## Decisions

**P1. What is stored: the grid or the strokes.**
(a) the grid of levels (one byte per cell);
(b) the list of strokes (brush, level, points), replayed to make the grid.
*Recommended:* (a). The sound depends only on the grid, so the grid is the
honest record; it is what Python reads, it does not change if the brush
code changes, and undo is a list of grids. (b) would make links shorter
(a dozen strokes is roughly 1–2 kB [estimate: about 40 points of 3 numbers
per stroke]) but ties every saved painting to the brush's exact
arithmetic.

*Decided (2026-10-05):* (a).
*What came of it (2026-10-06):* built as decided: files and links store the grid, one
byte per cell (`levels`), and undo steps through whole page states, each
with its grid (`app/history.js`). The tab was on the page by this date, when
Cho renamed it; the exact build day predates this repository's history,
which starts on 2026-10-13. Tests: the round trips in
`tests/test_draw_spectrogram.py` and `tests/js/draw_spectrogram.test.mjs`.
The brush later changed (Gaussian to raised-cosine edge, one move per
stroke) without touching any saved painting, which is the reason (a) gave.
*What came of it (2026-12-30):* the 1–2 kB estimate for (b) does not follow
from its basis. Twelve strokes of 40 points of 3 numbers is 1440 numbers:
7895 characters as JSON with one decimal, and 10 528 after the link's
base64 (review, 2026-12-30), longer than the deflated grid. 1–2 kB holds
only at about one byte per number, a binary encoding this document does not
describe. The decision does not rest on it.

**P2. Grid size.**
(a) a fixed 12 rows per octave (72 over 100–6400 Hz) by 256 columns,
stretched with the duration;
(b) columns per second (say 100), so a longer sound has more columns;
(c) a size the user picks.
*Recommended:* (a). It keeps a painting's look and size the same at any
duration, which is what stretching means. At 1 s a column is 3.9 ms; at
10 s it is 39 ms, coarse for a sharp onset but fine for painting by hand
[estimate]. Twelve rows per octave is a semitone, and resolves spectral
detail up to 6 cycles/octave, within the tone carrier's limit of 10
[read: `ripple_sound`, "Spectral modulation up to half this
(cycles/octave)"].

*Decided (2026-10-05):* (a).
*What came of it (2026-10-06):* built as decided: 12 rows per octave and 256 columns
that stretch with the duration (`DEFAULTS` in `app/draw_spectrogram/model.js`;
the JavaScript test "the grid has 12 rows per octave: 72 over 100-6400 Hz").
*What came of it (2026-12-30):* the longest duration is now 30 s (app.md,
D10, 2026-10-14), where a column is 30/256 = 117 ms. Whether that is fine
for painting by hand is not tested.

**P3. Frequency range and floor.**
*Recommended:* 200–6400 Hz (exactly 5 octaves, below Nyquist at 16 kHz)
and a 60 dB range with the floor meaning silence, both as tab settings
with these defaults. P-M2 shows painted levels come out as painted across
that range. Changing the range resamples the grid rather than clearing it.
200 Hz was chosen because the harmonic carrier is coarse below it (with F0
at 100 Hz, harmonics 2 and 3 are 0.58 octave apart) [read].
*Decided (2026-10-05):* 100–6400 Hz (exactly 6 octaves, 72 rows), so
painting reaches lower; the 60 dB range as recommended. On the harmonic
carrier, fine detail painted at the bottom cannot come out: with F0 at
100 Hz the harmonics there are 1 and 0.58 octave apart [read].
*What came of it (2026-10-06):* built with 100–6400 Hz and a 60 dB floor. The range is a
tab setting ("Range" in `app/draw_spectrogram/tab.js`), and changing it
resamples the grid (`resampleRows`; the JavaScript test "changing the range
keeps what is painted inside it"). The floor is not a setting: it is fixed
at −60 dB in `DEFAULTS`, and the Level field goes down to −59 dB, a
difference from "both as tab settings".
*What came of it (2026-12-30):* "P-M2 shows painted levels come out as
painted across that range" is more than P-M2 measured: it tested one band,
400–800 Hz. With other octaves and seeds, the noise carrier's depth for one
seed can be about 5 dB off in the bottom octave; see the 2026-12-30 note
under P-M2.

**P4. Carriers offered.**
*Recommended:* tones (default), harmonic (with an F0 field), and noise.
Low-noise and a recording as carrier wait for the Mask tab, which brings
recordings in. Each carrier makes the same painting sound different in an
instructive way (`../app.md`, "Why") [untested].

*Decided (2026-10-05):* as recommended.
*What came of it (2026-10-06):* built with tones, harmonic (with an F0 field), and
noise (`CARRIERS` in `draw_spectrogram.py` and `model.js`; the test that
every carrier gives the same samples twice). The default became the
harmonic carrier at 50 Hz with P7's 2026-10-11 example, not tones.

**P5. The brush.**
*Recommended:* size, softness, a level, and paint/erase, as in the sketch,
painting *toward* the level (so going over a stroke twice does not keep
getting louder). Not proposed for v1: shapes (rectangles, lines), a
smudge tool, copying a region, painting with the level under the pointer
rising with pressure. Each is easy to add once the grid exists.

*Decided (2026-10-05):* as recommended.
*What came of it (2026-10-06):* built with size, softness, level, and paint or erase
(right-drag erases too), painting toward the level; none of the tools
listed as not proposed was added. The JavaScript tests check that a brush is
full inside and fades over its rim, and that a stroke paints each cell once,
toward the level and never past it. The edge and the one move per stroke
differ from the first text, as "The Paint primitive" says.

**P6. Links.**
*Recommended:* deflate only the grid, as in the data model above (the
browser's `CompressionStream("deflate")` writes the zlib format Python's
`zlib.decompress` reads), and leave the rest of the link as it is now.
P-M3: about 4.8 kB for a typical painting; the same grid as JSON numbers
would be about 70 kB of link [estimate: 18 432 numbers of 2–3 digits and a
comma, then base64]. A painting too big for a comfortable link is saved
as a file.

*Decided (2026-10-05):* as recommended.
*What came of it (2026-10-06):* built: `levels` is deflated with
`CompressionStream("deflate")` and standard base64, and `tools/check_page.py`
decodes the page's levels in Python after a stroke. The rest of the link was
left as it was.
*What came of it (2026-12-30):* the link is longer than "about 4.8 kB": the
page base64-encodes the whole document, which holds every tab, so the
measured link is 13 338 characters for the typical painting and 31 572 for
the worst case (see the note under P-M3). The 70 kB comparison reproduces
(72 732 characters) but is the weakest alternative; the raw bytes in base64
without deflating would be 18 432 × 4/3 = 24 576 characters, so deflating
saves about 5 times on the typical painting and 25% on the worst case. The
recommendation still holds.

**P7. Starting painting.**
(a) blank, with "paint something to hear it";
(b) a simple example (a glide and a noise band) so Play works at once.
*Recommended:* (b), as Tracks starts from a vowel, with Reset returning to
it and a "Clear" button for a blank canvas.

*Decided (2026-10-05):* (b).
*Changed (2026-10-11, Cho):* the glide and high band were too high-pitched;
the example is now a slow arpeggio of harmonic tones (A3, E4, A4, C#5, each
with six fading partials) on the harmonic carrier at 110 Hz, so every painted
partial is one of the carrier's. Later the same day Cho asked for something more
arbitrary in time and frequency: the example now spells "sonore" in block
letters (5 x 5 cells, 360 Hz to 3.6 kHz) on the harmonic carrier at 100 Hz. The blocks were loud
and sounded all at once (Cho), so it is now written by hand an octave lower
(about 180 Hz to 1.4 kHz): thin, soft, slanted strokes that sound as glides
[untested: no listener named], on the harmonic carrier at 50 Hz so that a harmonic is near every stroke. Draw speech's example became sonore saying
its name, with the tracks from sonore's formant-synthesis gallery page.
*What came of it (2026-10-11):* built: the tab starts from "sonore" written
by hand on the harmonic carrier at 50 Hz (`example_levels` in
`draw_spectrogram.py`, `EXAMPLE_LEVELS` in `model.js`; the test that the
page starts from the same example), with Reset returning to it and a Clear
button for a blank canvas (`tools/check_page.py` clears, sees "Nothing
painted yet", and undoes). The review checked that every 0 dB stroke cell
has a harmonic of 50 Hz whose envelope there is at least −14.7 dB (median
−0.5 dB; `example.py`, 2026-12-30), so "a harmonic is near every stroke"
holds.

## Order of work

After the decisions, each a PR for Cho:

1. Page document version 2 (duration and fs at the page level, a section
   per tab), old links still opening. No visible change.
2. The Paint primitive: grid, brush, canvas, undo, with JavaScript tests,
   on a Painted tab that is drawn but silent.
3. `painted.py` and its tests, the tab's settings, playback, and the page
   check (`tools/check_page.py`) painting a stroke and hearing it.

(2026-12-30: all three steps were built, step 1 first and then steps 2 and
3 together, as the status says. `painted.py` is now
`src/sonore_sketch/draw_spectrogram.py`. The docstring of
`tools/measure_paint_grid.py` says "a 256 x 60 grid", but the grid it times
is 72 × 256, as P-M1 says.)

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its sources,
and sonore 0.11.0, given only the document and what it cites. This is still
Claude checking Claude, and it does not replace a review by Cho.

Fixed in this document:

- A link is about 2.8 times longer than P-M3 and P6 say: the dated notes
  under P-M3 and P6 give the page's measured link, 13 338 and 31 572
  characters.
- The noise carrier's 0.4 dB is the seed, and "believed in dB with every
  carrier" and P3's "across that range" claim more than one seed and one
  band showed: the 2026-12-30 note under P-M2 and the dated line under P3.
- The "silence" column is the analysis window's floor: the note under P-M2
  restates it and cites sonore's source for exact silence.
- P-M1 and P2 stop at 10 s, while the app allows 30 s, and P-M1 no longer
  reproduces: the note under P-M1 (rerun numbers, a 30 s native run, D10's
  browser numbers) and the dated line under P2.
- P1's stroke-list size does not follow from its basis: the dated line
  under P1.
- P6 compares deflating with its weakest alternative: the dated line under
  P6 compares with raw bytes in base64.
- Small statements the code has outgrown: no floor setting (line under P3),
  version 3, the `"sonore"` key and the harmonic 50 Hz defaults (note under
  "Data model"), the brush size in screen pixels (note under "The Paint
  primitive"), standard base64 rather than base64url (note under P-M3), the
  names (note under the renaming paragraph and under "Order of work").

Filed as issues:

- A painting with something on it can still give a silent sound and
  sonore's error, on the harmonic carrier between harmonics: #134 (noted
  under "What sonore provides").
- The docstring of `tools/measure_paint_grid.py` says the grid is 256 × 60;
  it is 72 × 256. Corrected in the same pull request as this section.

The headings of P-M1,

P-M2, and P-M3 were reworded on 2026-12-30 to say what each measures; they read "Speed is fine behind Play, and fast enough to play after each stroke up to a few seconds", "What you paint is what you get, in level", and "A painting fits in a link, but not a short one". Not taken up: none. ## References

- sonore: `src/sonore/sources/ripples.py` (`ripple_sound`, `render`).
- `../app.md` (D7, D8, D10; "Duration"; "Drawing primitives"; M2).
- `draw_speech.md` (the Tracks tab, whose page structure this follows).
