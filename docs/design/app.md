# A drawing front end for sonore

A design for a web page where you draw on a picture of sound and hear the
result: formant tracks over a time-frequency grid (TrackDraw), a painted
spectrogram, blobs on a modulation spectrum, and other views as they come.
Each tab is one of sonore's ways back to sound, given a point-and-click
surface. sonore does the synthesis; this project is only the interface.

Status: accepted. Proposed 2026-10-04, replacing the TrackDraw-only
proposal of 2026-10-03, which is now the Tracks tab (`tabs/draw_speech.md`).
Cho merged it on 2026-10-05 (TrackDraw PR #3), which accepts the
recommendations below, and the name is settled (D1). As of 2026-10-06
every step of the order of work is built: the shell and all five tabs,
each with its own design document in `tabs/`.
(2026-12-30: the page now has 12 tabs, `TABS` in `app/document.js` and the
README's table of tabs; the seven added since are listed under "Order of
work".)

Open issues: #112, #113, #114, #115, #116, #117, #118, #119, #120, #121, #122, #123, #136, #143, #145.

This project is AI-assisted: the documents and the scripts in `tools/` were
drafted by Claude (Claude Code) for Cho to review.

## In short

sonore has several views of a sound (a spectrogram, a modulation spectrum,
formant tracks) that each have a stated route back to sound, but each route
is a function call with arrays. Setting those arrays by drawing is easier
for someone who wants to hear an idea without writing code, and the
drawing ideas that started this (TrackDraw's formant tracks and blobs on a
modulation spectrum) need the same canvas, undo, playback, and saving.

What was built is one static web page with tabs, one tab per route back to
sound, where sonore runs under Pyodide in a background worker in the
browser and the page only draws and plays. The first five tabs were built
by 2026-10-06; the page now has 12. In one browser run on 2026-10-14
(sonore 0.7.0, D10), 10 s of sound took 1.0–2.7 s to make on six of the
seven tabs timed, and 63.5 s on Erase modulation; loading Python is the
main wait otherwise (M1), and each tab's starting sound is made ahead of time so it
plays while Python loads (D6).

## Terms

- **View**: what sonore shows of a sound, such as a spectrogram or a
  modulation spectrum.
- **Route back to sound**: a sonore function that makes a sound from a
  view (`to_sound`, or a synthesizer such as `klatt_synthesize`).
- **State**: a tab's drawing as plain data (JSON), what is saved in a file
  or a link.
- **Pyodide**: Python compiled to WebAssembly, so Python and sonore run
  inside the browser.
- **Web Worker**: a background thread in the browser, so drawing does not
  wait for synthesis.
- **Wheel**: the file format a Python package is installed from;
  **micropip** is Pyodide's installer that fetches packages from PyPI.
- **Modulation spectrum**: how a sound's spectrogram changes over time and
  across frequency, on axes of **rate** (Hz, how fast the envelope moves;
  signed for upward or downward sweeps) and **density** (cycles per
  octave, how close the ripples are in frequency).
- **Cold** and **warm** times: the first call (cold) and the median of the
  next three (warm), in seconds.
- **Synthesis server**: a native Python server that makes the sound in
  place of Pyodide (`server/synth_server.py`); built but off (D4).

## Why

Cho, 2026-10-04: "just an easy, visual, point-and-click way to play around
with different 'views' (in sonore sense) and hearing the results." sonore's
views are what you see of a sound (a spectrogram, a modulation spectrum,
formant tracks, an F0 contour). Several of them now have a stated route back
to sound (`philosophy.md`, "`synthesize` is exact; `to_sound` is a stated
route back"), but each route is a function call with arrays. Drawing is the
natural way to set those arrays. The two ideas that started this, TrackDraw
and drawing modulation-spectrum blobs, share most of what makes an app
hard: a canvas with axes, picking and dragging things on it, undo, play and
stop, a picture of the result, saving, and sharing. So they belong in one
app, as tabs. sonore's own modulation-targets design already says so:
"a GUI for drawing is left to TrackDraw, which would hand over the same
blob list or grid" (`docs/design/views/modulation-targets.md`, D1, accepted
2026-10-03).

It is a separate distribution from sonore because it needs a user interface
and has a different audience: people who want to hear an idea, not write
code (`philosophy.md`, "Heavy dependencies are optional").

## How the claims are verified

As in `tabs/draw_speech.md`: **[measure]** numbers come from a script in
`tools/` that runs sonore (it says so in its docstring); **[estimate]**
numbers give their basis. The native numbers here were measured on a
4-core Linux cloud container, Python 3.11.15, NumPy 2.4.6, with sonore's
main branch at commit 451f99a (it reports version 0.4.0, but holds
unreleased work, see M2).

## One tab, one route back to sound

Every tab has the same parts:

1. **A drawing surface** on the axes of one view, with its own tools.
2. **A state**: plain data, small enough to save as JSON and to put in a
   link.
3. **One sonore call** that turns the state into a `Sound`, run in a
   background worker.
4. **A picture of the result**, made by sonore from the sound that came
   out: its spectrogram always, and the tab's own view of it where that
   means something. The drawn target is shown beside what the sound
   actually has, so the reader can see where they differ (for a modulation
   spectrum, a noise carrier adds modulation of its own; `to_sound`'s docstring measures it).

The shell around the tabs is shared: play and stop, a level meter, the
waveform and spectrogram of the last result, A/B against a loaded
recording, undo, save and open, export WAV, and a progress note while sonore
loads.

### Candidate tabs

In order of rising abstraction: parameters of a voice, then the spectrogram,
then the modulation spectrum (a transform of the spectrogram's envelope).

| Tab | You draw | sonore call | In sonore 0.4.0? |
|---|---|---|---|
| **Tracks** (TrackDraw) | F1–F5, F0, AV, bandwidths as tracks over time, optionally over a recording's spectrogram | `so.klatt_synthesize`; sine-wave speech by a new function (`tabs/draw_speech.md`, D6) | Yes |
| **Painted spectrogram** | Level painted on time × log-frequency | `so.ripple_sound(pattern, ...)` with the painting as `pattern(t, x)` | Yes |
| **Spectrogram mask** | A mask painted over a recording's spectrogram (erase a band, a moment, a harmonic) | `(stft * mask).to_sound()`, least squares (`GaborFrame`) | Yes |
| **Modulation blobs** | Gaussian blobs on rate (Hz, signed) × density (cycles/octave): center, two widths, level; carrier, depth, seed | `ModulationSpectrum.from_blobs(...).to_sound(carrier=...)` | No: on sonore's main branch, unreleased |
| **Edit a modulation spectrum** | A gain mask painted on a recording's modulation spectrum | `spectrum.with_gain(g).to_sound(carrier=recording, iterations=n)` | No: same |

Further ideas, not proposed for now: an F0 contour drawn over a recording and
resynthesized with WORLD (`world_synthesize`); a long-term spectrum drawn as
a curve (`Spectrum.to_sound`); parametric moving ripples with sliders
(`Ripple`, `DynamicRipple`); texture statistics (too slow to be interactive,
about 0.4 s per iteration per second of sound by `texture.synthesize`'s
docstring).

*Since then (2026-12-30):* the ideas above that are not built are now held
in issues, not here. The table's last column describes sonore 0.4.0; the
page now pins `sonore>=0.11,<0.12` (`pyproject.toml`), which has every
call in the table. Built: all five tabs above, under the names Draw speech
(Tracks), Draw spectrogram (Painted), Erase spectrogram (Mask), Draw
modulation (Blobs), and Erase modulation (Edit); texture statistics, as
Match a texture (2026-10-28), slower than the other tabs as predicted
(its time under Pyodide is #123). Not built, with the issue that holds each:
sine-wave speech on the Tracks tab, #112; a long-term spectrum drawn as a
curve, #121; parametric moving ripples, #122. The F0 contour resynthesized
with WORLD is #143; Draw a voice draws a pitch line but makes the
voice with `source_filter_synthesize`, not WORLD over a recording. Tab
ideas raised later are #113 and #114 (a recording as carrier, looping),
#116 (an FM synthesizer), and #117–#120 (Shepard tones, a morph between two
sounds, pitch from noise, the differences between the ears).

## Measurements

**M1. Synthesis and load times under Pyodide.**
[measure] Cho's run of `tools/measure_pyodide_latency.py` (2026-10-03,
Pyodide 314.0.7, details in `tabs/draw_speech.md`, M6): 1 s of Klatt speech in
0.13–0.22 s and 3 s in 0.36–0.48 s, but 16 s to load on a first visit and
9 s on a reload, of which about 4 s is `import sonore` each time.
[measure] 2026-10-13, `tools/measure_load.py` on a GitHub Actions runner
(fast network, same profile reopened between visits): about 5.7 s on every
visit before this change and 5.2 s after it (loading only NumPy, SciPy, and
sonore's wheel, not micropip and sonore's matplotlib and soundfile); first
and later visits differ by under a second there, so the wait is starting
Python, not downloading. Split: Pyodide 1.1 s, packages 1.1 s (unpacking and
compiling their WebAssembly, which the HTTP cache does not keep), `import
sonore` 3.0 s, nearly all of it SciPy's `scipy.signal` (0.74 of 0.86 s
natively), which sonore needs.
(2026-12-30: the page now loads Pyodide 314.0.8, `PYODIDE_VERSION` in
`app/worker.js`; the review's rerun of `python -X importtime -c "import
sonore"` on sonore 0.11.0 put 76–80% of the import in `scipy.signal`.)

**M2. Native times of the other tabs' calls, up to 10 s.**
[measure] `tools/measure_tab_synthesis.py` and
`tools/measure_pyodide_latency.py --native`, 16 kHz, cold (first call)
and warm (median of the next three), sonore's main branch at 451f99a:

| Case | 1 s cold | 1 s warm | 3 s cold | 3 s warm | 10 s cold | 10 s warm |
|---|---|---|---|---|---|---|
| Klatt, drawn tracks | 0.086 s | 0.075 s | 0.277 s | 0.278 s | 0.936 s | 0.920 s |
| Painted envelope (`ripple_sound`) | 0.020 s | 0.018 s | 0.058 s | 0.057 s | 0.531 s | 0.375 s |
| Spectrogram mask (`GaborFrame`) | 0.011 s | 0.010 s | 0.028 s | 0.030 s | 0.100 s | 0.101 s |
| Blobs on tones | 0.144 s | 0.064 s | 0.456 s | 0.171 s | 1.526 s | 0.684 s |
| Blobs on noise | 0.269 s | 0.184 s | 0.415 s | 0.393 s | 1.777 s | 1.163 s |

Every call grows roughly in proportion to the duration. Under Pyodide, 3 s
of Klatt speech took 0.36–0.48 s (M1) against 0.28 s here, a factor of
about 1.3–1.7 [estimate: one call, two different machines]. By that
factor, 10 s would take about 1.2–1.6 s for Klatt and up to about 3 s for
blobs on noise, cold. That is fine behind a Play button, but too slow to
play automatically after every stroke (D10). The Pyodide script now also
times 10 s, so Cho can replace this estimate by re-running it.

*Corrections (2026-12-30):* M2's headline (until 2026-12-30, "The other tabs' calls
are as fast or faster, natively, up to 10 s") and two of its sentences say more than its table shows. (1) The other calls are within about 2 times of
Klatt, not all as fast or faster: at 10 s cold, blobs on tones take
1.526 s and blobs on noise 1.777 s against Klatt's 0.936 s (1.6 and 1.9
times), and at 1 s blobs on noise take 0.269 s against 0.086 s (3.1
times); painted and mask are faster. (2) Time is not proportional to
duration for every call: painted goes from 0.020 s at 1 s to 0.531 s at
10 s (26.5 times for 10 times the duration); Klatt and the mask are close
to proportional. (3) The table has no row for the Edit tab (`with_gain`
then `to_sound` with iterations), so it does not cover every tab. (4) The
factor of 1.3–1.7 did not carry over to the tabs as built: the browser
times measured since (D10, 2026-10-14) give Erase spectrogram 2.7 s at
10 s against the mask benchmark's 0.100 s natively, and Draw spectrogram
1.4 s against painted's 0.531 s. The tabs make heavier calls than the
benchmarks (Erase spectrogram's starting state is a syllable train with a
256 x 256 erasure grid and a 0.032 s window, `app/examples/erase_spectrogram.json`,
against the benchmark's noise at an n_fft of 512), so the benchmarks did not
represent the tabs. Use D10's table for browser times. (5) Both scripts
have changed or aged since the table: `tools/measure_tab_synthesis.py` now
passes the noise carrier as a Sound (sonore 0.8), and its rerun on sonore
0.11.0 gives blobs on noise 2.466 s cold at 10 s; `tools/measure_pyodide_latency.py`
still installs sonore 0.4.0 with micropip and its matplotlib, which is not
how the page loads, so re-running it would not time the current page.

## Proposed design

### Layout (sketch)

```
┌ Tracks │ Painted │ Mask │ Blobs │ Edit ───────────────────── ▶ ■  ⤓ ⟲ ┐
│                                                              │ tools    │
│      drawing surface (the tab's view, with its axes)         │ for this │
│                                                              │ tab      │
├──────────────────────────────────────────────────────────────┤          │
│ result: waveform and spectrogram, and the tab's view of it   │ carrier, │
│ measured from the sound (drawn target vs what came out)      │ seed ... │
└──────────────────────────────────────────────────────────────┴──────────┘
```

Each tab keeps its own state when you switch away, so you can move between
them and come back. A loaded recording is shared: it can be the background
for Tracks, the carrier for Blobs, the source for Edit and Mask.

### Duration

The duration is a setting of the whole page, from a fraction of a second
up to a limit (D10), shown on the time axis of every tab. Lengthening or
shortening it stretches what is drawn: track breakpoints and painted
columns scale with it, as the paper's `dur` did (exactly for breakpoints,
`tabs/draw_speech.md`, C3), and a modulation spectrum is redrawn on the new grid
(`from_blobs` takes the duration). A tab over a recording takes the
recording's length, up to the same limit.

### Drawing primitives

Tabs are built from three primitives. They are the only drawing code, so
each one is worth getting right once:

- **Tracks**: a value over time, as breakpoints (point, line, and freehand
  tools; `tabs/draw_speech.md`, D4 and D10).
- **Blobs**: shapes on a plane, placed, dragged, resized by handles, deleted.
  Each blob is a `ModulationBlob` (rate, density, two widths, level).
- **Paint**: a grid painted with a brush (size, softness, add or erase),
  for the painted spectrogram, the spectrogram mask, and the modulation gain
  mask.

### Architecture

- A static page (HTML, CSS, and JavaScript) for drawing and playback, on SVG
  or canvas; Web Audio plays the samples. Hosted on GitHub Pages; works on
  a tablet with a pen. (2026-12-30: a design aim, not tested. The drawing
  surfaces take pointer events with `touch-action: none` in
  `app/style.css`, but `tools/check_page.py` sends no touch or pen input.)
- Pyodide and sonore in a Web Worker, so drawing never waits on synthesis.
  The page sends a tab's state; the worker returns samples and pictures.
- A small Python package with one function per tab, `state -> Sound`, that
  runs both in the worker and in a notebook, so a saved drawing gives the
  same sound in Python. Tested with `python -m pytest` against sonore
  directly. (2026-12-30: what is tested is the same Python code run
  natively: `tests/test_fingerprints.py` compares it with a stored fixture,
  and CI's `tools/check_page.py` uses the local engine, which is native
  Python. No test compares the samples Pyodide makes with native ones;
  that is #136.)
- Drawing can start before sonore has loaded; the first Play waits for it
  and says so.

## Decisions

**D1. Name and repository.**
The name should say what the app is. It is no longer only about tracks.
Options:
(a) keep **TrackDraw** for the whole app, for its history and the link to
Assmann et al. (1994), with "Tracks" as one tab;
(b) a name that ties it to sonore, such as **sonore-sketch** (import
`sonore_sketch`, page "sonore-sketch"): it says it is the drawing front end
of sonore;
(c) a name of its own, such as **Soundsketch** or **Drawn Sound**.
For the repository: rename `choyun1/TrackDraw`, which keeps the 2016 history
and the MIT license with Daniel R Guest as co-author (GitHub redirects the
old URL), or start a new repository and keep TrackDraw as it is.
*Recommended:* (b), with the repository renamed. The app is sonore's views
made drawable, so the name should point there, and renaming keeps the
history. The Tracks tab keeps the TrackDraw name and credits Assmann et
al. *Decided (2026-10-05):* (b), as a new repository,
`choyun1/sonore-sketch`, which carries TrackDraw's history and license;
`choyun1/TrackDraw` stays as it was. None of the four names (`sonore-sketch`, `soundsketch`,
`trackdraw`, `drawn-sound`) was taken on PyPI on 2026-10-04; GitHub was not
searched.
*What came of it (2026-10-05):* built as decided: the repository
`choyun1/sonore-sketch`, the package `sonore_sketch` (`src/sonore_sketch/`,
`pyproject.toml`), and the Tracks tab, now named Draw speech, credits
Assmann et al. (1994) in the README.

**D2. The tab model.**
(a) one app with tabs sharing a shell, state, and recording, as above;
(b) separate small pages, one per idea, sharing a library.
*Recommended:* (a). It is what Cho described. The shared parts (canvas,
primitives, worker, playback, save) are most of the work, and one loaded
recording can be heard through every view.
*What came of it (2026-10-06):* built as (a): one page whose tabs share
the shell, the page's duration, and a loaded recording (`app/main.js`,
`app/document.js`). It held five tabs on 2026-10-06 and holds 12 now
(`TABS` in `app/document.js`). `python tools/check_page.py` drives every
tab in headless Chromium in CI.

**D3. Platform.**
A static browser page (recommended), a desktop app, or notebook widgets.
*Recommended:* the browser page, now with evidence: M1 shows synthesis is
fast enough under Pyodide. The weak point is load time (D6).
*What came of it (2026-10-06):* built as a static page with no build step
(`app/`), hosted on GitHub Pages; load time is still the weak point (D6).

**D4. Where synthesis runs.**
sonore under Pyodide (recommended: one copy of every formula, as Cho
prefers), or JavaScript ports of each route. With several tabs, a port
would mean several second copies, so the case for Pyodide is stronger than
for Tracks alone.
*What came of it (2026-10-06):* built as recommended: sonore runs under
Pyodide in a Web Worker (`app/worker.js`), and the page holds no signal
processing of its own.
*Since then (2026-12-30):* a third option, which these options left out,
has been built: a native synthesis server (`server/synth_server.py`,
added 2026-10-14), which the page asks first when one is set and which
answers without Pyodide's load wait and at native speed (`app/engine.js`,
lines 1–7). Its costs are hosting it, recordings leaving the visitor's
machine, and no use offline. It is off: `SYNTH_SERVER = ""` in
`app/engine.js`. Whether to turn it on or take it out is #115.

**D5. Which sonore, and when.**
The Blobs and Edit tabs need `ModulationSpectrum.from_blobs`, `with_gain`,
and `to_sound`, which are on sonore's main branch but not in a release
(sonore's CHANGELOG, "Unreleased"). The page installs sonore from PyPI with
micropip, so those tabs need a release (0.5.0, by sonore's versioning rule
for new behavior).
*Recommended:* pin `sonore>=0.5,<0.6` once 0.5.0 exists, and build Tracks,
Painted, and Mask on 0.4.0 until then. Each upgrade is a PR that bumps the
pin and re-runs the tests comparing the app's samples with Python's.
Whether sonore's README links to the app is a sonore PR and Cho's call.
*What came of it (2026-10-06):* the first three tabs were built on sonore
0.4.0 and the modulation tabs once sonore 0.5.0 was out (their documents,
`tabs/draw_modulation.md` and `tabs/erase_modulation.md`, measure on
0.5.0). The pin has moved with each release since, and is now
`sonore>=0.11,<0.12` (`pyproject.toml`).
*Corrections (2026-12-30):* (1) The page no longer installs sonore from
PyPI with micropip: since 2026-10-13 (M1) the worker loads NumPy, SciPy,
and sonore's wheel with `pyodide.loadPackage` (`app/worker.js`, line 119).
(2) No test compares the page's samples with Python's. The tests run the
same Python natively: `tests/test_fingerprints.py` against a stored
fixture, and `tools/check_page.py` in CI with the local engine, which only
checks that a sound of the right rate came back. A test of Pyodide's
samples against native ones is #136.

**D6. Load time.**
M1: 16 s on a first visit, 9 s on a reload, about 4 s of it `import sonore`.
(a) accept it, show progress, and let drawing start at once;
(b) also make `import sonore` lighter (defer scipy and matplotlib until a
function needs them; a sonore PR, after profiling);
(c) load only what each tab needs.
*Recommended:* (a) now and (b) after a profile shows where the 4 s goes
(inferred, not profiled: probably scipy and matplotlib). (c) only if (b) is
not enough.
*Since then (2026-10-13):* the profile (M1) shows matplotlib is not imported
at all and the import is `scipy.signal`, so (b) has little to gain. The
worker now loads only NumPy, SciPy, and sonore's wheel (about 0.5 s less on
every visit). What is left, about 5 s on a fast machine, is paid on every
visit; only a Pyodide memory snapshot saved in the browser could skip it.
*Tried (2026-10-13, `tools/try_snapshot.py` on a GitHub Actions runner,
Pyodide 314.0.7):* a snapshot taken after loading NumPy, SciPy, and sonore is
refused by Pyodide itself ("Unexpected hiwire entry at index 6"), with or
without a serializer, so the 1.3 s of packages and 3.7 s of imports cannot
be skipped this way. A snapshot taken right after Pyodide starts works: 31.5
MB in Cache Storage, read in 0.1 s, Pyodide ready in 0.33 s instead of
1.5 s, then packages and imports as before; about 1.2 s saved of 7 s to the
first sound (timed on the page's thread, so slower than the worker). Not
adopted: about a sixth of the wait, for a private Pyodide option
(`_makeSnapshot`, `_loadSnapshot`) that can change with any upgrade and 31
MB stored per visitor. Re-run the script after a Pyodide upgrade.
*What came of it (2026-10-13):* (a) is built (drawing starts at once, and
a progress note shows while sonore loads), and the lighter load described
under "Since then" above; (b) was dropped by the profile, (c) not built.
*Since then (2026-12-30):* the wait for the first sound is no longer paid
on each visit, contrary to "only a Pyodide memory snapshot ... could skip
it" above. Since 2026-10-14 each tab's starting sound is made ahead of
time (`tools/make_examples.py`, `app/examples/`) and plays while Python
loads, and a synthesis server would skip the load altogether (D4, #115).
On the review's 4-core container, `python tools/measure_load.py` gave
"playable in" 0.9–1.8 s and "ready in" 27–35 s over three visits (that
machine is about 5 times slower than the GitHub runner above). The
snapshot result still holds on Pyodide 314.0.8: a rerun of
`tools/try_snapshot.py` gives the same refusal of the full snapshot and a
working 31.5 MB boot snapshot.
*Since then (2026-12-31):* about 2 s of the wait for the visitor's own
drawings is gone on later visits (median 7.65 s to 5.4 s in headless
Chromium, `startup.md`, S2): the page ships its Python modules compiled,
because Pyodide's packages hold only source and compiling it was 2.6 s of a
4.6 s import (`startup.md`, B1).

**D7. Which tabs, in which order.**
*Recommended:* in order of rising abstraction, as Cho asked (2026-10-04):
Tracks, then the two spectrogram tabs (Painted, Mask), then the two
modulation tabs (Blobs, Edit). This also suits sonore's releases: Tracks,
Painted, and Mask need only 0.4.0, and by the time the modulation tabs are
reached, 0.5.0 can be out (D5). Painted and Mask share the Paint
primitive. Edit is last because it combines a recording, a view, and a
painted mask.
*What came of it (2026-10-06):* built in this order, as Draw speech, Draw
spectrogram, Erase spectrogram, Draw modulation, and Erase modulation. The
tabs added since are listed under "Order of work".

**D8. Sharing.**
A drawing small enough to fit in a link (`#state=...`) can be sent to a
student or a colleague and opens as drawn. Recordings cannot go in a link.
*Recommended:* links for drawings without recordings in v1, since a
Tracks or Blobs state is a few hundred bytes [estimate: about 13 tracks of
about 5 breakpoints, or a few blobs]. Recordings stay local files.

A link can also name only a tab, `#tab=draw-speech` (or `draw-spectrogram`,
`erase-spectrogram`, `draw-modulation`, `erase-modulation`), which opens
the page's example on that tab; the README's screenshots link this way
(2026-10-13).
*What came of it (2026-10-13):* links are built (`#state=` by
`encodeState` in `app/share.js`), and recordings are kept out of them
(`forLink` in `app/document.js`); old ids keep opening (`OLD_TAB_IDS`).
*Corrections (2026-12-30):* (1) A link is about 10.8 kB, not a few hundred
bytes. It carries the whole page except the recording, every tab's state,
not only the tab shown (`linked = () => forLink(saved())` in
`app/main.js`). Encoding the starting page with `forLink` and
`encodeState` (the review's `docs/design/reviews/2026-12-30/app/linksize.mjs`,
sonore 0.11.0) gave 10,751 characters opened on Draw speech and 10,803 on
Draw modulation, from 8,063 and 8,102 bytes of JSON; Draw spectrogram's
part alone is 2,984 bytes. The size grows with each tab added. Whether a
link should carry only the tab shown is not decided. (2) `#tab=` now
takes 12 names, `TAB_NAMES` in `app/share.js` (for example `draw-a-voice`
and `match-a-texture`), not the five above.
*What came of it (2026-12-30, later):* Cho chose that a link carry only the
tab shown (#142, "all as recommended"). `forLink` now keeps the tab shown
and any tab whose sound it takes as its source (and theirs); the other
tabs open at their defaults, Draw speech's word stretched to the
duration. The starting page's link opened on Draw speech is now 1,183
characters (887 bytes of JSON), on Draw modulation 490, on Draw
spectrogram 4,142 (`encodeState` on `forLink(defaultPage(tab))`, Node,
2026-12-30; `tests/js/erase_modulation.test.mjs` checks what a link keeps
and that it opens). A saved file still holds every tab.

**D9. Generality.**
Build the three primitives and the tab contract, and nothing more general
("add generality when an experiment needs it"). A new tab is a new state, a
new sonore call, and a choice of primitives.
*What came of it (2026-10-06):* the three primitives and the tab contract
were built for the first five tabs. Later tabs added surfaces of their own
where a view needed one (bars on Draw harmonics, a path seen from above on
Draw path), each recorded in its own document in `tabs/`.

**D10. Longest duration.**
Cho, 2026-10-04: let the user lengthen the sound, "up to some reasonable
computational limit, maybe up to like 10 sec?".
(a) 10 s for every tab;
(b) a limit per tab, set by its own speed;
(c) no fixed limit, with a warning above a measured time.
*Recommended:* (a), 10 s everywhere. It is one rule to explain, and M2
puts every tab's 10 s synthesis at roughly 1–3 s in the browser
[estimate]. Below about 3 s, sound plays automatically when a stroke ends.
Above that, it plays on Play, and a progress note shows while it is made.
The limit is one constant, so it can change after measuring in the browser.
*What came of it (2026-10-14):* built as (a), first at 10 s and then, by
Cho's call below, at 30 s (`MAX_DURATION = 30` in the page,
`MAX_RECORDING_S = 30` for recordings, "(max 30)" on the page).
*Corrections (2026-12-30):* (1) Recommendation (a) was made without timing
the Edit tab: M2 has no row for it (see M2's corrections), so "every tab's
10 s synthesis at roughly 1–3 s" did not cover it. The browser table below
supersedes the estimate, with Erase modulation at 63.5 s for 10 s. (2) A
sound of 3 s or less plays when a stroke ends only if the Auto-play box is
checked (`AUTOPLAY_MAX_S = 3` and `ui.autoplay.checked` in `app/main.js`).

Cho, 2026-10-14: raised to **30 s on every tab**, and said on the page
("(max 30)" beside the duration) and in the README. Measured in headless
Chromium with Pyodide 314.0.7 and sonore 0.7.0, each tab's starting
drawing: synthesis alone, and from Play to the sound made (the gap is the
pictures measured from the result):

| Tab | 10 s, synthesis | 30 s, synthesis | 30 s, Play to sound |
|---|---|---|---|
| Draw speech | 1.0 s | 2.9 s | 3.4 s |
| Draw spectrogram | 1.4 s | 4.8 s | 5.2 s |
| Erase spectrogram | 2.7 s | 7.7 s | 8.0 s |
| Draw modulation | 1.8 s | 6.5 s | 20.5 s |
| Erase modulation (5 iterations) | 63.5 s | 176 s | 188 s |
| Draw path | 2.0 s | 6.1 s | 6.6 s |
| Scatter events | 2.6 s | 8.2 s | 8.6 s |

Time grows about linearly with duration. Erase modulation is the outlier:
its iterations make it about 3 minutes at 30 s; fewer iterations make it
faster.
(2026-12-30: this table names no script. None of the committed scripts
that run Chromium (`check_page`, `make_screenshots`, `measure_load`,
`measure_pyodide_latency`, `time_draw_harmonics`, `try_snapshot`) times
these tabs from Play to sound, so the table is a one-off run whose method
and machine are not recorded and cannot be reproduced as written. Its
30 s to 10 s ratios are 2.8–3.6 on every tab, which fits "about
linearly". The page now loads Pyodide 314.0.8.)

So that a long wait is not a mystery (Cho, 2026-10-14): the progress bar
over the tab's figure says which step is running ("Iteration 2 of 5… 45% ·
31 s so far, about 38 s left"; each tab's `steps` yields the fraction done
with what comes next), "Made … in" counts the whole wait, and the Erase
modulation tab opens with a "Be advised" note that it is slow.

**Starting duration** (Cho, 2026-10-14): Draw speech starts at 0.6 s, the
length of its spoken "sonore"; every other tab starts at 2 s
(`START_DURATION`, app/document.js). The duration is the page's, shared by
the tabs, so it follows the tab shown only while the page is untouched:
once anything is drawn or set, switching tabs keeps it. Reset goes back to
the tab's own starting duration. On the other tabs the Draw speech word is
stretched to 2 s, as any change of duration stretches every tab's drawing,
so 0.6 s gives it back as it was spoken.
(2026-12-30: Reset now goes back to the page as a file or link last opened
it, or else to the tab's starting page, per the comment above `opened` in
`app/main.js`. Stretching the word to 2 s and back to 0.6 s gives it back
exactly: the review's one-off Node script found a largest difference of
0.)

The Tracks tab's own decisions (scope, track model, file format, sine-wave
speech upstream, drawing interaction) are in `tabs/draw_speech.md`.
The Painted tab's and the Paint primitive's decisions are in
`tabs/draw_spectrogram.md`.
The Draw modulation tab's and the Blobs primitive's decisions are in
`tabs/draw_modulation.md`, the Erase modulation tab's in `tabs/erase_modulation.md`, and the
Erase spectrogram (Mask) tab's in `tabs/erase_spectrogram.md`.

## Order of work

After the decisions, each step a PR for Cho:

1. Repository and name (D1): README with credits, license, a package
   pinning sonore (D5), `python -m pytest` running.
2. The shell: tabs, the duration setting, the worker with Pyodide and
   sonore, playback, the result picture, save, and open, load progress
   (D2–D4, D6, D10).
3. The Tracks tab (`tabs/draw_speech.md`, its order of work).
4. The Paint primitive, then the Painted and Mask tabs.
5. The Blobs primitive and tab, once sonore 0.5.0 is released (D5).
6. Edit a modulation spectrum.

*What came of it (2026-12-30):* steps 1–6 were built by 2026-10-06, the
Blobs and Edit tabs as Draw modulation and Erase modulation. Seven tabs
were added since, each from its own design document in `tabs/`: Draw path
and Scatter events (2026-10-14), Quilt a sound (2026-10-17), Match a
texture, Draw a voice, and Draw a room (2026-10-28), and Draw harmonics
(2026-12-22), dates from `git log`. Work not started is held in issues,
not in this list: #112 (sine-wave speech), #113 (a recording as carrier
on Draw modulation), #114 (loop playback), #115 (the synthesis server),
#116 (an FM synthesizer tab), #117–#122 (tab ideas: Shepard tones, a morph
between two sounds, pitch from noise, the differences between the ears, a
long-term spectrum, moving ripples), and #123 (timing Match a texture and
Draw a voice under Pyodide).

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its sources,
and sonore 0.11.0, given only the document and what it cites. This is
still Claude checking Claude and does not replace review by Cho. The
review confirmed M1's load and synthesis ranges against
`docs/design/measurements/pyodide-2026-10-03.json`, M2's arithmetic, the
snapshot result in D6, the 30 s limit, the starting durations, the
quotations, and the Assmann et al. (1994) citation.

