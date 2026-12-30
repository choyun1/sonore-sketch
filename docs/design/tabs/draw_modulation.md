# The Modulation tab, and the Blobs primitive

The fourth tab of the app proposed in `../app.md` ("Modulation blobs" in its
table; the page labels it **Modulation**): place Gaussian blobs on a
modulation spectrum (temporal rate × spectral density) and hear a sound
whose envelopes have that spectrum. The shapes, handles, and dragging are the
**Blobs** primitive (`../app.md`, "Drawing primitives"); this document
designs both. Its internal tab id was `blobs`, as the Spectrogram tab's was
`painted` (both renamed on 2026-10-20: now `draw_modulation` and
`draw_spectrogram`).

On 2026-10-06 Cho renamed the tab "Draw modulation" on the page; this document
keeps its earlier names.

Status: decided (2026-10-05). Cho accepted every recommendation (B1–B9).
Built: all three steps of the order of work below (steps 1 and 2 together,
so the tab arrived audible; then the measured result and iterations). A
recording as carrier is not built: the page's recording (Edit modulation,
Filter recording) is a source to edit, not a carrier here.
Band-limiting the sound with drawn bands is designed in `bands.md`; the
measured result (B7) is built with it, under the plane.

Open issues: #113. (#129 and #139 were fixed 2026-12-30; #141 was answered.)

This project is AI-assisted: the document and `tools/measure_draw_modulation.py` were
drafted by Claude (Claude Code), for Cho to review.

## In short

A modulation spectrum describes how a sound's spectrogram changes: how
fast its envelopes rise and fall in time (rate, in Hz) and how they vary
across frequency (density, in cycles per octave). Few people have heard
what a point on that plane sounds like, and no tab let them place energy
there and listen.

What was built: a tab where the user places up to 8 Gaussian blobs on a
signed, logarithmic rate axis (1 to 64 Hz each side) by density (0 to
6 cyc/oct), and hears a sound made by sonore's
`ModulationSpectrum.from_blobs(...).to_sound(...)` on a tones, harmonic, or
noise carrier, with fields for depth, iterations, and seed. Under the plane
the page shows the result's own measured modulation spectrum, so drawn and
heard can be compared. Bands drawn on the spectrogram can confine the
sound (`bands.md`).

## Terms

- **Modulation spectrum:** the 2-D power spectrum of a spectrogram's
  envelopes, here measured by sonore's `ModulationSpectrum.octave` on a
  bank of bands 1/12 octave apart.
- **Rate:** how fast an envelope changes in time, in Hz. Its sign gives the
  direction of a sweep: positive rates (with positive density) sweep down
  in frequency, negative rates sweep up.
- **Density:** how fast the envelope pattern changes across frequency, in
  cycles per octave (cyc/oct). 0 means every band moves together.
- **Blob:** a Gaussian bump of power on the plane (`so.ModulationBlob`),
  with a center (rate, density), a rate width in octaves of rate, a
  density width in cyc/oct (both one standard deviation), and a level in dB.
- **Carrier:** the sound whose bands carry the drawn envelopes: log-spaced
  tones, a harmonic complex on F0, or noise.
- **Depth (`rms_depth`):** the RMS of the drawn envelope modulation,
  relative to the envelope's mean (dimensionless; default 0.2). Too deep a
  draw would need envelopes below zero, and sonore refuses it.
- **Iterations:** repeated analysis and resynthesis that moves the sound's
  own modulation spectrum toward the drawn one, in the manner of Griffin
  and Lim's phase retrieval.
- **Seed:** the whole number that sets the random modulation phase (and the
  noise carrier), so a saved page plays the same samples.

## Why

The Speech tab draws a voice's parameters and the Spectrogram tab draws the
spectrogram. A modulation spectrum is one step further from the waveform:
it says how fast the spectrogram's envelope changes in time (rate, Hz) and
across frequency (density, cycles/octave), and in which direction things
sweep. A blob at 4 Hz and 0 cyc/oct makes every band rise and fall together
four times a second. At 1 cyc/oct the peaks of the envelope sweep down
in frequency, and with the rate's sign flipped they sweep up (sonore's sign
convention, "What sonore provides"). The tab lets a reader hear these by dragging a blob and pressing Play; no listening test was run.

## How the claims are verified

