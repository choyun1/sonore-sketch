# The Draw harmonics tab

This is the design of a twelfth tab, Draw harmonics. It makes a steady harmonic complex
with a slider for the level of each harmonic, set as one would
set a graphic equalizer. A slider pulled down makes its harmonic quieter. With
the first three pulled to the bottom the pitch should stay where it
was (the missing fundamental), and with only the odd harmonics left
the tone should sound hollow [untested: textbook effects, not checked by a listener on this tab]. The sound comes from
`so.harmonic_complex`.

Status: built (see "As built" at the end). First proposed as "Equalize harmonics",
renamed Draw harmonics by Cho (H1), since "equalize" also reads as "make
equal". Cho asked for this on 2026-12-22 ("just
changing a harmonic complex's spectrum, like you'd do on an equalizer").
The same day Cho asked for three changes to the first draft: no jump in
loudness when the phase changes (H6 now plays the tab at one RMS), a schwa
as the starting shape (H5), and instrument shapes: clarinet, violin,
trumpet, flute, and a typical organ diapason (H5, Q6). The decisions below
(H1-H11) were all accepted as recommended on 2026-12-22, with the name
changed in H1.

This project is AI-assisted: the document, `tools/measure_draw_harmonics.py`
and `tools/measure_instrument_spectra.py` were drafted by Claude (Claude Code), for Cho to review.

Open issues: #114.

## In short

Research on pitch and timbre often starts from a harmonic complex whose
spectrum is changed: harmonics taken away, levels tilted, one harmonic
boosted. None of the page's other tabs lets someone set the level of each
harmonic of a steady tone directly, and changing a complex's starting
phases changes its peak, which would make the page's usual peak scaling
change its loudness.

What was built: a tab, Draw harmonics, with one bar per harmonic (up to
64) whose height is that harmonic's level from 0 to -60 dB or off, an F0
from 50 to 2000 Hz, a Shape menu (a schwa, four instruments measured from
recordings, an organ diapason from a paper, and textbook shapes), and
sonore's six phase presets. The sound is made by `so.harmonic_complex` and
played at one RMS, -22.07 dBFS, rather than at a peak of -1 dBFS, so the
phases and levels do not change how loud it plays.

## Terms

- **Harmonic complex:** a sum of sine waves at whole-number multiples of
  one frequency, the F0.
- **F0:** the fundamental frequency, in Hz; the nth harmonic is at n times F0.
- **Missing fundamental:** a harmonic complex without its lowest
  harmonics, still heard at the pitch of the F0.
- **dBFS:** decibels relative to digital full scale (a sample value of 1).
- **RMS:** root mean square, the average level of a signal.
- **Crest factor:** a signal's peak over its RMS, in dB.
- **Starting phases:** where in its cycle each harmonic starts; cosine,
  sine, alternating, random, and Schroeder (Schroeder, 1970) are sonore's presets.
- **Schwa:** the neutral vowel, as in the first sound of "about".
- **Formant (F1-F5):** a resonance of the vocal tract, a peak in a vowel's
  spectrum, in Hz.
