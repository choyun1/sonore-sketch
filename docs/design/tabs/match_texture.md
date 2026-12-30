# The Match a texture tab

This tab, the ninth, lets the reader pick a sound, choose which of its statistics
to keep, and hear noise adjusted until it has those statistics and nothing
else. This is the experiment of McDermott & Simoncelli (2011). In that paper,
the statistics of a texture (rain, applause, a stream) were enough
to make something that listeners judged to sound like it, and those of other sounds (speech,
a melody) were not. The paper reports that each group of statistics added changes what is heard; that has not been checked by a listening test here [untested]. The sound comes from
`sonore.texture.synth.synthesize`, and the tab follows sonore's
[Sound textures](https://choyun1.github.io/sonore/gallery/textures.html)
gallery page, with the reader choosing the statistics.

Status: built (see "As built" at the end). Cho asked for this tab on
2026-10-28, from a list of ideas for new tabs ("let's do 3 first"), and
accepted every recommendation (T1-T9) the same day.

This project is AI-assisted: the document and `tools/measure_texture_stats.py`
were drafted by Claude (Claude Code), for Cho to review.

Open issues: #123. (#127 was fixed and #137 answered and built 2026-12-30.)

## In short

Every other tab starts from a picture of one sound. This one asks what the
auditory system keeps of a sound when only averages over time survive. In
McDermott & Simoncelli (2011), noise was adjusted until it had the same
statistics as a recording (the spectrum, how the band envelopes are
distributed, how fast they fluctuate, and how bands move together). For
sounds such as rain, the result sounded like the original; for others, such
as speech, it did not, although the statistics matched.

The tab that was built measures a source's 1515 statistics with sonore, lets
the reader keep the spectrum plus any of five classes (envelope marginals,
modulation power, band correlation, C1, and C2; three groups until #137), and runs sonore's synthesis one
iteration at a time from seeded noise, at the page's duration. It shows the
source's and result's spectrograms and a bar per statistic class giving how
closely the result matches the source in dB. The tab starts on a rain made
here. Its browser run time has not been measured.

## Terms

- **Texture:** a sound made of many similar events whose character stays
  the same over time, such as rain, applause, or a stream.
- **Cochlear band (subband):** one of 30 band-pass filters, spaced as along
  the inner ear, that split the sound from 20 Hz to 10 kHz.
- **Envelope:** how loud one band is over time, compressed and sampled at
  400 Hz.
- **Statistic class:** one kind of statistic, measured for every band or
  pair of bands. There are nine: the subband variance (the spectrum),
  envelope mean, variance, skew, and kurtosis, envelope correlation between
  bands, modulation power, and the modulation correlations C1 and C2.
- **Marginals:** the envelope mean, variance, skew, and kurtosis, which
  describe how each band's envelope level is distributed, ignoring time.
- **Modulation power:** how much of each envelope's fluctuation falls in
  each of 20 modulation bands (rates of change of the envelope, in Hz).
- **C1, C2:** correlations of modulation between bands. C1 compares
  different cochlear bands in the same modulation band; C2 compares
  neighboring modulation bands within one cochlear band.
- **SNR (of a class):** how closely the result's statistics in one class
  match the source's, in dB: the source's statistics' energy over the
  energy of the difference (sonore's `TextureStats.snr`). Higher is closer.
- **Iteration:** one pass in which every statistic kept is imposed on the
  sound, band by band.
- **Pyodide:** Python compiled to run in the browser, where the page's
  Python half runs.

## Why

The other tabs start from a picture of one sound, such as a
spectrogram, tracks, a modulation spectrum, or a path. This one starts from a
summary that keeps only averages over time, so the reader can hear which
of a sound's properties those averages carry. The paper builds a ladder of
syntheses (its Figure 5A, conditions 1 to 8): it reports that rain made from the spectrum alone sounds like
a hiss, that adding the envelope marginals adds a crackle, that adding modulation
power gives the crackle a rhythm, and that adding the correlations between bands
makes the drops sound like drops, because each one then reaches many bands at once.

(2026-12-30: the ladder is the paper's Figure 5A, conditions 1 to 8;
Figure 3 shows measured modulation power and correlation statistics.
Checked against the paper's text. How each step sounds is the paper's
account, not a listening test here [untested].)

It also follows on from two tabs. Scatter events builds a texture from one
event. Quilt a sound rearranges a sound
and keeps its local structure. This tab keeps only statistics.

## How the claims are verified

Every number is tagged **[measure]** (printed by
`tools/measure_texture_stats.py`, which runs sonore 0.8.0 natively on one
core, as Pyodide has none to spare, on a 4-core Linux cloud container, one
run each; it is not an independent check) or **[estimate]**. Two sources
were measured, at 2 s and 16 kHz: "rain", a Scatter events impact train
(300 impacts a second, 4 ms decay, 6 kHz cutoff, 8 dB level spread), and
the Klatt syllable train the Erase tabs use.

(2026-12-30: the code, tests, and pin are now at sonore 0.11.0
(`pyproject.toml`: `sonore>=0.11,<0.12`). The adversarial review reran
`tools/measure_texture_stats.py` under 0.11.0 and every SNR in V2 and V3
came out the same. The "rain" here is the older Scatter events train, not
the tab's starting rain, `sources.rain` (see "As built"). The script is
still the older one: it does not measure the tab's rain.)

## What sonore provides

Everything this tab needs is public in sonore 0.8, so it needs no new
sonore release.

(2026-12-30: still true at sonore 0.11.0, which the tab is built on.)

- `so.texture.TextureStats.measure(sound)` measures the paper's 1515
  statistics with the paper's model: 30 cochlear bands from 20 Hz to
  10 kHz, compressed envelopes at 400 Hz, 20 modulation bands. They come in
  eight classes: envelope mean, variance, skew, and kurtosis (the
  *marginals*); envelope correlations between bands (`env_corr`);
  modulation power (`mod_power`); and two modulation correlations (`c1`,
  `c2`). A ninth, the subband variance, is the spectrum and is always
  imposed.
- `sonore.texture.synth.synthesize(target, duration=, classes=, max_iter=, rng=,
  init=)` starts from Gaussian noise (or `init`) and imposes the chosen
  classes, channel by channel, once per iteration. It returns the best
  iterate and a per-class SNR report. All of its filtering is circular, so
  the result loops seamlessly.
- `TextureStats.snr(other)` scores how well each class matches.

## Measurements

**V1. Time per iteration.** [measure] Natively, on one core: 0.77 to 0.88
s per iteration for 2 s (median); 0.40, 0.78, and 1.46 s for 1, 2,
and 4 s with sonore's 20 kHz model; 0.46, 0.69, and
1.24 s with the model at the page's 16 kHz. Measuring the source takes 0.1
to 0.3 s. In the browser this is about 1.0 to 1.5 s per iteration for 2 s
[estimate: by the factor of 1.3 to 1.7 in `../app.md`, M2]. Ten iterations
of 2 s take about 10 to 15 s in the browser. Ten iterations of 30 s, the
page's longest, take about 2 to 3 minutes, as long as Erase modulation at
30 s.

*What came of it (2026-12-30):* two corrections. First, the 1, 2, and 4 s
figures and the 16 kHz model figures are not printed by
`tools/measure_texture_stats.py`, which runs only 2 s with the default
model; their source is not recorded [estimate until rerun]. Second, the
30 s figure is too low, and the page repeats it (`app/match_texture/tab.js`,
the advisory). The cost per second of sound grows with length: the
adversarial review timed the tab's own stepped call on the tab's rain
natively on one core, at 0.81 to 0.85 s per iteration for 2 s but 15.5 to
27.7 s per iteration for 30 s, so ten iterations of 30 s took about 155 to
280 s natively. With the browser factor of 1.3 to 1.7, which was measured on
one speech call and may not carry over [estimate], that is about 3.4 to 7.8
minutes. Filed as #127, with timing in the browser as #123.

**V2. Average match after 1 to 30 iterations.** [measure] The average SNR over
the eight classes, after 1, 2, 5, 10, 15, 20, and 30 iterations:

| source | 1 | 2 | 5 | 10 | 15 | 20 | 30 |
|---|---|---|---|---|---|---|---|
| rain | 14.2 | 18.0 | 23.3 | 26.9 | 27.8 | 29.2 | 31.6 dB |
| syllables | 10.0 | 12.7 | 16.5 | 19.2 | 20.1 | 20.8 | 22.1 dB |

The paper counts a synthesis as converged at 20 dB. Rain gets there in
about 3 iterations, and the syllables reach about 19 dB in 10 and never get
much further. That is the paper's point: speech is not a texture.

*What came of it (2026-12-30):* the reasoning above misreads the paper.
The paper's criterion is the average SNR of all classes at 20 dB or higher
(its Methods), and by that the syllables do converge, at 20.1 dB after 15
iterations and 22.1 dB after 30, within the tab's slider. The paper's point
about non-textures is that they are matched statistically and yet do not
sound like the original (its Experiment 4; "person speaking English" is
among the low-rated sounds in Figure 7C). So the bars show how closely the
statistics match, not whether a sound is a texture. The lower SNR of the
syllables at 10 iterations (19.2 against 26.9 dB) is a smaller, separate
observation.

**V3. Match of every class at each step of the ladder.**
[measure] SNR in dB of every class after 20 iterations, rain:

| imposed | mean | var | skew | kurt | env corr | mod power | C1 | C2 | spectrum |
|---|---|---|---|---|---|---|---|---|---|
| spectrum only | 17.7 | 3.2 | -3.2 | 16.5 | 0.2 | 4.4 | 0.5 | -1.5 | 30.3 |
| + marginals | 34.3 | 50.3 | 39.7 | 54.1 | 0.8 | 6.9 | 2.4 | -1.2 | 30.3 |
| + modulation power | 34.5 | 41.0 | 29.2 | 44.8 | 0.8 | 32.6 | 2.6 | -0.7 | 30.2 |
| + correlations (all) | 35.3 | 36.0 | 24.3 | 41.2 | 29.3 | 16.8 | 27.6 | 23.0 | 30.2 |

Classes not imposed stay near 0 dB, so the bars in T7 show the reader
exactly what each switch did. One surprise: with every class on,
modulation power falls from 32.6 to 16.8 dB, because the correlations pull
against it within the same number of iterations. The syllables show the
same pattern (19.3 to 9.0 dB).

*What came of it (2026-12-30):* "near 0 dB" is wrong for some classes, as
the table above shows: with the spectrum only, the env mean is at 17.7 dB
and the kurtosis at 16.5 dB, and 10.0 and 8.2 dB for the syllables. The
env mean largely follows from the spectrum. On the tab's own rain (2 s, 10
iterations, seed 1, adversarial review), keeping only Correlations put the
not-imposed env mean at 23.8 dB, above the page's 20 dB line. The title
holds for what the step adds (each class rises when imposed), not for the
classes left out.

**V4. Cost of stepping one iteration at a time.** [measure] The
page reports progress between steps (`shared.Step`), but `synthesize` runs
all its iterations in one call. Ten calls of one iteration, each starting
from the last (`init=`), against one call of ten: 8.8 s against 7.3 s (rain)
and 8.4 s against 7.1 s (syllables), with the same SNR (27.1 against 26.9 dB,
19.1 against 19.2 dB). So the tab steps one iteration at a time, as Erase
modulation does, without any change to sonore.

*What came of it (2026-10-28):* built as described: `match_texture.steps`
calls `synthesize` with `max_iter=1` and `init=` the last result, checked
by `test_one_iteration_at_a_time_is_sonores_synthesis_from_the_last` in
`tests/test_match_texture.py`.

*What came of it (2026-12-30):* the timings are within run-to-run noise.
A rerun of the script under 0.11.0 on a shared machine gave the SNRs above
exactly, but the times the other way round (10.4 s stepped against 11.0 s
in one call for rain, 9.8 s against 11.5 s for the syllables). Stepping is
also not identical to one call: sonore gives each pass
`5 + round(0.2 * (iteration - 1))` conjugate-gradient steps and the count
restarts on each call, so stepping always uses 5. At 30 iterations on the
tab's rain this did not hurt (one call 32.9 s, 35.9 dB average; stepped
30.5 s, 36.2 dB; adversarial review).

## Proposed design

### Layout (sketch)

    [ Source: (Scatter events tab's sound v)        [ Open a file... ]  ]
    [ Keep:  [x] Spectrum (always)  [x] Envelope marginals               ]
    [        [x] Modulation power   [x] Correlations                     ]
    [ Iterations ---o--- 10    [ New draw ]                              ]
    [ Source spectrogram               ][ Result spectrogram             ]
    [ How well each statistic matches: bars, imposed ones solid          ]

### The sound

The source is measured with `TextureStats.measure` at the page's duration.
`synthesize` then starts from seeded Gaussian noise of the page's duration
and runs one iteration per step (V4) with the chosen classes. The result is
brought to the page's rate and one RMS, as the other tabs do.

## Decisions

**T1. The tab's name.** The others are verb-first. Candidates: (a) Match a
texture; (b) Match statistics; (c) Imitate a texture; (d) Synthesize a
texture.
*Recommended:* (a). It says what happens (noise is made to match) and that
the tab is about textures, which is also where it works.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as "Match a texture", with the id
`match_texture` for its folder, module, tests, and design document.

**T2. The source.** (a) The same Source list as Quilt a sound: sounds
made here first (the syllable train), then the other tabs' sounds in tab
order, then "From a file…"; (b) a list of
textures made here (rain, wind, fire) as well.
*Recommended:* (a), starting on the Scatter events tab's sound, since the
syllable train is not a texture and would make a poor first impression.
Recorded textures from a file work too. (b) would add sound design that
sonore does not have.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built with Quilt a sound's list
(`quilt_sound.source`), but the starting sound changed the same day: the
tab starts on rain made here, not the Scatter events tab's sound. See "As
built" for the reason and the measurement.

**T3. Choosing statistics.** (a) Three checkboxes, all on by default:
envelope marginals (mean, variance, skew, kurtosis), modulation power, and
correlations (envelope correlation, C1, C2), with the spectrum always on;
(b) one checkbox per class (eight); (c) a four-step ladder as radio buttons.
*Recommended:* (a). The three groups are the paper's, they can be combined
in any order (unlike (c)), and eight boxes with names like C1 and C2 would
need a glossary.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as three groups
(`GROUPS` in `src/sonore_sketch/match_texture.py` and in
`app/match_texture/`), all on by default, checked by
`test_the_classes_follow_the_groups_kept`.

*What came of it (2026-12-30):* the three groups are not the paper's.
The paper keeps the band correlation apart from C1 and C2 and treats five
classes (marginals, band correlation, modulation power, C1, C2; its
Figures 5A and 6A); putting the last three together is this document's
choice. The page already labels bars C1 and C2, so the glossary argument
is weaker than stated. One box per class is put back to Cho as #137.

*What came of it (2026-12-30, later):* Cho chose five boxes, the paper's
classes ("all as recommended", #137): Envelope marginals, Modulation
power, Band correlation, C1, and C2, all on by default, with the spectrum
always on. A file or link saved with the three groups opens with the
last three boxes standing for its "correlations" and imposes the same
classes (`OLD_GROUPS`, `withGroups`; `tests/test_match_texture.py` and
`tests/js/match_texture.test.mjs`). The page's note no longer calls 20 dB
per class the paper's mark: it counts the classes at 20 dB or better and
says that the paper's 20 dB is on the average over the classes, as a
test of convergence.

**T4. Iterations.** A slider from 1 to 30, default 10 (V2), the same field
as Erase modulation's.
*Recommended:* as stated.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as stated: 1 to 30, default 10,
checked by `test_bad_states_say_what_is_wrong` for values outside it.

**T5. Duration.** (a) The page's duration, up to 30 s, with a note when it
will be slow, as Erase modulation has (V1); (b) a fixed length (say 2 s)
looped to the page's duration, which is seamless (circular filtering) but
repeats audibly; (c) a lower limit for this tab.
*Recommended:* (a), one rule for every tab.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as (a), with the slow-tab advisory.

*What came of it (2026-12-30):* the tab does have a lower limit, set by
sonore. With Correlations kept (the default), sonore refuses 0.3 s and
shorter ("0.3 s is too short to synthesize: the octave modulation band at
1.5625 Hz has no frequency on the envelope grid"), while 0.5 s works; the
page's minimum is 0.05 s, and the page shows sonore's message as "Not
made". sonore's `TextureStats.measure` also notes that under about 2 s the
0.5 Hz modulation band holds less than one cycle. Filed as #127.
(2026-12-30, later: #127. With Correlations kept (since #137, with C2
kept: only C2 needs it, the other classes are made at 0.2 s), `check()` refuses less
than 0.32 s before synthesis, with a message saying so, and the box's
tooltip says it; 0.31 s is refused by sonore and 0.32 s is made
(`tests/test_match_texture.py`). The page's 30 s note now says "perhaps 3
to 8 minutes", the estimate above, until #123 measures it.)

**T6. The model's rate.** (a) sonore's default model at 20 kHz (20 Hz to
10 kHz, as in the paper), resampled to and from the page's 16 kHz; (b) the
model at the page's rate, 20 Hz to 8 kHz, 30 bands.
*Recommended:* (a). It is the paper's model and the gallery's, the cost is
about the same (V1). Its bands above 8 kHz are matched to the 16 kHz
source's silence there, so they cost a little time and change nothing.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as (a): the source is measured with
sonore's default `TextureModel`, which resamples it to the model's rate, and
the result is resampled back to the page's rate. That the bands above 8 kHz
change nothing has not been tested [untested], and the cost comparison
rests on V1's unsourced 16 kHz figures.

**T7. The plots.** The source's and the result's spectrograms side by
side, and a bar for each of the eight classes plus the spectrum: the SNR of
the result against the source, imposed classes solid and the rest outlined.
*Recommended:* as stated. The bars make V3 visible: switching a group off
drops its bars to about 0 dB.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as stated, with bars clipped to -20
to 60 dB and a dashed line at 20 dB (see "As built").

*What came of it (2026-12-30):* switching a group off does not always drop
its bars to about 0 dB. The env mean (and the kurtosis, about 10 to 17 dB)
follows largely from the spectrum, which is always imposed (V3 and its
note), so an outlined bar can stand above the 20 dB line.

**T8. New draw.** The starting noise is seeded. "New draw" picks a random
seed (`app/seed.js`), as Scatter events and Quilt a sound do.
*Recommended:* as stated.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as stated, checked by
`test_the_seed_changes_the_noise_and_the_same_seed_gives_the_same_sound`.

**T9. What is saved.** `{"match_texture": 1, "sonore": "0.8.0", "duration",
"fs", "source", "keep": ["marginals", "modulation", "correlations"],
"iterations": 10, "seed"}` plus the source's own section (`draw_speech`,
`recording`, or `drawing`), as Quilt a sound saves it.
*Recommended:* as stated.

*Decided (2026-10-28):* as recommended.

*What came of it (2026-10-28):* built as stated, checked by
`test_a_page_document_gives_the_state_its_source`. (2026-12-30: the
`"sonore"` field is now `"0.11.0"`, as in the module's docstring.)

## As built

- `src/sonore_sketch/match_texture.py` and `app/match_texture/`. The
  source comes from `quilt_sound.source`, so the two tabs list the same
  sounds and make them the same way. With no group kept, the classes passed
  to sonore are the spectrum's alone (`subband_var`).
- The bars clip each SNR to -20 to 60 dB (a perfect match would be
  infinite), and a note under them counts the classes imposed that reach
  20 dB. A narrow plot (a phone) gets short labels.
  (2026-12-30: the page calls 20 dB per class "the paper's mark of a good
  match", in its note and in `CONVERGED_DB` in `app/match_texture/tab.js`.
  The paper's 20 dB is a convergence criterion on the average over all
  classes, as sonore's `synthesize` also applies it.)
- The page shows the slow-tab advisory, as Erase modulation does (T5).
- T2 changed after the first build (Cho, 2026-10-28): the tab starts on
  rain made here (`sources.rain`), not the Scatter events tab's sound,
  whose starting chirps (10 a second) are sparse rather than a texture:
  their result matched 1 of the 9 classes to 20 dB. The rain is drops (a
  4 ms noise burst through 1.2-7.5 kHz, 300 a second at random, levels
  spread 8 dB and pitches 600 cents, by `so.event_train`) over a 100 Hz to
  2 kHz noise bed at -12 dB; after 10 iterations 8 of the 9 classes match
  to 20 dB or better. A recording was not used: none could be fetched
  here, and it would need a license to redistribute. Rain is in Quilt a
  sound's list too, after the syllable train.
- `tests/test_match_texture.py` checks that stepping one iteration at a
  time gives sonore's own sound (V4) and that a group kept raises its
  classes' match (V3); `tests/test_fingerprints.py` pins a 1 s case.
  (2026-12-30: the group test checks only env skew and kurtosis
  (marginals) and modulation power; no test checks the Correlations group,
  the env mean, or the env var. The fingerprint case is the syllables at
  1 s, 2 iterations.)
- Not yet timed in the browser: V1's browser figures are still an estimate.

## Order of work

1. Cho answers T1-T9.
2. The tab: `src/sonore_sketch/match_texture.py` (steps, one iteration at a
   time), its page section, tests, an output fingerprint, the worker's
   file list, and the README's tabs table.
3. A screenshot and an example drawing, as for the other tabs.
4. Time it in the browser (Cho, locally), to replace the [estimate] in V1.

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its sources,
and sonore 0.11.0, given only the document and what it cites. This is still
Claude checking Claude, and it does not replace review by Cho.

Fixed in this document:

- V2's speech reasoning misreads the paper: answered by V2's 2026-12-30
  line (the syllables converge by the paper's average criterion; the point
  is that matched speech does not sound like speech).
- "Classes not imposed stay near 0 dB" contradicts V3's own table:
  answered by V3's and T7's 2026-12-30 lines.
- V1's 1, 2, 4 s and 16 kHz figures are not printed by the named script:
  answered by V1's 2026-12-30 line, which marks them unsourced.
- V2 and V3 were measured on an older rain, and the version labels are
  stale: answered by the dated notes under "How the claims are verified",
  "What sonore provides", and T9.
- V4's timings did not reproduce in direction, and stepping restarts the
  conjugate-gradient count: answered by V4's 2026-12-30 line.
- The tests check less than "As built" says: answered by the dated note in
  "As built".

Filed as issues:

- The 30 s run time is underestimated, on the page too: #127 (V1's
  2026-12-30 line gives the measured figures), with browser timing in #123.
- Below about 0.32 s the default settings are refused: #127 (T5's
  2026-12-30 line).
- The groups are not the paper's, and the ladder is Figure 5A, not
  Figure 3: #137 for one box per class; the figure number is corrected in
  the note under "Why" and T3's 2026-12-30 line.
- The page calls a per-class 20 dB "the paper's mark", where the paper's
  20 dB is on the average (`app/match_texture/tab.js`): part of #137; the
  dated note in "As built" records it.

The headings of V1 to V4 and the opening of "Why" were reworded on 2026-12-30 to say what each measures, under Cho's rule on plain headings; they read "One iteration costs about 0.4 s per second of sound", "Ten iterations get most of the way", "Each step of the ladder fixes the classes it adds, and only those" (which V3's dated line shows is not true of the classes left out), and "The tab can stop between iterations at little cost". Not taken up: none.

## References

- McDermott, J. H., & Simoncelli, E. P. (2011). Sound texture perception
  via statistics of the auditory periphery: evidence from sound synthesis.
  *Neuron*, 71(5), 926–940.
  [doi:10.1016/j.neuron.2011.06.032](https://doi.org/10.1016/j.neuron.2011.06.032)
- sonore's gallery page
  [Sound textures](https://choyun1.github.io/sonore/gallery/textures.html).
