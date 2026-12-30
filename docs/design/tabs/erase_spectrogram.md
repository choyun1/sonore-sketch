# The Filter recording tab: a mask painted on a recording's spectrogram

The third tab of the app (`../app.md`, D7; called "Mask" there): load a
recording, see its spectrogram, paint over parts of it to turn them down or
remove them (a band, a moment, one harmonic), and hear what is left. It
reuses the Paint primitive of `draw_spectrogram.md`, with a cell meaning a gain on the
recording rather than a level of a new sound, and it uses the recordings the
Edit modulation tab already opens (`erase_modulation.md`, E1, built in PR #33).

On 2026-10-06 Cho renamed the tab "Erase spectrogram" on the page; this document
keeps its first name, "Filter recording".

Status: decided 2026-10-06. Cho accepted every recommendation (F2 (b),
F4 (a), F5 (a)); F1, F3, and F6 were settled by the Edit modulation tab,
which built recordings in PR #33. Built in one PR.

Open issues: #136. (#135 was fixed and #144 answered and built 2026-12-30.)

This project is AI-assisted: the document and `tools/measure_erase_spectrogram.py` were
drafted by Claude (Claude Code), for Cho to review.

## In short

A spectrogram looks like a picture that could be edited freely, but it is
not: the short-time Fourier transform's coefficients overlap, so after an
edit the sound that comes back is only the closest sound to the edited
picture. A tab that lets a person erase part of a sound's spectrogram (a
band, a moment, one harmonic) and hear and see what is left shows both
what a spectrogram is and where it stops being editable.

What was built: the Erase spectrogram tab (`src/sonore_sketch/erase_spectrogram.py`,
`app/erase_spectrogram/`). It shows the source's spectrogram on a linear
frequency axis, takes a painted mask of 256 × 256 cells of gain (0 to −60 dB,
−60 meaning removed), applies it to a 32 ms Hann STFT of the source and
resynthesizes the sound by least squares. The result's spectrogram is shown
under the painting in the same STFT. The source is the syllable train by
default, the Draw speech tab's sound, or a recording the page holds.

## Terms

- **Spectrogram:** a picture of a sound's level over time (across) and
  frequency (up).
- **STFT (short-time Fourier transform):** the spectrogram's numbers; the
  sound is cut into overlapping stretches (time windows), each turned into
  levels at evenly spaced frequencies (bins).
- **Window, hop:** the length of each stretch (here 32 ms, or 5 ms for the
  "wideband" option) and the time between the starts of two stretches
  (here 8 ms, a quarter of the window).
- **Bin:** one frequency of the STFT; at 16 kHz with a 32 ms (512-sample)
  window the bins are 31.25 Hz apart, 257 of them from 0 Hz to Nyquist.
- **Hann window, main lobe:** the bell-shaped weighting applied to each
  stretch; a steady tone spreads over the main lobe, about 125 Hz wide for
  32 ms.
- **Least-squares resynthesis:** turning an edited STFT back into the sound
  whose STFT is closest to it (Griffin and Lim 1984).
- **Mask, cell, row, column:** the painted grid of gains; a row is a
  31.25 Hz step of frequency, a column 1/256 of the duration (or of `span`).
- **dB (decibel):** a level ratio; −20 dB is a tenth in amplitude, −60 dB
  here means removed.
- **Nyquist:** half the sampling rate, the highest frequency the sound
  holds (8 kHz at 16 kHz).
- **Syllable train:** a Klatt-synthesized run of syllables, one every
  0.22 s, made by `sources.syllables`; the shared default source of the
  two Erase tabs.
- **`span`:** the seconds the mask's columns cover on a source that does
  not stretch with the duration.
- **Deflate, base64:** the compression and text encoding that put the mask
  into a link.

## Why

Erasing part of a spectrogram and hearing the result is a direct demonstration of what a spectrogram is, and of its limits: a short-time
Fourier transform cannot be edited freely, because neighboring
coefficients overlap, so the sound that comes back is the closest sound to
the edited picture, not the picture itself. Showing the result's own
spectrogram under the painting makes that visible, as `../app.md` asks
("drawn target vs what came out").