- **Diapason:** the principal family of organ stops, the organ's typical sound.
- **Nyquist frequency:** half the sampling rate; nothing above it can be
  represented (8 kHz at the page's 16 kHz).

## Why

The harmonic complex is a common stimulus in pitch and timbre research,
and one of the first things done with one is to change its spectrum:
take harmonics away, tilt the levels, boost one harmonic, and hear it pop
out. None of the eleven tabs does this simply. The nearest is Draw a voice,
and it differs in three ways:

- Draw a voice's filter is a curve over **frequency**, fixed while the
  pitch moves, as a vocal tract is. Here each slider belongs to a
  **harmonic number**: change the F0 and every harmonic keeps its level,
  so the shape of the spectrum moves with the pitch.
- Draw a voice changes over time (a pitch line, curves at moments). Here
  nothing changes over time: one F0, one set of levels, for the whole
  sound.
- Draw a voice has breathiness and noise. Here there are only the
  harmonics, and a choice of their starting phases, which Draw a voice
  does not offer (draw_voice.md, S7).

## How the claims are verified

Every number is tagged **[measure]** (printed by `tools/measure_draw_harmonics.py`,
or for the instruments `tools/measure_instrument_spectra.py`, which run sonore 0.11.0 natively on one core, as Pyodide has none to spare,
on a 4-core Linux cloud container with Python 3.13, NumPy 2.5, and SciPy
1.18, one run; it is not an independent check) or **[estimate]**.

## What sonore provides

Everything the tab needs is public in sonore 0.11, so it needs no new
sonore release.

- `so.harmonic_complex(duration, fs, f0, harmonics=, amplitudes=,
  phases=, rng=)` with a fixed F0 makes `sum a_n cos(2 pi n f0 t + phi_n)`
  over the harmonic numbers given, one amplitude each, at RMS 1. It drops
  harmonics at or above Nyquist with a warning, so the tab leaves them out
  itself.
- `phases=` takes an array or one of `"cosine"`, `"sine"`,
  `"alternating"`, `"random"` (from `rng`), `"schroeder+"` and
  `"schroeder-"`.
- With a fixed F0 it puts no ramps on the ends; `Sound.ramp` does.

## Measurements

**Q1. Making the sound takes milliseconds.** [measure] On one core,
warm, all harmonics below 8 kHz at level 0: 2 s takes 0.002 s at 1000 Hz
(7 harmonics), 0.012 s at 200 Hz (39), 0.020 s at 100 Hz (79), and 0.055 s
at 50 Hz (159); 30 s takes 0.05, 0.27, 0.46, and 0.89 s (cold up to 1.6 s
at 50 Hz). The tab itself stops at 64 harmonics. In the browser
[measure: `tools/time_draw_harmonics.py`, Pyodide 314.0.8 in headless
Chromium on this container, three new sounds each, 2026-12-22], from Play
(or the edit, at 2 s) to the sound, with the synthesis alone in brackets:

| | 2 s | 10 s | 30 s |
|---|---|---|---|
| schwa, 40 harmonics of 100 Hz | 0.19-0.27 s (0.04) | 0.26-0.36 s (0.15-0.17) | 0.61-0.85 s (0.45-0.66) |
| 64 equal harmonics of 50 Hz | 0.16-0.20 s (0.04-0.05) | 0.36-0.50 s (0.24-0.34) | 0.89-1.30 s (0.75-1.16) |

So at 2 s a change is heard in about 0.2 s, most of it the page's round
trip, not sonore; at 30 s it takes up to about 1.3 s, most of it
synthesis. Loading Python and sonore took 11.5 s before the first sound,
as on every tab.

(2026-12-30: the time measured is the page's whole wait, the pictures of
the result included, as `app/main.js` times it; "to the sound" is therefore
an upper bound. The adversarial review did not rerun the browser timings.)

**Q2. Each harmonic is made at the level set, to 0.001 dB.** [measure] Random levels
from 0 to -60 dB on 7 to 40 harmonics at 100, 200, 440, and 1000 Hz, 2 s,
each harmonic's level measured with a DFT over a whole number of periods
(each harmonic on one bin): every harmonic within 0.001 dB of its slider,
after removing the overall level. A harmonic switched off is gone
(-275 dB, roundoff).

**Q3. Harmonics below 8 kHz.** [measure] 159 at 50 Hz, 79 at 100 Hz,
39 at 200 Hz, 26 at 300 Hz, 15 at 500 Hz, 7 at 1000 Hz. A slider for
every one at a low F0 is too many to show (H3).

**Q4. Phase changes the waveform's peak, not the spectrum.** [measure]
30 harmonics at 200 Hz; crest factor (peak over RMS):

| phases | flat levels | 1/n levels (sawtooth) |
|---|---|---|
| cosine | 17.8 dB | 13.0 dB |
| sine | 15.1 dB | 5.6 dB |
| alternating | 12.2 dB | 9.3 dB |
| random | 10.3 dB | 8.1 dB |
| schroeder+ / schroeder- | 4.3 dB | 7.5 dB |

The six spectra are the same (to 0.0001 dB). This matters because the page
plays every sound scaled to a peak of -1 dBFS (`app/audio.js`): flat
harmonics in cosine phase would play 13.5 dB quieter than the same
harmonics in Schroeder phase (H6).

(2026-12-30: 13.5 dB holds for the 30 equal harmonics measured here. With
the tab's 64 equal harmonics the six presets spread by 16.4 dB, cosine 21.1
dB against Schroeder+ 4.6 dB, and "No fundamental" with 64 by 15.8 dB, from
the review's `docs/design/reviews/2026-12-30/draw_harmonics/spread.py`, which runs the built
`synthesize` on the shapes in `model.js`.)

**Q5. One RMS for every setting.** [measure] As the page plays them (peak
at -1 dBFS), the other tabs' starting sounds have an RMS of -12.8 dBFS
(Draw modulation) to -24.0 dBFS (Scatter events), most between -16 and
-19. No harmonic complex can be peakier than equal harmonics in cosine
phase, whose crest factor is `sqrt(2N)`: with this tab's most harmonics,
64, that is 21.1 dB (measured: 21.1 dB). So played at an RMS of
-22.1 dBFS, every sound this tab can make stays under -1 dBFS, whatever its
levels and phases, and is as loud as Match a texture's starting sound.

(2026-12-30: the `sqrt(2N)` bound holds for the RMS of a whole number of
periods, but sonore sets the RMS over the samples made. At short durations
it fails by up to 0.4 dB: 64 equal harmonics in cosine phase at 50 Hz peak
at -0.61 dBFS at 0.0595 s, -0.71 at 0.0795 s, and -0.77 at 0.0995 s, against
-1.00 at 2 s, from the review's `docs/design/reviews/2026-12-30/draw_harmonics/short.py`,
rerun on 2026-12-30. So the claim holds for whole periods, and for this
worst case from about 0.1 s up. Nothing clips: `toPlayback` in
`app/audio.js` takes the smaller of the RMS gain and the gain to a peak of
-1 dBFS, so these sounds play up to 0.4 dB quieter than the one RMS.
`test_the_one_rms_never_clips` checks 1 s at 100 Hz only.)

**Q6. Instrument shapes, measured at middle C.** [measure] From the
University of Iowa Musical Instrument Samples (Fritts; anechoic, mf, free to
use without restriction), the note nearest middle C of each chromatic scale,
its middle second, harmonic by harmonic (following vibrato), power averaged,
dB below the strongest harmonic, harmonics 1 to 30, "off" below -60:

| | F0 | harmonics 1-10 | 11-20 | 21-30 |
|---|---|---|---|---|
| flute (no vibrato) | 260.0 | 0 0 -2 -5 -20 -7 -10 -11 -15 -20 | -24 -33 -36 -43 -44 -40 -39 -40 -41 -42 | -43 -49 -48 -47 -45 -46 -47 -46 -49 -51 |
| clarinet (B-flat) | 260.9 | 0 -37 -2 -21 -12 -23 -25 -36 -41 -40 | -41 -34 -42 -36 -48 -46 -58 -56 -54 -52 | -50 -49 -58 off off -59 -54 -58 off off |
| trumpet (vibrato) | 260.5 | -23 -10 -7 -3 0 -3 -5 -10 -12 -16 | -18 -21 -25 -28 -31 -32 -36 -37 -39 -40 | -42 -44 -46 -48 -51 -53 -55 -56 -59 off |
| violin (G string, vibrato) | 263.9 | -3 -16 0 -31 -22 -13 -29 -9 -24 -20 | -17 -24 -25 -25 -24 -32 -46 -34 -46 -40 | -47 -48 -45 -53 -52 -59 -51 off -55 off |
| diapason (organ) | 262 | 0 -1 -16 -24 -22 -36 -32 -43 -50 -47 | -44 | |

Each shows what it is known for: the clarinet's weak even harmonics in its
low register (the 2nd 37 dB down) (2026-12-30: in this row only up to
about the 8th; harmonics 2, 4, 6, and 8 are below their odd neighbors, but
the 12th, -34 dB, is above the 11th and 13th, -41 and -42 dB, from the same
row of `tools/measure_instrument_spectra.py`), the trumpet's peak near the 5th with a
weak fundamental, and the violin's uneven levels. The diapason is not measured
here: it is the sound pressure level of each harmonic of middle C of the
Great #1 Diapason of Yale's Newberry Memorial organ (Harrison &
Thompson-Allen, 1998, Table II), measured in the hall 30 m away, so the
room is in it; they list harmonics 1 to 11 only, and say the eight
diapasons they measured have much the same envelope at C4. Each is one
note of one player or one pipe, at one dynamic: an instrument's spectrum
changes with pitch and loudness.

