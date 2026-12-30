# Adversarial review: docs/design/tabs/match_texture.md

Reviewer: a fresh Claude agent. It was given the document, the code and data the document depends on, and sonore's source, and it read the paper (reprint at https://www.cns.nyu.edu/pub/lcv/mcdermott10-reprint.pdf, text pulled out with pdftotext). This is still Claude checking Claude, so it can share the author's blind spots. It does not replace review by Cho.
No repository file was edited. The scratch scripts are in /tmp/review_match_texture/. Everything ran natively on a 4-core Linux container, `OMP_NUM_THREADS=1`, with `so.set_fft_workers(1)`, against sonore 0.11.0 (the version installed and pinned).

Findings are ranked by how much they matter, the most first.

## 1. The 30 s run time is underestimated, and the page shows that figure (V1, and the advisory in tab.js)

Claim (V1): "Ten iterations of 30 s, the page's longest, take about 2 to 3 minutes". The page's advisory repeats it: "of a 30 s one 2 to 3 minutes".

Evidence:
- The document's own arithmetic gives more than that. V1 gives 0.4 s per iteration per second of sound and the 1.3-1.7 browser factor, so 0.4 x 30 x 10 x (1.3 to 1.7) = 156-204 s, which is 2.6-3.4 minutes. That leaves out measuring the source and V4's own stepping overhead (8.8/7.3 = 1.2x).
- The cost is not linear in duration up to 30 s. The tab's own stepped call was timed on the tab's rain with every class kept:
  `OMP_NUM_THREADS=1 python /tmp/review_match_texture/long.py`
  ```
  2 s: measure 0.16 s, stepped iterations [0.81, 0.85, 0.82] s, per second of sound 0.411
  30 s: measure 3.08 s, stepped iterations [27.71, 23.21] s, per second of sound 0.849
  ```
  `OMP_NUM_THREADS=1 python /tmp/review_match_texture/scaling.py 4 8 16 30`
  ```
  4 s: [2.91, 2.14] s ... 8 s: [7.63, 7.7] s ... 16 s: [10.59, 8.58] s ... 30 s: [17.73, 15.51] s per iteration
  ```
  This machine matches the document at 2 s (0.81-0.85 s against V1's 0.77-0.88 s). At 30 s, though, one iteration took 15.5-27.7 s natively, not the 12 s that 0.4 s/s predicts. Ten iterations come to about 155-280 s natively, which is 3.4-7.8 minutes after the 1.3-1.7 factor.
- The 1.3-1.7 factor itself comes from one Klatt speech call (app.md: "[estimate: one call, two different machines]"). The texture work is mostly SciPy conjugate gradient and FFTs, so the factor may not carry over to it.

What should change: drop the 30 s figure or replace it with a measured one. Say that the cost per second grows with length. Until the figure is timed in the browser, the advisory should say "several minutes".

## 2. "Classes not imposed stay near 0 dB" is contradicted by the document's own table, and the T7 rationale rests on it (V3, T7)

Claims:
- V3: "Each step of the ladder fixes the classes it adds, and only those."
- V3: "Classes not imposed stay near 0 dB, so the bars in T7 show the reader exactly what each switch did."
- T7: "switching a group off drops its bars to about 0 dB."

Evidence:
- V3's own "spectrum only" row has env mean at 17.7 dB and kurtosis at 16.5 dB, neither of them imposed. For the syllables the same row has 10.0 and 8.2 dB. Re-running `tools/measure_texture_stats.py` reproduces these numbers exactly.
- The tab's own pipeline (`match_texture.steps`, the tab's rain, 2 s, 10 iterations, seed 1):
  `OMP_NUM_THREADS=1 python /tmp/review_match_texture/tab_ladder.py`
  ```
  subband_ env_mean  env_var env_skew env_kurt mod_powe env_corr  c1    c2   keep
    27.2     16.2      1.5     -1.6     10.5      3.2      0.3   0.5  -0.9   []
    27.3     23.8      7.1      6.0     11.1      6.1     26.0  32.0  24.2   ['correlations']
  ```
  With only Correlations ticked, the env-mean bar is drawn outlined ("not imposed") at 23.8 dB. That puts it above the page's dashed 20 dB "good match" line. The reason is that the env mean largely follows the spectrum, which is always imposed, and the correlations.

What should change: restate V3 and T7. The bars for unticked classes do not all fall to about 0 dB. The env mean (and kurtosis, to about 10-17 dB) follows from the spectrum alone. The page's hint or the bars' title could say so, so that a reader does not take an outlined bar at 24 dB for an error.

## 3. The speech reasoning misreads the paper, and by the paper's criterion the syllables do converge (V2)

Claim (V2): "the syllables reach about 19 dB in 10 and never get much further. That is the paper's point: speech is not a texture."