## How the claims are verified

As in `draw_spectrogram.md`: **[measure]** is printed by `tools/measure_erase_spectrogram.py`,
which runs sonore 0.5.0 natively at 16 kHz on a 4-core Linux cloud
container (not an independent check); **[read]** is read from sonore's
source or docstrings; **[estimate]** gives its basis.

(2026-12-30: the pin is now `sonore>=0.11,<0.12` (`pyproject.toml`). The
adversarial review reran `tools/measure_erase_spectrogram.py` on sonore
0.11.0 and got F-M2, F-M3, and F-M4 exactly as below; only the version
label above is out of date.)

## What sonore provides

- `so.GaborFrame(win_dur, hop_dur).analyze(sound)` gives an `STFT`, and
  `(stft * gains).to_sound()` the least-squares sound for masked
  coefficients [read: `STFT`'s docstring, "the least-squares signal for a
  modified one"]. `gains` may be a plain array of the coefficients' shape
  (frequencies × time windows) [measure: run in the script]. Nothing upstream is
  needed.
- `so.load(path)` reads audio files in Python, but in the browser the file
  is decoded by the browser (Web Audio's `decodeAudioData`), which reads
  WAV, MP3, OGG, and, in most browsers, M4A, and the samples are sent to
  the worker [estimate: browser support, not tested here].

## Measurements

**F-M1. Native times of analysis, masking, and resynthesis.** [measure]
Analysis, masking, and resynthesis of noise, hop a quarter window:

| Window | 1 s | 3 s | 10 s |
|---|---|---|---|
| 5 ms (wideband) | 0.041 s | 0.123 s | 0.418 s |
| 32 ms (narrowband) | 0.010 s | 0.023 s | 0.075 s |

(first call; the warm medians are within 10 %.)

(2026-12-30: these times are native Python only. Nothing was timed under
Pyodide in the page, nor at the 30 s longest duration (the table stops at
10 s), and the tab also computes a second STFT for the result's picture,
which the table leaves out; so "no concern" in the browser is an
[estimate]. A rerun of the script in the review on a 4-core container gave
5 ms, 1 s: 0.062 s cold, 0.078 s warm, warm 26 % slower; the other rows
were within 10 %.)

**F-M2. The depth of a painted cut with each window.**
[measure] A band of noise (1–2 kHz, 0.4 s) painted down; its level in the
result against the same band elsewhere:

| Window | painted −20 dB | painted −40 dB | removed |
|---|---|---|---|
| 5 ms | −18.6 dB | −30.0 dB | −32.0 dB |
| 32 ms | −19.6 dB | −39.6 dB | −89.8 dB |

With a 5 ms window, a removed band comes back at −32 dB: short windows
overlap so much in frequency that least squares refills the gap from its
edges. With 32 ms the cut is what was painted.

**F-M3. One harmonic can be taken out, partly.** [measure] The 10th
harmonic (1000 Hz) of a 100 Hz complex, removed over 970–1030 Hz for the
whole sound: −15.6 dB against its neighbors with a 32 ms window, −3.8 dB
with 5 ms. A 32 ms Hann window's main lobe is 125 Hz wide [read: 4 bins of
31.25 Hz], so a narrow cut leaves some of the harmonic; painting a wider
stroke removes more [inferred, not measured].

(2026-12-30: measured now, and "partly" comes from the stroke, not the
window. The rows are centered half a bin off the STFT bins (rows at
15.625 + 31.25k Hz, bins at 31.25k Hz), so each bin reads the mean of two
rows and the outermost removed bin on each side gets a gain of 0.5; a
one-row stroke can never cut any bin by more than 6 dB. The 970–1030 Hz
stroke covers 2 rows: it zeroes only the 1000 Hz bin and halves its two
neighbors. With the 32 ms window, the 10th harmonic against its neighbors
(`docs/design/reviews/2026-12-30/erase_spectrogram/b.py`, section B, from the adversarial
review): 2 rows (970–1030 Hz) −15.6 dB, 4 rows (940–1060 Hz) −131.3 dB,
6 rows (920–1080 Hz) −129.5 dB. The default 18 px brush covers far more
than 4 rows on a plot a few hundred pixels tall (`rowRadius = radius /
height * 256` in `app/erase_spectrogram/tab.js`), so a harmonic painted
with it is in practice removed in full. Whether the half-bin offset is
wanted has not been decided.)

**F-M4. The length of a mask in a link.** [measure] 256 × 256 cells
quantized to whole dB, deflated, and base64-encoded: 112 characters with
nothing removed, 176 with a band and a harmonic removed. The recording
itself does not fit (F-M5).

(2026-12-30: those two masks are hard-edged rectangles at one level. The
tab's brush has Softness 0.4 by default, which grades the cells along
every edge, and such masks are 10 to 100 times longer. The adversarial
review copied the brush code into Python (`docs/design/reviews/2026-12-30/erase_spectrogram/e.py`;
default 18 px brush, an assumed 400 × 700 px plot, random 7-point
strokes): blank 112 characters, 1 soft stroke 1056, 5 strokes 4224,
10 strokes 7204, 20 strokes 12 272. No link-length limit is stated in this
document, `../app.md` or `app/share.js`, so whether that still "fits
easily" is not settled; the 176-character figure is not what a typical
link holds.)

**F-M5. A recording is too big for a link but fine in a saved file.**
[estimate] 10 s at 16 kHz as 16-bit samples is 320 000 bytes, about
427 000 characters as base64.

## Proposed design

### Interface (sketch)

```
┌ Speech │ Spectrogram │ Filter recording │ … ──────────── ▶ ■  ⤓ ⟲ ┐
│ Erase parts of a recording's spectrogram and hear what is left.     │
│ 8k ┤▓▓▒▒░░▓▓▒▒░░▓▓▒▒░░▓▓▒▒░░▓▓▒▒░░│ Source                  │
│    │▓▓▒▒░░▓▓▒▒████████▒▒░░▓▓▒▒░░▓▓│  [syllables ▾]          │
│ 4k ┤▓▓▒▒░░▓▓▒▒████████▒▒░░▓▓▒▒░░▓▓│  (Speech tab, hello.wav)│
│    │▒▒░░▓▓▒▒░░████████░░▓▓▒▒░░▓▓▒▒│  [Open audio file…]     │
│  0 ┤▓▓▒▒░░▓▓▒▒░░▓▓▒▒░░▓▓▒▒░░▓▓▒▒░░│ Brush                   │
│    0 s                       1.8 s│  ◉ Erase E ○ Restore R  │
├───────────────────────────────────┤  size, softness, Depth  │
│ result: waveform and spectrogram  │  [Clear]                │
└───────────────────────────────────┴─────────────────────────┘
```

- The recording's spectrogram (magma) fills the canvas; painted areas are
  shown darkened by the amount they are turned down, so the picture shows
  what should remain. The result's spectrogram below shows what did.
- Erase paints a cut down to its Depth (default −60 dB, removed);
  Restore paints 0 dB, and right-drag restores, as on Edit modulation.
  The brush, undo, Clear, and the grid are the Paint primitive's.

### The grid

Rows are equal steps of frequency from 0 Hz to Nyquist (256 rows, 31.25 Hz
each at 16 kHz, the spacing of a 32 ms STFT's bins), columns equal
fractions of the duration (256), so the mask stretches with the duration
as a painting does. A cell is a gain in dB from 0 down to −60, where −60
means removed. Between cells the gain is read bilinearly, in amplitude, at
each STFT coefficient (as in `measure_erase_spectrogram.py`).

Changed 2026-10-06 (Cho, after the final check found erasures drifting):
a recording or the syllable train does not stretch with the duration, so
on those sources the erasures keep their seconds instead. A duration change
records in the section the time the columns cover (`span`); time past it
is not erased, and the next stroke puts the mask back on the duration's
columns. On the Speech sound, which does stretch, the mask stretches too.

(2026-12-30: the syllable train is only partly fixed. Its syllable onsets
stay in seconds (`np.arange(0, duration - 0.15, 0.22)` in
`src/sonore_sketch/sources.py`), but its F0 falls from 130 to 90 Hz over
the whole duration, so the glide stretches. The adversarial review
(`docs/design/reviews/2026-12-30/erase_spectrogram/d.py`) estimated F0 over 0.5–0.6 s as
108.1 Hz on a 1 s train, 119.4 Hz on 2 s and 125.0 Hz on 4 s: the 10th
harmonic moves from 1081 to 1194 Hz when the duration doubles, more than
three 31.25 Hz rows, so an erased harmonic is missed after the change.
`app/erase_spectrogram/model.js` still lists `"syllables"` in
`FIXED_SOURCES`. Filed as #135.)
(2026-12-30, later: fixed in #135. The train's F0 falls from 130 to 90 Hz
over its first 2 s and holds, in seconds, so it is the same at 2 s and an
erasure meets the same harmonics at any duration; the change moves the
train at other durations on every tab that uses it, CHANGELOG.md.)

### The recording

Built in PR #33 for Edit modulation, and reused unchanged: the page keeps
one `recording`, shared by the tabs that use one. The browser decodes the
file at the page's sampling rate, mixed to mono, and cut to 30 s, and
opening it sets the page's duration to its length (the other tabs'
drawings stretch). It goes in saved files and never in links; a link whose
source was a file opens with a note asking for it again. Opening a file
on this tab makes it this tab's source; the Edit tab can then pick the same
recording from its Source list, and the other way round.

### Data model

```json
"erase_spectrogram": {
  "rows": 256, "columns": 256, "floor_db": -60, "window": 0.032,
  "source": "syllables" | "speech" | "file",
  "levels": "<base64 of deflated bytes, one per cell: 0 = 0 dB ... 60 = removed>"
}
```

and, at the page level of a saved file (never in a link):

```json
"recording": {"name": "hello.wav", "fs": 16000, "pcm16": "<base64 of 16-bit PCM>"}

(as now: the Edit tab's page-level recording).
```

(2026-12-30: as built, the Draw speech source is `"draw_speech"`, not
`"speech"` (`SOURCES = ("syllables", "draw_speech", "file")` in
`src/sonore_sketch/sources.py`, since the 2026-10-20 renaming of every tab
by its label). The section also holds `span`, a positive number of
seconds, checked in `erase_spectrogram.py` (see "The grid"). The "Speech
tab" and "Edit modulation tab" of this document are now called Draw speech
and Erase modulation.)

### Python side

`src/sonore_sketch/erase_spectrogram.py`, `synthesize(state) -> so.Sound`, as the other
tabs: it takes the source from `sources.source` (the syllable train, the
Speech tab's sound, or the recording), analyzes it with a `GaborFrame`, applies the
gains, and resynthesizes. Tests: removing a band comes out at its painted
depth (F-M2, as a test); a blank mask gives back the source (an
unmodified STFT resynthesizes exactly [read: `STFT`'s docstring]); a
saved document gives the same samples in Python and from the page.

(2026-12-30: two of those tests are weaker than written. In
`tests/test_erase_spectrogram.py`, `test_a_removed_band_comes_out_removed`
checks only that a removed band is more than 40 dB down; no test checks
the −20 or −40 dB painted depths. `test_a_page_document_gives_the_mask_state_its_source`
checks only that a page document gives the right state and a sound of the
right length, and the Erase spectrogram block of `tools/check_page.py`
checks the mask bytes and that a sound was made; nothing compares samples
between Python and the page. Comparing Pyodide samples with native ones is
#136. The blank-mask test is as written: it passes with atol 1e-6.)

## Decisions

**F1, F3, F6. Recordings.** Settled by the Edit modulation tab (E1),
which took this document's recommendations and built them in PR #33: open
a file now, with the microphone and drag and drop in a later PR; keep a
recording in memory and in saved files, never in links; a recording sets
the page's duration to its length, up to 30 s.

*What came of it (2026-10-06):* built in PR #33 for Erase modulation and
reused here unchanged: `app/sources.js` holds the page's one recording
(`MAX_RECORDING_S = 30`), and `test_a_link_without_the_recording_says_to_open_it_again`
checks that a link without it asks for the file again. The 30 s limit
dates from 2026-10-14 (it was 10 s before). Recording from the microphone
came on 2026-10-29 (`app/recorder.js`); drag and drop has not been built.

**F2. The source before a file is opened.**
(a) the Speech tab's current sound, as first proposed;
(b) the Edit tab's three sources (syllable train, Speech tab, file) with
the syllable train as the default;
(c) (b) with the Speech tab as the default.
*Recommended:* (b). The Speech tab's default is a single 0.6 s word, so
there is little to erase on it; the syllable train has formants moving,
gaps, and harmonics to take out, and the two recording tabs then work the
same way.

*What came of it (2026-10-06):* built as (b): the source is one of
`sources.SOURCES` (syllable train, Draw speech, file), with the syllable
train the default (`DEFAULTS` in `app/erase_spectrogram/model.js`; the page
check in `tools/check_page.py` starts on it).
`test_the_speech_source_is_the_speech_tabs_sound` checks the Draw speech
source.

**F4. Frequency axis.**
(a) linear, 0 Hz to Nyquist, as the STFT the mask applies to;
(b) logarithmic, as the Spectrogram tab.
*Recommended:* (a). The mask acts on STFT bins, which are evenly spaced,
and harmonics are evenly spaced on it too, so taking out one harmonic is a
straight horizontal stroke. On a log axis the upper harmonics crowd
together.

*What came of it (2026-10-06):* built as (a): 256 rows of 31.25 Hz from
0 Hz to Nyquist, checked by `test_the_grid_is_the_designs` and
`test_the_gains_read_the_mask_bilinearly_in_amplitude`.

*What came of it (2026-12-30):* a harmonic is a straight horizontal stroke
only for a steady F0. On the default syllable train F0 falls from 130 to
90 Hz over the sound (`sources.py`), so its 10th harmonic glides from
1300 to 900 Hz and is a slanted stroke. The reason for (a) over (b), even
spacing of harmonics, still holds.

**F5. The STFT's window.**
(a) 32 ms Hann, hop 8 ms;
(b) 5 ms;
(c) a choice between the two in the tab.
*Recommended:* (a). F-M2 and F-M3: with 5 ms a removed band comes back at
−32 dB and a removed harmonic at −3.8 dB, so the tab would not do what it
shows.

*As built:* the result's spectrogram is shown in the same 32 ms STFT as
the source's, on the same scale, rather than wideband (5 ms) as first
written here: at 5 ms an erased harmonic cannot be seen at all, so the
two pictures would not compare.

*What came of it (2026-10-06):* built as (a), with the result's picture
as the "As built" paragraph says: `WINDOW_S = 0.032` and a hop of a
quarter window in `src/sonore_sketch/erase_spectrogram.py`;
`test_a_removed_band_comes_out_removed` checks a removed band is more than
40 dB down, and `test_the_page_result_holds_both_spectrograms_on_one_scale`
checks the two pictures.

*What came of it (2026-12-30):* the comparison above looked only along
frequency; along time the trade goes the other way. The adversarial review
(`docs/design/reviews/2026-12-30/erase_spectrogram/c.py`) erased every frequency for a few
columns of 2 s of noise and measured the central 4 ms against 0.2–0.6 s:
2 columns (15.6 ms) −inf dB with 5 ms, −15.0 dB with 32 ms; 3 columns
(23.4 ms) −inf and −32.7 dB; 4 columns (31.2 ms) −inf and −73.1 dB;
5 columns (39.1 ms) −inf with both. So with the 32 ms window the tab does
not remove a moment shorter than about 30 ms (a click, a stop burst), and
option (c) was not weighed on that ground. The script `tools/measure_erase_spectrogram.py`
does not yet hold this measurement. Until (c) is reconsidered, erasing a
moment shorter than about 30 ms is not supported.

*What came of it (2026-12-30, later):* Cho chose (c), a choice of window
with 32 ms kept as the default ("all as recommended", #144). A Window
list offers "32 ms: sharp in frequency" and "5 ms: sharp in time"; the
state's `window` is 0.032 or 0.005 (`WINDOWS_S`), files saved before keep
0.032, and the pictures are drawn in the window chosen.
`test_the_short_window_erases_a_moment_the_long_one_cannot` erases 2
columns (15.6 ms) of 2 s of noise: the middle 4 ms is above −25 dB with
32 ms and below −40 dB with 5 ms. The rows' half-bin offset, the other
finding in #144, is not changed; it matters only for strokes about one
row wide, well under the default brush.

## Order of work

After the decisions, one PR for Cho, since recordings already exist: the
tab with its three sources, the grid, the background spectrogram, Erase
and Restore, `mask.py` and its tests, and the page check. The microphone
and drag and drop follow for both recording tabs together (F1).

(2026-12-30: the module is `src/sonore_sketch/erase_spectrogram.py`, not
`mask.py`, and its tests are `tests/test_erase_spectrogram.py` and
`tests/js/erase_spectrogram.test.mjs`.)

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its sources,
and sonore 0.11.0, given only the document and what it cites. This is
still Claude checking Claude and does not replace review by Cho. It
confirmed F-M2, F-M3, F-M4 (for the shapes measured), and F-M5's
arithmetic, the docstring quote, the grid, the blank-mask result, and
`span`; the Python and JS tests of this tab passed (13 and 5).

Fixed in this document:
- F-M3's "partly" comes from the stroke width and the half-bin row offset,
  not the window; the dated note under F-M3 gives the measured stroke-width
  table.
- F5 did not look along time, where 32 ms cannot remove a moment shorter
  than about 30 ms; the second "What came of it" line under F5 gives the
  measurement and says such edits are not supported.
- F-M4 measured only hard-edged masks; the dated note under F-M4 gives the
  soft-brush lengths and says no link limit is stated.
- Two promised tests check less than the "Python side" says; the dated
  note there states what they check and points to #136.
- Stale names (`"speech"`, the missing `span` field, `mask.py`, the Speech
  and Edit modulation tab names, sonore 0.5.0); dated notes under the data
  model, "Order of work", and "How the claims are verified".
- F-M1 was timed natively only, and the 10 % sentence did not reproduce for
  one row; the dated note under F-M1 marks the browser claim an estimate.
- F4's straight horizontal stroke holds only for a steady F0; the second
  "What came of it" line under F4.

Filed as issues:
- The syllable train's F0 glide stretches with the duration, so erasures
  that keep their seconds miss its harmonics: #135 (dated note under "The
  grid").

The headings of F-M1, F-M2, and F-M4 were reworded on 2026-12-30 to say
what each measures; they read "Speed is no concern", "Only a long window
lets a painted cut come out as painted", and "A mask fits easily in a
link".

Not taken up: none.

## References

- sonore: `STFT` and `GaborFrame` (`src/sonore/frames/gabor.py`), `Mask`.
- `draw_spectrogram.md` (the Paint primitive), `../app.md` (D7, D8, D10).
- Griffin, D., & Lim, J. (1984). Signal estimation from modified short-time
  Fourier transform. *IEEE Transactions on Acoustics, Speech, and Signal
  Processing*, 32(2), 236–243. doi:10.1109/TASSP.1984.1164317. (The
  least-squares estimate from a modified STFT that `to_sound` computes.)
