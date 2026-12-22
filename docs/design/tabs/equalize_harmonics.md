# The Equalize harmonics tab

A twelfth tab: a steady harmonic complex, and a slider for the level of
each harmonic, set as one would set a graphic equalizer. Pull a slider
down and that harmonic gets quieter; pull the first three to the bottom
and hear the pitch stay where it was (the missing fundamental); leave only
the odd harmonics and hear the tone go hollow. The sound comes from
`so.harmonic_complex`.

Status: proposed, nothing built. Cho asked for this on 2026-12-22 ("just
changing a harmonic complex's spectrum, like you'd do on an equalizer").
The decisions below (H1-H11) wait for Cho's answers.

This project is AI-assisted: the document and `tools/measure_harmonic_eq.py`
were drafted by Claude (Claude Code), for Cho to review.

## Why

The harmonic complex is the most used stimulus in pitch and timbre
research, and the first thing to do with one is to change its spectrum:
take harmonics away, tilt the levels, boost one harmonic and hear it pop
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

Every number is tagged **[measure]** (printed by `tools/measure_harmonic_eq.py`,
which runs sonore 0.11.0 natively on one core, as Pyodide has none to spare,
on a 4-core Linux cloud container with Python 3.13, NumPy 2.5 and SciPy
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
(7 harmonics), 0.012 s at 200 Hz (39), 0.020 s at 100 Hz (79) and 0.055 s
at 50 Hz (159); 30 s takes 0.05, 0.27, 0.46 and 0.89 s (cold up to 1.6 s
at 50 Hz). In the browser that is under 0.1 s for 2 s and under 2 s for
30 s [estimate: by the factor of 1.3 to 1.7 in `../app.md`, M2]. So the
time a change takes to be heard is the page's round trip, not sonore.

**Q2. The level set is the level heard, exactly.** [measure] Random levels
from 0 to -60 dB on 7 to 40 harmonics at 100, 200, 440 and 1000 Hz, 2 s,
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

## Proposed design

### Layout (sketch)

    [ F0  [200 Hz]──────●──────────  (log, 50-2000 Hz)   Harmonics [20]   ]
    [ Shape [Flat ▾]   Phases [Cosine ▾]                                   ]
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

### The sound

At the page's duration and rate: harmonics 1 to N of the F0, each at its
bar's level (dB to amplitude), those at or above 8 kHz left out (and shown
grayed), in the chosen phases, with 10 ms raised-cosine ramps at both
ends, at RMS 1 as on the other tabs.

## Decisions

**H1. The tab's name.** The others are verb-first. (a) Equalize
harmonics; (b) Shape a tone; (c) Set harmonic levels.
*Recommended:* (a), Cho's word, and it says what moves. (b) is shorter but
does not say harmonics.

**H2. What a slider sets.** (a) One slider per harmonic number; (b) a
graphic equalizer's fixed bands (say, third octaves), each harmonic taking
the level of the band it falls in; (c) both, with a switch.
*Recommended:* (a). A harmonic complex's spectrum is a set of lines, and a
slider per line sets it exactly (Q2) with nothing to explain. With a fixed
F0, (b) only groups the lines coarsely; it differs from (a) only when the
F0 changes, where the levels then stay put in frequency, which is a filter:
Draw a voice's curve already does that.

**H3. How many harmonics.** (a) A Harmonics field, 1 to 64, default 20,
the F0 a slider from 50 to 2000 Hz on a log axis, default 200 Hz; bars
whose harmonic is at or above 8 kHz are grayed and silent; (b) every
harmonic below 8 kHz, as many bars as that takes (159 at 50 Hz, Q3).
*Recommended:* (a). 64 bars fit a phone's width at about 5 px each,
which drawing across them (above) can still set; 159 cannot. 20 at 200 Hz
reaches 4 kHz.

**H4. The level axis.** 0 to -60 dB, with a strip at the bottom for
"off". Levels are relative: the sound is brought to one level, so raising
every bar together changes nothing heard, as on an equalizer whose output
is turned back up.
*Recommended:* as stated.

**H5. Shapes and the start.** A Shape menu that sets the bars and can then
be redrawn: Flat, 1/n (a sawtooth's levels), Odd only (a square wave's),
Missing fundamental (flat with harmonics 1 to 3 off) and One harmonic up
(the 5th at 0 dB, the rest at -30 dB). The tab starts Flat, 20 harmonics at
200 Hz, cosine phase, as an equalizer starts at 0 dB.
*Recommended:* as stated. Starting from 1/n would sound less buzzy; Flat
keeps the equalizer's picture.

**H6. Phases.** (a) Cosine only, sonore's default; (b) a Phases menu with
sonore's six presets, played as every tab is, scaled to one peak, so a
change of phase also changes how loud it plays (up to 13.5 dB, Q4), and a
note under the menu says so; (c) the menu, and this tab's sound played at
one RMS instead, with enough headroom for the peakiest (about -19 dBFS
RMS), so phase changes only the waveform.
*Recommended:* (b). Same spectrum, different sound (Schroeder against
cosine) is the classic demonstration a phase menu gives, and the waveform
plot shows why. (c) makes the comparison fair but every setting quiet, and
is an exception to one rule all tabs follow. Random phases use the
section's seed (H10).

**H7. Hearing a change.** (a) As on every tab: the sound is made again
when a stroke ends, and Play plays it; (b) a Loop button: the sound plays
round and round, and the newest one takes over at the next turn, so the
bars can be moved while listening.
*Recommended:* (a) for this tab, with (b) as a later change to the page's
player, which every tab would get. The sound is ready in milliseconds
(Q1), so (a) already answers quickly.

**H8. Duration.** The page's duration, up to 30 s (Q1: under 2 s in the
browser at 30 s), as on every tab.
*Recommended:* as stated.

**H9. Where it goes.** (a) After Draw a voice, its neighbour in subject;
(b) first, as the simplest tab; (c) last.
*Recommended:* (a). Tab id `equalize_harmonics`, link
`#tab=equalize-harmonics`. Its sound is offered as a source on Quilt a
sound and Match a texture only if Cho wants it (a steady tone is a dull
texture). Twelve tabs keep the labels at two lines at 1280 px [estimate:
eleven already take two].

**H10. The pictures.** The bars (above), three periods of the waveform
(so the phase is seen), and the page's shared result spectrogram and
waveform.
*Recommended:* as stated.

**H11. What is saved.** `{"equalize_harmonics": 1, "sonore": "0.11.0",
"duration", "fs", "f0": 200, "levels_db": [one per harmonic, null for
off], "phases": "cosine", "seed": 1}`; the Shape menu is not saved, only
the levels it set.
*Recommended:* as stated.

## Order of work

1. Cho answers H1-H11.
2. The tab: `src/sonore_sketch/equalize_harmonics.py`,
   `app/equalize_harmonics/`, tests (each harmonic at its level, as Q2;
   an off harmonic is silent; phases leave the spectrum alone), an output
   fingerprint, the worker's file list, the README's tabs table and design
   list, a screenshot and an example.

## References

- Schroeder, M. R. (1970). Synthesis of low-peak-factor signals and binary
  sequences with low autocorrelation. *IEEE Transactions on Information
  Theory*, 16(1), 85–89.