Evidence:
- The paper's criterion is "The procedure was considered to have converged if the average SNR of all statistic classes was 20 dB or higher." (Methods). V2's own table has the syllables at 20.1 dB after 15 iterations, 20.8 after 20 and 22.1 after 30, and the tab's slider goes to 30. By that criterion the syllables converge.
- The paper's argument about non-textures is the opposite of a failure to converge: "The sounds with low ratings, however, are of particular interest, as they are statistically matched to the original recordings and yet do not sound like them." (Experiment 4.) "Person speaking English" is on its list of sounds rated below 2 (Figure 7C).

What should change: say that the statistics of speech can be matched about as closely as rain's (within some dB), and that the result does not sound like speech, which is the paper's point. A lower SNR at 10 iterations is a separate, smaller observation. Neither the page nor the document should suggest that the bars show whether a sound is a texture.

## 4. The page calls a per-class 20 dB the "paper's mark", but the paper's 20 dB is on the average (As built; tab.js showNote and CONVERGED_DB)

Claim: the page's note reads "N of the M classes imposed match the source to 20 dB or better, the paper's mark of a good match". The code comment says `CONVERGED_DB = 20; // the paper's mark of a good match`. As built says "a note under them counts the classes imposed that reach 20 dB".

Evidence: the quotation in finding 3. The paper's 20 dB applies to "the average SNR of all statistic classes", not to each class, and it is a convergence criterion, not "a good match". sonore's `synthesize` implements the average version too (`"converged": best[0] >= converged_db`, where best[0] is the average).

What should change: either show the average against 20 dB as the paper's criterion, or keep the per-class count and stop attributing it to the paper.

## 5. The three groups are not the paper's, and the "Figure 3" ladder is Figure 5A (Why, T3)

Claims:
- Why: "The ladder in the paper's Figure 3 is the lesson."
- T3: "The three groups are the paper's".

Evidence:
- The paper's Figure 3 is "Modulation Power and Correlation Statistics", a figure of measured statistics. The ladder is Figure 5A ("Experiment 1: Texture Identification ... Identification improves as more statistics are included"). Its conditions are listed as: "1) Power only / 2) Marginals only / 3) Marginals + Coch. Corr. (C) / 4) Marg. + Modulation power / 5) Marg. + C + Mod. power / 6) Marg. + C + Mod. power + C1 / 7) Marg. + C + Mod. power + C2 / 8) Marg. + C + Mod. power + C1 + C2".
- The paper keeps the cochlear correlation C apart from C1 and C2, and it adds C before modulation power. Experiment 2 omits each of "the five statistic classes" one at a time (Figure 6A: "1) Coch. Marg. 2) Coch. Corr. 3) Mod. Power 4) C1 Corr. ..."). Putting env_corr, C1 and C2 together into "Correlations" is the document's own choice.
- T3 rejects (b) because "eight boxes with names like C1 and C2 would need a glossary". The page already shows C1 and C2 as bar labels (model.js BARS: `["c1", "C1", "C1"], ["c2", "C2", "C2"]`), so the page needs that vocabulary anyway. The strongest form of (b) is not eight boxes. It is the paper's five classes: marginals, band correlation, modulation power, C1 and C2. Five boxes would let the reader reproduce Figure 5A's conditions 3, 6 and 7 and Figure 6A's omissions, which three boxes cannot do.

What should change: fix the figure number, drop "the groups are the paper's" (or say how they differ from it), and judge T3 against a five-box option. Cho accepted T3 on the stated reasons, so this may be worth putting back to Cho.

## 6. A missed case: below about 0.32 s the default settings are refused, so the tab does have a lower limit (T5)

Claim (T5): option (c), "a lower limit for this tab", is rejected in favor of "(a), one rule for every tab".

Evidence: the page's minimum duration is 0.05 s (`app/draw_speech/model.js: MIN_DURATION = 0.05`). sonore refuses C1 and C2 below about 0.32 s.
`python /tmp/review_match_texture/short.py`
```
0.05 ['correlations'] ValueError 0.05 s is too short to synthesize: the octave modulation band at 1.5625 Hz has no frequency on the envelope grid, whose spacing is 20 Hz
0.3 ['correlations'] ValueError 0.3 s is too short to synthesize: ...
0.5 ['correlations'] ok
```
With the tab's default (every group on), any page duration of 0.3 s or less fails. The page shows the failure as "Not made: ...". sonore's `TextureStats.measure` docstring adds: "a sound shorter than about 2 s holds less than one of its cycles" (for the 0.5 Hz modulation band).