As in `draw_spectrogram.md`, every number is tagged **[measure]** (printed by
`tools/measure_draw_modulation.py`, which runs sonore 0.5.0 natively at 16 kHz,
100–6400 Hz, on a 4-core Linux cloud container, so it is not an independent
check), **[read]** (read from sonore's source, file named), or
**[estimate]** (basis given).

(2026-12-30: the pin is now `sonore>=0.11,<0.12` in `pyproject.toml`, and
the adversarial review below reran `tools/measure_draw_modulation.py` on
sonore 0.11.0, numpy 2.5.3, on a shared 4-core container. B-M2's 0.6 s
row, B-M2's 10 s row, and B-M4's tones row moved; the 0.11.0 figures are
noted next to them. The tables themselves are the 0.5.0 run.)

## What sonore provides

All in `sonore/views/modulation.py` [read]:

- `ModulationBlob(rate, density, rate_width=0.5, density_width=0.25,
  level=0.0)`: a Gaussian bump. `rate_width` is a standard deviation in
  **octaves of rate**, `density_width` in cycles/octave, `level` the peak
  power in dB relative to the other blobs. Positive rate and density sweep
  down, a negative rate sweeps up. A rate of 0 is refused ("a blob needs a
  nonzero rate (its width is in octaves of rate)").
- `ModulationSpectrum.from_blobs(blobs, duration, f_lo=250, f_hi=8000,
  bands_per_octave=12, env_fs=1000, rms_depth=0.2)`: the target, on the
  grid `octave` would measure for that duration. Rates run ±500 Hz in steps
  of 1/duration; densities 0 to about 5.9 cyc/oct at 12 bands per octave.
  It takes 3 ms at 1 s and 26 ms at 10 s [measure: a one-off timing, not in
  the script].
- `.to_sound(carrier="tones"|"noise"|Sound, fs, rng, iterations=0)`: the
  sound, RMS 1. The carrier supplies the missing phases; `iterations`
  searches for a sound whose own envelopes come closer to the target, as
  Griffin & Lim do, at one analysis and one synthesis per iteration.
  (2026-12-30: in sonore 0.11.0 the signature is
  `carrier: Literal["tone"] | Sound`, and its docstring says there is no
  `"noise"` carrier there; the tab builds its noise and harmonic carriers
  itself, `shared.modulation_carrier`.)
- `rms_depth` sets how deep the modulation is. A draw that would need
  envelopes below zero is refused with a message naming the largest depth
  that fits, e.g. "at most 0.342 fits it (or draw again with another rng)".
- `ModulationSpectrum.octave(sound, f_lo, f_hi)`: the analysis, for showing
  what came out.

## Measurements

**B-M1. Native times of synthesis, iterations, and analysis.**
[measure] Warm median of three, two blobs:

| Case | 1 s | 3 s | 10 s |
|---|---|---|---|
| tones, 0 iterations | 0.07 s | 0.24 s | 0.85 s |
| noise, 0 iterations | 0.41 s | 0.76 s | 2.07 s |
| tones, 5 iterations | 2.98 s | 5.47 s | 15.0 s |
| analysis of the result (`octave`) | 0.26 s | 0.48 s | 1.09 s |

By the Pyodide factor of 1.3–1.7 measured for Klatt (`../app.md`, M2)
[estimate], 10 s on noise plus its analysis would take about 4–5 s in the
browser, and 5 iterations at 10 s about 20–25 s. Iterations need a
"working" note and a way to give up on a long call (B4).

(2026-12-30: the review's rerun on sonore 0.11.0 gave 0.139 / 0.345 /
1.248 s for tones, 0.629 / 1.256 / 2.386 s for noise, 7.05 / 13.8 / 42.7 s
for 5 iterations, and 1.87 / 2.70 / 4.37 s for the analysis. The 1.3–1.7 factor above was later found not to carry over to the tabs as built (`../app.md`, M2, correction 4), so the browser figures in this paragraph are not a guide; app.md's D10 table has this tab's browser times on sonore 0.7.0. The machine
was shared with other agents, so these may reflect load rather than
sonore; output in the review's `measure.txt`.)

**B-M2. Where the measured peak lies near each blob.**
[measure] Peak of the result's measured spectrum near each blob, tones
carrier:

| Duration | Rate step | Blob (4 Hz, 0) | Blob (8 Hz, 1 cyc/oct) |
|---|---|---|---|
| 0.6 s | 1.67 Hz | 5.00 Hz, 0.00 | 10.00 Hz, 1.35 |
| 1 s | 1.00 Hz | 5.00 Hz, 0.00 | 6.00 Hz, 1.01 |
| 3 s | 0.33 Hz | 3.67 Hz, 0.00 | 6.33 Hz, 1.01 |
| 10 s | 0.10 Hz | 4.30 Hz, 0.00 | 7.90 Hz, 1.01 |

The peak of one random draw wanders within the blob's width (a
`rate_width` of 0.5 octave puts one standard deviation at 5.7–11.3 Hz for
an 8 Hz blob), so these are not errors. At 0.6 s (the page's default until
2026-10-14; it is now 2 s) the grid itself is coarse: there are only a few rate cells below 8 Hz (B8).

(2026-12-30: this table does not test the claim. The script's
`peak_near` searches only ±3 Hz and ±0.6 cyc/oct around each blob, about
the blob's own width, so it reports a "peak" near a blob even where none
was drawn: with a single blob at (−16 Hz, 3 cyc/oct) it reported peaks at
(7.0 Hz, 1.01) at 1 s and (4.0 Hz, 0) at 3 s (review script `box.py`).
The claim rests on `test_a_blob_is_heard_where_it_is_drawn` in
`tests/test_draw_modulation.py`, which searches |rate| 1–40 Hz and
density up to 4 cyc/oct, for one blob. The 0.6 s row's density of 1.35
lies 1.4 standard deviations from the blob, not within its width. On
sonore 0.11.0 the 0.6 s row's 8 Hz blob gives 6.67 Hz, 0.85 and the 10 s
row's 4 Hz blob gives 3.80 Hz.)

**B-M3. The largest depth that fits.** [measure] At 3 s,
rng 1, the default `rms_depth` of 0.2 fits; the largest that fits is 0.342
for one blob and 0.252 for three. sonore's docstring gives about 0.28 for a
typical one-blob target [read].

**B-M4. How much of the drawing comes out depends on the carrier.**
[measure] At 3 s, the measured power in the cells the drawing puts within
6 dB of its peak, over the power in the cells it puts 30 dB or more below,
within |rate| ≤ 32 Hz and density ≤ 4 cyc/oct:

| Carrier | 0 iterations | 5 iterations |
|---|---|---|
| tones | 25.2 dB | 33.4 dB |
| noise | 14.6 dB | 21.7 dB |

Noise adds modulation of its own, as `to_sound`'s docstring says, so a
drawing comes out most strongly on tones. B7 shows the difference on the page.

(2026-12-30: on sonore 0.11.0 the tones row is 28.5 dB at 0 iterations
and 33.1 dB at 5; the noise row reproduces, 14.7 and 21.6 dB [measure].)

## Proposed design

### Interface (sketch)

```
 Speech │ Spectrogram │ Filter recording │ Modulation │ Edit modulation   ▶ ■ ⤓ ⟲
 Place blobs on rate × density and hear sounds with that modulation.
┌───────────────────────────────────────────────────────┬────────────────┐
│ 6 ┤            ·                     ·                │ Blob           │
│   │                                                   │  rate   8 Hz   │
│ 4 ┤                                                   │  density 1.0   │
│   │                               ╭───╮               │  widths 0.5 oct│
│ 2 ┤                              ( ● ─┼─○ )           │         0.25   │
│   │                               ╰─○─╯               │  level −3 dB   │
│ 0 ┤          ( ● )         ┊         ( ● )            │  Delete        │
│   └──┬─────┬─────┬─────┬───┊───┬─────┬─────┬─────┬──  │ Sound          │
│    −64   −16    −4    −1   ┊   1     4    16    64 Hz │  carrier tones▾│
│      ← sweeps up           ┊         sweeps down →    │  depth 0.2     │
├───────────────────────────────────────────────────────┤  iterations 0  │
│ result: waveform, spectrogram, measured modulation    │  seed 1 New draw│
└───────────────────────────────────────────────────────┴────────────────┘
```

- The plane shows the drawn target (`level`, in dB) in magma, as the other
  tabs do, with each blob's outline (one standard deviation) and center on
  top. Rate is signed and logarithmic (B1); density is linear, 0–6 cyc/oct.
- Clicking empty space adds a blob there; dragging a center moves it;
  dragging the outline's handles changes the two widths; the side panel
  edits the selected blob's numbers and level; Delete or Backspace removes
  it. A drag that crosses the center seam flips the rate's sign. Undo and
  redo take whole gestures.
- Below, the shell's waveform and spectrogram, and the result's measured
  modulation spectrum on the same axes as the plane, so drawn and heard can
  be compared by eye (B7).

### The Blobs primitive

- **Shapes on a plane.** Each shape is a center, two widths, and a level;
  it is drawn as an ellipse in screen space, with a center point and two
  width handles. Picking prefers handles, then the nearest center within a
  few pixels, then the inside of the smallest ellipse, so overlapping blobs
  stay reachable.
- **The picture.** The page computes the target's power itself, with
  sonore's formula (`ModulationBlob.power`, then `(p(r, d) + p(−r, −d)) / 2`
  as `from_blobs` does) [read], so the picture follows a drag at once
  instead of waiting for the worker. A test checks the page's picture
  against Python's `from_blobs(...).level` on the same grid.
- The Edit modulation tab will reuse the plane and its axes with the Paint
  primitive on it; blobs are particular to this tab.

### Data model

A section in the version-2 page document, as `painted` is:

```json
"draw_modulation": {
  "draw_modulation": 1, "f_lo": 100, "f_hi": 6400, "bands_per_octave": 12,
  "carrier": "tones", "iterations": 0, "rms_depth": 0.2, "seed": 1,
  "items": [
    {"rate": 4, "density": 0, "rate_width": 0.5, "density_width": 0.25, "level": 0},
    {"rate": 8, "density": 1, "rate_width": 0.5, "density_width": 0.25, "level": -3}
  ]
}
```

`"draw_modulation": 1` is the section's format number, as `"draw_spectrogram": 1` is. A few
numbers per blob keep links short. The duration is the page's; blobs do
not stretch with it (rate is in Hz), but the grid they are drawn on does.
(2026-12-30: the built section also holds `f0`, for the harmonic carrier,
and optional `bands` (`bands.md`); the docstring of
`src/sonore_sketch/draw_modulation.py` lists every field.)

### Python side

`src/sonore_sketch/draw_modulation.py` with `synthesize(state) -> so.Sound`,
registered in `page.TABS` and listed in `files.json`, the worker's module list. It
checks the state, builds the `ModulationBlob`s and calls `from_blobs` then
`to_sound`. The worker's answer gains the result's measured modulation
spectrum for this tab only. Tests: a blob's energy lands near it (B-M2, as
a test), the depth message is passed on (B4), no blobs is reported as
"add a blob to hear something", and a saved state gives the same samples in
Python and from the page.

## Decisions

**B1. The rate axis.**
(a) signed and logarithmic, 1 to 64 Hz on each side, upward sweeps on the
left;
(b) linear, −32 to 32 Hz, as sonore's modulation plots draw it.
*Recommended:* (a). A blob's rate width is in octaves, so on a log axis
every blob has the same width wherever it sits, and 1–4 Hz (syllables)
gets as much room as 16–64 Hz (roughness). Rate 0 cannot hold a blob
anyway. The seam at ±1 Hz is drawn as a thin gap. The measured result
below uses the same axis, so the two compare directly.

*What came of it (2026-10-13):* built as recommended: `RATE_MIN = 1` and
`RATE_MAX = 64` in `app/draw_modulation/model.js`, checked by the JS test
"the rate axis is signed and logarithmic, 1 to 64 Hz each side"
(`tests/js/draw_modulation.test.mjs`). The date is the start of the
repository's history, by which the tab was built.

**B2. Editing blobs.**
*Recommended:* as in the sketch: click to add (default widths 0.5 octave
and 0.25 cyc/oct, level 0 dB), drag to move, handles for the widths, the
side panel for exact numbers and the level, Delete to remove, up to 8
blobs. Not proposed: rotated blobs (sonore's are axis-aligned), copying a
blob, snapping to a grid.

*What came of it (2026-10-13):* built as recommended: `NEW_BLOB` and
`MAX_BLOBS = 8` in `model.js` and `MAX_BLOBS` in
`src/sonore_sketch/draw_modulation.py`; `tools/check_page.py` adds,
drags across the seam, resizes, deletes, and undoes a blob.

**B3. Carriers offered.**
*Recommended:* tones (default) and noise. A recording as carrier waits for
the Filter recording tab, which brings recordings in. B-M4 shows the
difference is worth hearing.

*Added (2026-10-05, Cho):* a harmonic carrier, a harmonic complex on F0
(default 100 Hz) whose fine structure in each band carries the drawn
envelopes, with the modulation phase drawn from the seed (`to_sound` with a
recording would take the phase from the steady complex itself). At 3 s, with
rate 0 left out (a harmonic complex has static spectral ripple of its own
there), the drawn blobs stand 21–24 dB above the rest on harmonics at
100–200 Hz, against 26 dB on tones and 15 dB on noise [measure: the B-M4
comparison, one-off]. Iterations are offered on it only with bands drawn
(`bands.md`, K-M5b). Under the plane, the
result's spectrogram (the shell's 5 ms STFT) is shown on a log-frequency
axis over 100–6400 Hz.

*What came of it (2026-10-13):* tones, harmonic (F0 field, 20–1000 Hz),
and noise carriers are built (`CARRIERS` in `draw_modulation.py`;
`test_every_carrier_gives_the_same_samples_twice`,
`test_the_harmonic_carrier_is_a_harmonic_complex_on_f0`). Iterations on
the harmonic carrier without bands are refused
(`test_without_bands_iterations_are_refused_on_the_harmonic_carrier`). A
recording as carrier is not built (#113).

*What came of it (2026-12-30):* the harmonic figures above leave out
every cell with |rate| < 1 Hz (the cells the plane does not show), not
rate 0 alone. With rate 0 alone left out, the same comparison gives 9.1,
8.3, and 7.6 dB at F0 100, 150, and 200 Hz; with |rate| < 1 Hz left out it
gives 23.0, 22.2, and 20.9 dB (sonore 0.11.0, B9's blobs, seed 1, review
script `harm.py`). So the harmonic carrier puts strong modulation below
1 Hz that is not in the drawing. On 0.11.0 the tones figure is 28.7 dB and
noise 14.7 dB.

**B4. Iterations.**
(a) not offered;
(b) a field from 0 (default) to 10.
*Recommended:* (b), with a "working" note while it runs; `to_sound` reports
no progress, so the page cannot count iterations, and Stop gives up by
restarting the worker [read: `to_sound` takes no callback]. It is the one setting that makes the result match the
drawing better (B-M4: 25 → 33 dB on tones), but it multiplies the time by
about the number of iterations (B-M1).

*What came of it (2026-10-14):* built as a field from 0 to 10
(`MAX_ITERATIONS`), but not as described: `draw_modulation.steps` runs
the iterations itself, one at a time, and yields its progress with
`shared.iteration_text` after each; the worker forwards these as "step"
messages and the engine stops a run between steps. So the page does count
iterations (`test_steps_report_progress_and_give_the_same_sound`). With
bands, each iteration goes between the blobs and the bands (`bands.md`).

*What came of it (2026-12-30):* the cost is far more than "about the
number of iterations" times. Each iteration adds about one analysis and
one synthesis, and the analysis costs more than a tones synthesis. B-M1's
own table gives 5 iterations as 43 times the plain tones time at 1 s and
18 times at 10 s; the 0.11.0 rerun gives 51 and 34 times. For the worst
case, 10 iterations at 10 s, B-M1's figures give about
0.85 + 10 × (1.09 + 0.85) ≈ 20 s natively, and about 26–34 s in the
browser by the 1.3–1.7 Pyodide factor [estimate]. The page allows 30 s
durations (since 2026-10-14), which would take longer still [estimate].
Also, on 0.11.0 the gain on tones is 28.5 → 33.1 dB (4.6 dB), not 25 → 33.

**B5. Depth.**
(a) an `rms_depth` field, and sonore's message when a draw cannot reach
it, with a button that sets the depth it names;
(b) the field, and the depth lowered silently to what fits;
(c) no field: always 0.2.
*Recommended:* (a). The depth is what makes the modulation audible, and
B-M3 shows the limit moves with the drawing, so hiding it or changing it
silently would confuse.

As built, the button offers a little less than the depth sonore names
(0.005 less, rounded down to hundredths): sonore prints it rounded, and the
limit moves by a few thousandths with the depth asked for (the page check
saw 0.27 named at 0.95, then "at most 0.261" at 0.27). A new draw can
also stop a depth from fitting; the refusal then offers one again.

*What came of it (2026-10-13):* (a) is built, the field and the button,
and the page check sees a refusal offer the depth that fits. It also does
part of (b), which this decision rejected: when sonore names a depth at
least 90% of the one asked (`NEAR_MISS = 0.9` in `draw_modulation.py`),
`steps` retries at that depth times 0.995, 0.98, 0.95, or 0.92, and plays
the sound without telling the page
(`test_a_near_miss_is_heard_at_the_depth_that_fits`). The code's comment
gives the reason: Cho hit a refusal at the default 0.2 that named "at most
0.2", a difference too small to be a real choice. Whether Cho accepts a
silent lowering of up to 10%, or wants the page to say "heard at depth X",
has not been asked.

*What came of it (2026-12-30):* the reason given above for the 0.005
margin is wrong. The depth that fits does not depend on the depth asked:
`from_blobs` scales the magnitudes linearly with `rms_depth` and the
random phase does not depend on it, so the depth cancels. The review's
`depth.py` (tones; 2 and 3 s; seeds 1–3; three drawings; depths 0.95,
0.5, 0.3, 0.27) names the same depth at every depth asked, e.g. 0.252 for
three blobs at 3 s, seed 1. The 0.27 then 0.261 seen by the page check
most likely came from a different seed (New draw picks a random one). The
margin is still sensible because sonore prints the depth to 3 significant
figures, and rounding up could fail. The comment in
`app/draw_modulation/tab.js` `failed()` repeats the wrong reason.

*What came of it (2026-12-30, later):* Cho's answer to #141 ("all as
recommended", in the project chat): keep `NEAR_MISS`. A depth that is
missed by 10% or less is heard at the depth that fits without a message,
as an exception to (a), because a refusal that offers 0.19 for 0.2 is
not a choice worth a click. A bigger miss is still refused, with the
depth that fits offered.

**B6. Seed.**
*Recommended:* a seed field and a "New draw" button that adds 1 to it, the
seed saved with the page so a link plays the same sound. The modulation
phase is random (sonore draws it), so different seeds are different sounds
with the same spectrum, which is itself a lesson.

*What came of it (2026-10-17):* built with a different New draw: it calls
`randomSeed(state.seed)` (`app/seed.js`), a random whole number below
100000 that is never the seed in use, instead of adding 1 (commit "Quilt
other tabs' sounds; New draw and New order pick a random seed"). The seed
is saved with the page, and `test_every_carrier_gives_the_same_samples_twice`
checks that a seed gives the same samples.

**B7. Showing what came out.**
(a) the measured modulation spectrum of the result below the plane, on
the same axes, computed in the same worker call;
(b) not shown.
*Recommended:* (a), as `../app.md` asks for each tab's own view of the
result. It costs one analysis (B-M1: 0.3–1.1 s natively) after each Play.

*What came of it (2026-10-13):* built as recommended, under the plane on
the same axes, from the same worker call (`measured_picture` in
`draw_modulation.py`; `test_the_measured_plane_is_the_results_own_modulation_spectrum`,
`test_the_page_gets_the_measured_plane_on_the_modulation_tab`).

*What came of it (2026-12-30):* on the harmonic carrier the picture is
scaled to a cell the plane does not show. `measured_picture` takes its
peak over every rate but 0, while the plane shows only |rate| ≥ 1 Hz. At
3 s, seed 1, no bands, the harmonic carrier's peak is at 0.33 Hz, and the
brightest visible cell is 11.0 dB (the example) and 15.1 dB (B9's blobs)
below the top of the 40 dB color range; with the tab's default band, 11.3
and 12.8 dB. On tones and noise the peak is a visible cell (review script
`peak.py`). So on the harmonic carrier its strongest modulation, below
1 Hz, is not shown, and the shown picture is dimmer than drawn and heard
would suggest.

**B8. Short durations.**
The page's default 0.6 s (2 s since 2026-10-14) gives a rate step of 1.67 Hz, coarse below 8 Hz
(B-M2).
(a) leave it, since the drawn picture is on the same grid and shows the
coarseness;
(b) (a), plus a one-line note on this tab when the duration is under 2 s,
suggesting a longer one;
(c) lengthen the page to 3 s on entering this tab.
*Recommended:* (b). (c) would stretch the other tabs' drawings without
being asked.

*What came of it (2026-10-13):* (b) is built: `COARSE_BELOW_S = 2` in
`model.js`, and the note names the rate step; `tools/check_page.py` sees it
at 0.6 s. The page's default became 2 s on 2026-10-14, so the note no
longer shows at the start.

**B9. Starting drawing.**
*Recommended:* the two blobs measured above, (4 Hz, 0 cyc/oct, 0 dB) and
(8 Hz, 1 cyc/oct, −3 dB), so Play works at once; Reset returns to them and
Clear removes all blobs. The frequency range is 100–6400 Hz at 12 bands
per octave, as on the Spectrogram tab, and not a setting in v1.
*Changed (2026-10-06, Cho):* the tab starts from one blob near the origin
in the upper-right quadrant, (2 Hz, 0.5 cyc/oct, 0 dB); it fits the default
depth on every carrier and seed 1–3. The measurements here and in
`bands.md` keep B9's two blobs (`sonore_sketch.draw_modulation.B9_ITEMS`).

*What came of it (2026-10-13):* built as changed: `EXAMPLE_ITEMS` in
`model.js` and `draw_modulation.py`, with Reset and Clear;
`test_the_page_starts_from_the_same_example` checks the two halves agree.
The page also starts with one band (2 octaves wide at 500 Hz,
`EXAMPLE_BAND`, from `bands.md`). The review found the example fits depth
0.2 for seeds 1–3 at every duration it tried, 0.5 to 30 s, on sonore
0.11.0.

## Order of work

After the decisions, each a PR for Cho:

1. The Blobs primitive on a silent Modulation tab: the plane, its axes,
   adding, dragging, handles, undo, the picture from the page's own
   formula, with JavaScript tests and a test against `from_blobs`.
2. `blobs.py` (2026-12-30: now `draw_modulation.py`, renamed 2026-10-20) and its tests, the side panel's sound settings, playback,
   the depth message, and the page check (`tools/check_page.py`) adding a
   blob and hearing it.
3. The measured modulation spectrum below the plane, and iterations with
   their progress note.

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its sources,
and sonore 0.11.0, given only the document and what it cites, and reran
`tools/measure_draw_modulation.py`. This is still Claude checking Claude
and does not replace review by Cho. It also confirmed, among others,
`from_blobs`'s symmetrization against model.js, the grid, B-M3's 0.342 and
0.252, B8's note, and the picking order; 45 Python and 11 JS tests pass.

Fixed in this document:

- B3's harmonic contrast leaves out |rate| < 1 Hz, not rate 0 alone; with
  rate 0 alone it is 8–9 dB. Answered by B3's 2026-12-30 line.
- B5's rejected silent lowering is partly built (`NEAR_MISS`). Answered by
  B5's 2026-10-13 line; the question was #141, and Cho kept it (B5's
  later 2026-12-30 line).
- The 0.005 margin's stated reason is wrong; the depth that fits does not
  move with the depth asked. Answered by B5's 2026-12-30 line (the
  `tab.js` comment is corrected in the same pull request).
- Iterations cost 20–50 times the plain tones time, not about the number
  of iterations. Answered by B4's 2026-12-30 line, with the worst case.
- B4's "the page cannot count iterations" and B6's "adds 1" are not what
  was built. Answered by B4's 2026-10-14 and B6's 2026-10-17 lines.
- B-M2's search box is about the blob's width, so its table passes by
  construction. Answered by the dated note under B-M2, which points to the
  test.
- Numbers that moved on 0.11.0 and the stale "sonore 0.5.0" label.
  Answered by the dated notes under "How the claims are verified", B-M1,
  B-M2, B-M4, B3, and B4.
- `to_sound`'s carrier argument, the data model's missing `f0` and
  `bands`, and the old `blobs.py` name. Answered by dated notes in "What
  sonore provides", "Data model", and "Order of work".

Filed as issues:

- On the harmonic carrier the measured picture is scaled to a peak below
  1 Hz that the plane does not show (11–15 dB). Issue #139; B7's
  2026-12-30 line states the finding.
  (2026-12-30, later: fixed in #139; the picture's peak is taken over
  rates of 1 Hz and up, the ones the plane shows.)

The headings of B-M1, B-M2, and B-M3 were reworded on 2026-12-30 to say
what each measures; they read "Speed: fine behind Play without iterations;
iterations are slow", "The energy lands where the blob is, at the grid's
resolution", and "Depth: the default fits; much deeper does not".

Not taken up: none.

## References

- sonore: `src/sonore/views/modulation.py` (`ModulationBlob`,
  `ModulationSpectrum.from_blobs`, `to_sound`, `octave`), and its design
  note `docs/design/views/modulation-targets.md` (C2, C6, C7).
- `../app.md` ("Candidate tabs", "Drawing primitives", M1).
- `draw_spectrogram.md` (the Spectrogram tab, whose page structure this follows).