(2026-12-30: the diapason row has been checked only against the
constants in `tools/measure_instrument_spectra.py`, not against the paper,
which the adversarial review could not obtain.)

**Q7. The schwa.** [measure] Draw speech's neutral vowel (F1-F5 at 500,
1500, 2500, 3500, and 4500 Hz, its default bandwidths of 60 to 250 Hz),
made as Draw a voice makes its vowel curves (resonances in cascade, -6 dB
per octave above 200 Hz), read at the harmonics of 100 Hz: harmonics 1-10
at -12 -10 -11 -9 0 -12 -19 -23 -26 -28, the 15th (F2) at -17, the 25th
(F3) at -33, the 35th (F4) at -50, and at the -60 dB floor from the 37th.

## Proposed design

### Layout (sketch)

    [ F0  [100 Hz]──────●──────────  (log, 50-2000 Hz)   Harmonics [40]   ]
    [ Shape [Schwa ▾]   Phases [Cosine ▾]                                  ]
    [  0 dB ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃                          ]
    [       ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃   one bar per harmonic,  ]
    [ -60   ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃ ┃   its top is its level   ]
    [  off    1 2 3 4 5 ...              harmonic number (Hz below)        ]
    [ Three periods of the waveform                                       ]
    [ Result spectrogram and waveform (shared)                            ]