What should change: state the lower limit in T5 and say what the page does there (refuses with sonore's message, as now, or turns Correlations off). Optionally, note that statistics measured under 2 s miss the slowest modulation band.

## 7. Several V1 numbers marked [measure] are not printed by the named script (V1, T6)

Claim: "Every number is tagged [measure] (printed by `tools/measure_texture_stats.py` ...)". V1 gives "0.40, 0.78 and 1.46 s for 1, 2 and 4 s with sonore's 20 kHz model; 0.46, 0.69 and 1.24 s with the model at the page's 16 kHz". T6's "the cost is about the same (V1)" rests on those numbers.

Evidence: the script has `DURATION = 2.0` and always uses the default model (`TextureStats.measure(sound)`). It never runs 1 s, 4 s or a 16 kHz model. Its full output is in /tmp/review_match_texture/measure_out.txt.

What should change: add those cases to the script, or name the script that produced them.

## 8. V2 and V3 were measured on a "rain" that is not the tab's starting sound, and the version labels are stale (How the claims are verified, V2, V3, T9)

Claims: "rain" is "a Scatter events impact train (300 impacts a second, ...)". The text says "sonore 0.8.0", and T9's example has `"sonore": "0.8.0"`.

Evidence:
- The tab now starts on `sources.rain`, a different sound (As built). On the tab's rain at 10 iterations the full set gives 8 of 9 classes at 20 dB or better (output in finding 2, row with every group kept: `27.2 44.4 39.1 29.8 38.8 12.1 23.2 29.5 24.8`). So the As built claim holds. V2 and V3, however, describe a sound the reader does not hear by default.
- The code, the tests and the pin are at 0.11.0 (`pyproject.toml: sonore>=0.11,<0.12`; match_texture.py docstring: `"sonore": "0.11.0"`). Every SNR in V2 and V3 reproduces exactly under 0.11.0 (measure_out.txt), so only the labels are stale.

What should change: re-label the versions as 0.11.0. Either add the tab's rain to the script or say clearly that V2 and V3 are for the older source.

## 9. V4's timing comparison did not reproduce in direction (V4)

Claim (V4): ten one-iteration calls against one ten-iteration call take "8.8 s against 7.3 s (rain) and 8.4 s against 7.1 s (syllables), with the same SNR (27.1 against 26.9 dB, 19.1 against 19.2 dB)".

Evidence: `OMP_NUM_THREADS=1 python tools/measure_texture_stats.py` printed "10 iterations in one call: 11.0 s, average SNR 26.9 dB; one at a time: 10.4 s, 27.1 dB" for rain and "11.5 s ... 19.2 dB; one at a time: 9.8 s, 19.1 dB" for the syllables. The SNRs reproduce exactly. The timings come out the other way round, and this run shared the machine with other jobs.

There is also a difference V4 leaves out. sonore gives each pass `5 + round(0.2 * (iteration - 1))` conjugate-gradient steps (synth.py, docstring and line 376), and the count restarts at 1 on every call. Stepping therefore always gets 5 steps, where a single call ramps up to 11 by iteration 30. At 30 iterations this did not hurt:
`OMP_NUM_THREADS=1 python /tmp/review_match_texture/stepping.py 30` printed "one call: 32.9 s avg 35.9 dB; stepped: 30.5 s avg 36.2 dB" (the tab's rain).
So the decision holds. The test name "one_iteration_at_a_time_is_sonores_synthesis_from_the_last" is accurate. A claim that stepping is the same as one call would not be.

What should change: give V4's timings as within run-to-run noise. Mention the conjugate-gradient count restarting on each call, and the 30-iteration check above, in one line.

## 10. The tests check less than As built says (As built)

Claim: "`tests/test_match_texture.py` checks ... that a group kept raises its classes' match (V3)".

Evidence: `test_a_group_kept_matches_better_than_when_it_is_not` checks only env_skew, env_kurt (marginals) and mod_power. No test checks the Correlations group, or env_mean and env_var.

What should change: add env_corr, c1 and c2 to the test, or narrow the sentence.

## What held up

- The V2 SNR table reproduces exactly under sonore 0.11.0, for both sources and every iteration count.
- The V3 per-class tables reproduce exactly, for rain and for the syllables (19.3 to 9.0 dB mod power).
- "Rain gets there in about 3 iterations": the average is 20.4 dB at iteration 3 (misc.py).
- Measuring takes 0.1 to 0.3 s at 2 s (0.16-0.25 s here).
- 0.4 s per iteration per second at 2 s (0.81-0.85 s per iteration here).
- 1515 statistics: `TextureStats.count()` returns 1515.
- The model is 30 bands from 20 Hz to 10 kHz, 400 Hz envelopes and 20 modulation bands (TextureModel defaults).
- The subband variance is always imposed: synthesize rescales every subband whatever `classes` says.
- With no group kept, the classes passed are `("subband_var",)` (code and test agree).
- Stepping with `init=` loses nothing at 10 or 30 iterations (finding 9).
- As built "after 10 iterations 8 of the 9 classes match to 20 dB or better" on the tab's rain reproduces.
- The paper's 20 dB criterion (on the average) and 30 dB stop are as sonore implements them.
- The result has the page's length and RMS 1, and does not correlate with the source (the test, and the code read).
- The JS and Python GROUPS, BARS, ranges and check() agree with each other.
- Not checked: T6's "bands above 8 kHz ... change nothing" (not tested either way), the Scatter-events "1 of the 9 classes" figure, and anything in the browser.