Fixed in this document:

- A link is about 10.8 kB, not a few hundred bytes, because it carries the
  whole page (D8, correction 1).
- "Every tab at roughly 1–3 s" rested on a table without the Edit tab (D10,
  correction 1; M2, correction 3).
- M2's headline and its proportionality sentence contradict its own table
  (M2, corrections 1 and 2).
- The native-to-browser factor did not carry over to the built tabs, and
  M2 did not point to D10's browser times (M2, correction 4).
- D10's browser table names no script (the dated note under the table).
- The synthesis server and the sounds made ahead of time were left out of
  D4 and D6 (D4 and D6, "Since then (2026-12-30)"; whether the server goes
  on is #115).
- Out-of-date text: five tabs (the status note, "Candidate tabs" and
  "Order of work" notes), micropip and the 0.5 pin (D5, correction 1), the
  `#tab=` names (D8, correction 2), automatic play (D10, correction 2),
  Reset (the note under "Starting duration"), Pyodide 314.0.8 (notes under
  M1 and D10), the changed scripts (M2, correction 5), and the tablet with
  a pen (the note under Architecture).

Filed as issues:

- No test compares the page's samples under Pyodide with Python's: #136.
  Until it exists, D5 (correction 2) and the note under Architecture say
  what is tested instead.

Not taken up:

- None. Whether a link should carry only the tab shown (D8) was asked and
  answered on 2026-12-30: it does (#142).

## References

- Assmann, P., Ballard, W., Bornstein, L., & Paschall, D. (1994).
  Track-Draw: A graphical interface for controlling the parameters of a
  speech synthesizer. *Behavior Research Methods, Instruments, & Computers*,
  26(4), 431–436. doi:10.3758/BF03204661.
- sonore: `docs/design/philosophy.md`,
  `docs/design/views/modulation-targets.md`, `CHANGELOG.md` (Unreleased),
  `src/sonore/views/modulation.py`, `src/sonore/sources/ripples.py`,
  `src/sonore/frames/gabor.py`.
- Further references for each tab are in its own document.