The bars are the spectrum and the sliders at once: a bar's height is its
harmonic's level, and dragging across the bars sets each bar the pointer
passes to the pointer's height, as Draw a voice's curve is drawn. So a
slope or a notch is one stroke, and the bars can be narrow on a phone.

(2026-12-30: as built, the menus differ from this sketch; see "As built"
and `app/draw_harmonics/tab.js`.)

### The sound

At the page's duration and rate: harmonics 1 to N of the F0, each at its
bar's level (dB to amplitude), those at or above 8 kHz left out (and shown
grayed), in the chosen phases, with 10 ms raised-cosine ramps at both
ends, at RMS 1 as on the other tabs; the page plays it at one RMS (H6).

## Decisions

**H1. The tab's name.** The others are verb-first. (a) Equalize
harmonics; (b) Shape a tone; (c) Set harmonic levels; (d) Draw harmonics.
*Recommended:* (a), Cho's word, and it says what moves. (b) is shorter but
does not say harmonics.

*Decided (2026-12-22):* (d), Draw harmonics. "Equalize" also reads as
"make the harmonics equal"; every tab that adds sound is "Draw", and the
levels are drawn across the bars. Tab id `draw_harmonics`, link
`#tab=draw-harmonics`.

*What came of it (2026-12-22):* built as decided: the tab is named Draw harmonics, with id
`draw_harmonics` (`app/main.js`, `src/sonore_sketch/draw_harmonics.py`);
`tools/check_page.py` opens it.

**H2. What a slider sets.** (a) One slider per harmonic number; (b) a
graphic equalizer's fixed bands (say, third octaves), each harmonic taking
the level of the band it falls in; (c) both, with a switch.
*Recommended:* (a). A harmonic complex's spectrum is a set of lines, and a
slider per line sets it exactly (Q2) with nothing to explain. With a fixed
F0, (b) only groups the lines coarsely; it differs from (a) only when the
F0 changes, where the levels then stay put in frequency, which is a filter:
Draw a voice's curve already does that.

*Decided (2026-12-22):* as recommended.

*What came of it (2026-12-22):* built as recommended: one bar per harmonic number, stored as
`levels_db`. `test_each_harmonic_is_heard_at_its_level` checks each level
heard, as Q2.

**H3. How many harmonics.** (a) A Harmonics field, 1 to 64, default 40,
the F0 a slider from 50 to 2000 Hz on a log axis, default 100 Hz (the
schwa, H5); bars
whose harmonic is at or above 8 kHz are grayed and silent; (b) every
harmonic below 8 kHz, as many bars as that takes (159 at 50 Hz, Q3).
*Recommended:* (a). 64 bars fit a phone's width at about 5 px each,
which drawing across them (above) can still set [estimate]; 159 cannot.
40 at 100 Hz reach 4 kHz, past the schwa's F4.

*Decided (2026-12-22):* as recommended.

*What came of it (2026-12-22):* built as recommended: `MAX_HARMONICS = 64` and `F0_RANGE =
[50, 2000]` in `app/draw_harmonics/model.js`; harmonics at or above 8 kHz
are left out (`test_harmonics_above_8_khz_are_left_out`). Harmonics added
with the Harmonics field come in switched off. Whether 5 px bars can be
set on a phone was not checked.

**H4. The level axis.** 0 to -60 dB, with a strip at the bottom for
"off". Levels are relative: the sound is played at one level (H6), so
raising every bar together changes nothing heard, as on an equalizer whose
output is turned back up.
*Recommended:* as stated.

*Decided (2026-12-22):* as recommended.

*What came of it (2026-12-22):* built as recommended: levels from 0 to -60 dB (`FLOOR_DB`), null
for off, with an "off" strip below the axis; `test_a_harmonic_switched_off_is_silent`
and `test_every_harmonic_off_is_silence` check off harmonics.

**H5. Shapes and the start.** A Shape menu that sets the bars (and,
for an instrument, the F0), which can then be redrawn:

- Schwa (Q7), the start: 40 harmonics of 100 Hz, as Draw speech's neutral
  vowel, so the first sound is a voice-like buzz [untested] with formants to see.
- Instruments at middle C (Q6): Flute, Clarinet, Trumpet, Violin, and
  Diapason (organ), each setting the F0 to the note measured and 30
  harmonics (11 for the diapason, all the paper lists). Changing the F0
  afterwards keeps the levels on the harmonic numbers (H2), so the shape
  moves with the pitch, which a real instrument's does not do exactly.
- Textbook shapes: Flat, 1/n (a sawtooth's levels), Odd only (a square
  wave's), Missing fundamental (flat with harmonics 1 to 3 off), and One
  harmonic up (the 5th at 0 dB, the rest at -30 dB).

*Recommended:* as stated. The menu shows the last shape chosen until a bar
is moved, then "Drawn". The instrument levels are written into the page's
code from Q6's table, with the script and recordings named beside them.

*Decided (2026-12-22):* as recommended.

*What came of it (2026-12-22):* built with one difference: the menu works as Draw a room's
"Start from", reading "Choose a shape…", rather than showing the last shape
until a bar moves (see "As built"). The levels are in `INSTRUMENTS` in
`app/draw_harmonics/model.js`, rounded to 1 dB, and the schwa is computed
there; `tests/js/draw_harmonics.test.mjs` checks the shapes.

**H6. Phases and loudness.** A Phases menu with sonore's six presets
(cosine, the start; sine; alternating; random, from the section's seed
(H10); Schroeder + and -). The spectrum stays; the waveform's peak moves by
up to 13.5 dB (Q4). How the tab is played:
(a) as every tab, scaled to a peak of -1 dBFS, so a change of phase is
also a jump in loudness of up to 13.5 dB; (b) at one RMS, -22.1 dBFS,
which no setting of this tab can push past -1 dBFS (Q5), so neither the
phases nor the levels change how loud it plays; (c) cosine phase only.
*Recommended:* (b), as Cho asked. It is about as loud as Match a texture
and 2 dB quieter than Scatter events' start (Q5), and a sound saved from
the tab is saved at the same level. The result carries a note for the page
(`"level": "rms"`), so `app/audio.js` keeps its peak rule for every other
tab. A gain worked out from the levels alone (their sum is the peak in
cosine phase) would also keep phase from changing loudness, but would make
loudness jump when a bar moves.

*Decided (2026-12-22):* as recommended.

*What came of it (2026-12-22):* built as (b), with the note carried as `playback_rms_db`
(-22.07) from `page.handle` rather than `"level": "rms"`; `app/audio.js`
plays and saves at that RMS (see "As built").
`test_the_one_rms_never_clips` and `test_the_page_says_how_loud_to_play_it`
check it.

*What came of it (2026-12-30):* three corrections, from the adversarial review. First, the tab at
-22.1 dBFS is about 2 dB louder than Scatter events' start, not quieter:
Q5 gives Scatter events -24.0 dBFS, and section 5 of
`tools/measure_draw_harmonics.py` prints `scatter_events -24.0` and
`match_texture -22.6`. Second, with 64 harmonics the peak moves by up to
about 16.4 dB, not 13.5 dB (note under Q4). Third, the bound fails by up to
0.4 dB below about 0.1 s, where `app/audio.js` falls back to a peak of
-1 dBFS (note under Q5). An option (d) was not weighed: ask for a higher
RMS and let `toPlayback`'s peak rule cut in only for the peakiest settings.
The review's `docs/design/reviews/2026-12-30/draw_harmonics/crest.py`, over 126 shape and phase
cases at 2 s, gives a median crest factor of 7.9 dB, so a typical sound
here peaks near -14 dBFS. At a target of -17 dBFS, 12 cases would be
limited, by up to 5.1 dB, all Flat or "No fundamental" in cosine, sine, or
alternating phase; at -20 dBFS, 5 cases, by up to 2.1 dB. (d) loses
against Cho's request, since Flat in cosine phase, which Clear gives, would
play up to about 5 dB quieter than in Schroeder phase; its gain is that
(b) plays about 3 to 6 dB quieter than most tabs' starting sounds. The
choice is Cho's.

**H7. Hearing a change.** (a) As on every tab: the sound is made again
when a stroke ends, and Play plays it; (b) a Loop button: the sound plays
round and round, and the newest one takes over at the next turn, so the
bars can be moved while listening.
*Recommended:* (a) for this tab, with (b) as a later change to the page's
player, which every tab would get. The sound is ready in milliseconds
(Q1), so (a) already answers quickly.

*Decided (2026-12-22):* as recommended.

*What came of it (2026-12-22):* (a) built: the sound is made again when a stroke ends. The Loop
button (b) was not built; it is open as #114 for every tab.

**H8. Duration.** The page's duration, up to 30 s (Q1: under 2 s in the
browser at 30 s), as on every tab.
*Recommended:* as stated.

*Decided (2026-12-22):* as recommended.

*What came of it (2026-12-22):* built as recommended; Q1's browser timings, made with
`tools/time_draw_harmonics.py`, give at most 1.30 s at 30 s.

**H9. Where it goes.** (a) After Draw a voice, its neighbor in subject;
(b) first, as the simplest tab; (c) last.
*Recommended:* (a). Tab id `draw_harmonics` (H1). Its sound is offered as a source on Quilt a
sound and Match a texture only if Cho wants it (a steady tone is a dull
texture [untested]). Twelve tabs keep the labels at two lines at 1280 px [estimate:
eleven already take two].

*Decided (2026-12-22):* as recommended.

*What came of it (2026-12-22):* built as the third tab, after Draw a voice (see "As built").
Its sound is not offered as a source on Quilt a sound or Match a texture
(no reference to `draw_harmonics` in those tabs' code). The label width at
1280 px was not measured.

**H10. The pictures.** The bars (above), three periods of the waveform
(so the phase is seen), and the page's shared result spectrogram and
waveform.
*Recommended:* as stated.

*Decided (2026-12-22):* as recommended.

*What came of it (2026-12-22):* built as recommended; the three periods are drawn on the scale
they play at, with full scale dashed and their peak and RMS in dBFS (see
"As built"). `tools/check_page.py` drives the tab in headless Chromium.

**H11. What is saved.** `{"draw_harmonics": 1, "sonore": "0.11.0",
"duration", "fs", "f0": 100, "levels_db": [one per harmonic, null for
off], "phases": "cosine", "seed": 1}`; the Shape menu is not saved, only
the F0 and levels it set.
*Recommended:* as stated.

*Decided (2026-12-22):* as recommended.

*What came of it (2026-12-22):* built as recommended (the format in the docstring of
`src/sonore_sketch/draw_harmonics.py`); `test_bad_states_are_refused` and
`test_the_same_seed_gives_the_same_random_phases` check it, and
`tests/test_fingerprints.py` pins one saved case.

## Order of work

1. Cho answers H1-H11 (done, 2026-12-22).
2. The tab: `src/sonore_sketch/draw_harmonics.py`,
   `app/draw_harmonics/`, tests (each harmonic at its level, as Q2;
   an off harmonic is silent; phases leave the spectrum alone; every shape
   and phase plays under -1 dBFS at the one RMS), an output
   fingerprint, the worker's file list, the README's tabs table and design
   list, a screenshot, and an example.

## As built

- `src/sonore_sketch/draw_harmonics.py` and `app/draw_harmonics/`, the
  third tab, after Draw a voice. Harmonics switched off are made at
  amplitude 0 rather than left out, so switching one off leaves the
  others' starting phases as they were (with "random" and Schroeder phases,
  which depend on the harmonics given).
- One RMS (H6): `page.handle` returns `playback_rms_db` (-22.07) for this
  tab, and `app/audio.js` plays and saves the samples at that RMS instead
  of at a peak of -1 dBFS. The tone is brought to RMS 1 before its 10 ms
  ramps and not after, so the bound of Q5 holds for the samples played
  (2026-12-30: for whole periods and, in the worst case, from about 0.1 s
  up; see the note under Q5).
  The three periods are drawn on the scale they play at, with full scale
  dashed, and say their peak and RMS in dBFS.
- The Shape menu (H5) works as Draw a room's "Start from": it reads
  "Choose a shape…" and sets the bars when a shape is chosen, rather than
  showing the last shape until a bar moves. The labels are short to fit
  the side panel ("Clarinet, C4", "No fundamental (1-3 off)").
- The instrument levels are written into `app/draw_harmonics/model.js`
  from Q6's table, rounded to 1 dB; the schwa is computed there.
- Harmonics added with the Harmonics field come in switched off.
- `tests/test_draw_harmonics.py` checks each level heard (Q2), an off
  harmonic is silent, the phases leave the spectrum alone, switching one
  off leaves the rest, nothing passes -1 dBFS at the one RMS (2026-12-30:
  checked at 1 s and 100 Hz only), and the page
  returns the RMS; `tests/js/draw_harmonics.test.mjs` checks the shapes,
  drawing across the bars, and the playback gain; `tests/test_fingerprints.py`
  pins a case with random phases and a harmonic off; `tools/check_page.py`
  draws, switches off, picks a shape, the phases, the F0, and the count, and
  clears.
- Timed in the browser under Pyodide (Q1), with `tools/time_draw_harmonics.py`.

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its sources,
and sonore 0.11.0, given only the document and what it cites. This is still
Claude checking Claude, and it does not replace review by Cho. The review
found no wrong number on the page and no decision resting on a broken
number.

Fixed in this document:

- H6 said the tab is 2 dB quieter than Scatter events' start; it is about
  2 dB louder. The 2026-12-30 line under H6 corrects it.
- "Up to 13.5 dB" holds only for 30 harmonics; with 64 it is about 16.4 dB.
  The note under Q4 and the 2026-12-30 line under H6 give it.
- The Q5 bound fails by up to 0.4 dB below about 0.1 s, though nothing
  clips. The note under Q5, the dated notes in "As built", and the
  2026-12-30 line under H6 say so.
- H6 did not weigh a higher RMS with the peak rule as a limit (option d).
  The 2026-12-30 line under H6 gives its numbers and leaves the choice to Cho.
- The clarinet's weak even harmonics hold only up to about the 8th. The
  dated note in Q6 says so.
- Q1's browser timings were not rerun, and the time measured includes the
  pictures. The dated note under Q1 says it is an upper bound.
- The diapason row could not be checked against the paper. The dated note
  under Q6 says so.

Fixed in the

code rather than filed (the heading said "Filed as issues" until 2026-12-30, though nothing was filed): - `tools/measure_draw_harmonics.py`'s docstring names
  `tools/measure_harmonic_eq.py`, which does not exist, and says harmonics 1
  to 48 where Q7 and the tab use 40 (the script itself prints 1-48): the script's
  name is corrected in the same pull request as this section; the script
  does measure 48 harmonics.
- The comment above `PLAYBACK_RMS_DB` in `src/sonore_sketch/draw_harmonics.py`
  says "up to 13.5 dB", which is low for 64 harmonics, and
  `test_the_one_rms_never_clips` has no short-duration case: the comment is
  corrected (16.4 dB with 64 harmonics) in the same pull request as this
  section; the short-duration case is stated under Q5 and is not tested.

Not taken up: none.

## References

- Fritts, L. University of Iowa Musical Instrument Samples.
  https://theremin.music.uiowa.edu/MIS.html
- Harrison, J. M., & Thompson-Allen, N. (1998). Steady-state spectra of
  diapason class stops of the Newberry Memorial organ, Yale University.
  *JASA*, 103(1), 626–629.

- Schroeder, M. R. (1970). Synthesis of low-peak-factor signals and binary
  sequences with low autocorrelation. *IEEE Transactions on Information
  Theory*, 16(1), 85–89.
