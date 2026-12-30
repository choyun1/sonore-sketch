# Adversarial review: sonore-sketch docs/design/streaming.md

Reviewer: a fresh Claude agent, given the document, the code and data it depends on, and sonore's source. This is still Claude checking Claude, so it can share the author's blind spots.

Setup: the repository is now on sonore 0.11, so I installed sonore 0.10.0 and 0.9.0 into `/tmp/review_streaming/s010` and `s009`, and extracted the code from the commit that proposed the document (`git archive c873f8b`) into `/tmp/review_streaming/at_doc`. All timings are native, on this 4-core container. Scratch scripts are in `/tmp/review_streaming/`.

Findings are ranked by how much they matter.

## 1. L4's browser savings use numbers that the document's own As built measurement contradicts

**Claim (L4):** "At 30 s it cuts Draw modulation's wait from about 20.5 s to 6.5 s in the browser". **Claim (V3, [browser]):** "Draw modulation 6.5 s of synthesis, 20.5 s from Play to sound".

**Evidence:**
- These numbers come from app.md D10, which was measured under sonore 0.7.0. D10's table: "| Draw modulation | 1.8 s | 6.5 s | 20.5 s |", where 1.8 s is the synthesis at 10 s.
- As built L4 times the same tab in the browser at 10 s: "Draw modulation at 10 s played at 11.8 s instead of 18.8 s". That is 11.8 s of synthesis at 10 s, where D10 has 1.8 s.
- Natively, the same tab at 10 s takes 1.63 to 1.98 s of synthesis and 4.0 to 4.6 s in all, with sonore 0.10.0 and the doc-commit code. Command: `D=10 PYTHONPATH=/tmp/review_streaming/s010 python /tmp/review_streaming/rerun.py draw_modulation`, run from `/tmp/review_streaming/at_doc`.
- So the page that L4 changes is far slower in the browser than D10 recorded. At 30 s, its synthesis is probably well over 6.5 s. The "6.5 s" wait after L4 and the 14 s saving are not what the built page does.

**Change:** Restate L4's benefit from the As built browser run (10 s: 18.8 s before, 11.8 s after). Alternatively, label the 30 s figures as D10's, measured on sonore 0.7.0, and say that they no longer hold.

## 2. "Pyodide has run 2 to 4 times slower than native" has no source, and the document's own data give 1.6x to about 7x

**Claim (V4, [estimate]):** "Pyodide has run 2 to 4 times slower than native here". `tools/measure_streaming.py` also says "the browser is about 2 to 4 times slower than this (docs/design/app.md, D10)".

**Evidence:**
- `grep -rn -i "times slower\|2 to 4\|slower than native" docs` finds the phrase only in streaming.md itself. D10 makes no comparison with native timings.
- The document's own numbers give different ratios:
  - F0 stream: the L7 browser table against V4 natively gives 14.4/8.4 = 1.7x for 10 ms blocks and 6.6/4.1 = 1.6x for 50 ms blocks.
  - Draw modulation at 10 s: the browser's 11.79 s (As built L4) against 1.63 s natively (finding 1) is about 7x.
  - D10's Draw modulation at 30 s: 6.5 s in the browser against about 4.0 s natively here is 1.6x.

**Change:** Drop the range, or give the measured ratios with where each comes from. Fix the docstring's citation of D10.

## 3. The V3 table does not reproduce, its "2 s" header is wrong for Draw speech, and as printed it contradicts "Also seen"

**Claim (V3):** the table of seconds until the sound exists ("sound") and until everything is ready ("all"), described as "(the per-tab table is one run)". **Claim (Also seen):** "Every other tab grows about in proportion."

**Evidence:**
- I reran the tabs with sonore 0.10.0 and the doc-commit code, with nothing else running. Command: `PYTHONPATH=/tmp/review_streaming/s010 python /tmp/review_streaming/rerun.py draw_speech draw_spectrogram draw_modulation scatter_events`, three runs each. At 30 s:

| Tab, 30 s | Document (sound / all) | Rerun (sound / all) |
|---|---|---|
| Draw spectrogram | 10.8 / 10.9 | 2.86–3.45 / 2.91–3.52 |
| Draw modulation | 14.7 / 21.4 | 3.74–4.21 / 8.74–9.07 |
| Scatter events | 4.4 | 2.89–3.72 |
| Draw speech | 3.1 | 1.66–2.87 |
| Draw a voice | 93.8 | 92.58 (one run) |

  The rerun's Draw modulation gap ("all" minus "sound") is about 5 s, against the document's 6.7 s.
- My first run shared the machine with another job, and it gave Scatter events 11.77 s and Draw a voice 161 s at 30 s. One run on a shared container is not a stable measure of these times.
- Draw speech's starting drawing is 0.6 s long, not 2 s (`starting_states()` gives `duration` 0.6). Its "2 s" cells are really at 0.6 s.
- As printed, the table contradicts "Also seen". For 15 times the duration:
  - Draw spectrogram grows 10.8/0.24 = 45x.
  - Draw modulation grows 14.7/0.37 = 40x.
  - Draw speech grows 3.1/0.04 = 77x, for 50 times the duration.
- My clean reruns support "Also seen" (Draw spectrogram about 20x, Draw modulation about 15x). The table is what is off.

**Change:** Remeasure V3 with best of 3 on a quiet machine, and label Draw speech's column 0.6 s. Then check "Also seen" against the new table.

## 4. L6's stated benefit does not hold in the built code: the live picture is not the picture the tab shows afterwards

**Claim (L6):** "because the streamed picture equals the batch one, the picture drawn while recording is the one the tab shows afterwards (with a fixed reference level ...)".

**Evidence:** the two pictures are made differently:

| | The tab's picture, `page.spectrogram` | The live picture, `live.py` |
|---|---|---|
| Hop | `hop = max(0.001, sound.duration / MAX_WINDOWS)` (25 ms at 30 s) | `HOP_S = 0.01` |
| FFT length | `n_fft=N_FFT` (512) | `GaborFrame`'s default |
| Level reference | the loudest cell (`magnitude.max()`) | a full-scale 1 kHz sine |
| Samples | the saved recording, after `encodePcm16` scales the peak to 32767 and, if needed, resampling to the page's rate | the microphone's samples as they arrive |

As built L6 names only the rate difference: "The picture is the recording's own STFT at the microphone's rate, not the tab's". The streamed-equals-batch property makes the live columns equal the batch STFT of the same recording with live.py's own settings. It does not make them equal the tab's picture.

**Change:** Add a dated line under L6 saying that the reason given for it does not hold as built, and list the differences: hop, FFT length, reference and samples.

## 5. "Decided 50 ms after it" understates how late the pitch appears

**Claims:** "the F0 track (`F0TrackStream`, each time window decided 50 ms after it)" (What sonore 0.10 adds). L7 also says the pitch is "drawn onto the pitch track as you sing".

**Evidence:**
- sonore's `F0TrackStream` docstring says: "a time window is decided once those samples and ``delay`` more have arrived". "Those samples" are the samples that the time window's candidates need from after it.
- I measured the delay at 16 kHz in 10 ms blocks on 2 s of syllables. The newest sample received minus the time of the last decided window was 0.110 s at every block (min 0.110, max 0.110).
- The page also gathers about 56 ms per block (finding 7). So the gray dots trail the voice by about 110 to 170 ms, not 50 ms.

**Change:** Say that `delay` is 50 ms beyond the analysis's own lookahead, and give the measured 110 ms.

## 6. "Bit for bit" is applied to the modulation spectrogram, which sonore says matches only to 1e-12

**Claim (What sonore 0.10 adds):** "the parts joined (`concatenate`) equal the batch analysis of the whole sound bit for bit. What streams: ... the causal modulation spectrogram".

**Evidence:** sonore's 0.10.0 changelog says: "`ModulationSpectrogram.concatenate` joins them into the batch result to within 1e-12 of its peak (the stream carries sliding sums restarted every 1024 samples, the batch path convolves by FFT)."

**Change:** Except the modulation spectrogram from "bit for bit".

## 7. The blocks are not 50 ms

**Claim (As built L6):** "in blocks of 50 ms". The test also says "50 ms blocks, as the page sends", with 2400 samples at 48 kHz.

**Evidence:**
- `recorder.js` flushes once `pendingLength >= blockLength` (`Math.round(0.05 * fs)`), and the worklet delivers 128-sample render quanta.
- So the page sends 896 samples (56 ms) at 16 kHz and 2432 samples at 48 kHz, not 800 and 2400.
- This does not threaten correctness: `tests/test_live.py` also tests irregular cuts. It does slightly change the L7 browser timing's conditions, if those used 800-sample blocks.

**Change:** Say "about 50 ms (whole 128-sample quanta)". Optionally, cut blocks at exactly `blockLength`.

## 8. "Every other tab's gap is under half a second" overstates what D10 covers

**Claim (V3, [browser]):** "Every other tab's gap is under half a second."

**Evidence:**
- D10's gaps for Draw speech (3.4 − 2.9) and Draw path (6.6 − 6.1) are 0.5 s, not under it.
- D10 times only 7 tabs. It has no browser timing for Draw a voice, Draw a room, Quilt a sound or Match a texture.
- Draw a room was later added to `MEASURED_AFTER`.

**Change:** Say "at most half a second on the five other tabs D10 timed".

## Checked and held up

- V2: sonore 0.9.0 and 0.10.0 import in the same time. Best of 5, run three times: 0.81–0.86 s and 0.82–0.96 s. Through the script: 1.08 s and 1.26 s.
- V5: `f0_track` on 30 s of syllables is about twice as fast: 16.19 s on 0.9.0 against 7.81 s on 0.10.0, from `tools/measure_streaming.py --old ... --skip-tabs`.
- V4: the live views reproduce: spectrogram 0.30 / 0.30 ms, F0 track 7.82 / 3.46 ms, cochleagram 1.62 / 0.95 ms. The streamed spectrogram equals the batch one: True, 12001 windows.
- V1: `tests/test_fingerprints.py` at the doc commit passes on both sonore 0.9.0 and 0.10.0.
- Also seen: Draw a voice grows far more than in proportion. A clean rerun took 0.65 s at 2 s and 92.6 s at 30 s.
- L5's "about 3/8": in a clean run, the first synthesis came at 36% of the synthesis time, both at 2 s (3.04 of 8.53 s) and at 10 s (8.66 of 24.33 s).
- L7's "differ from a fresh track by rounding":
  - On syllables with added noise, the live track (`delay=0.05`, raw samples) and a fresh `f0_track` of the saved recording (peak-scaled, 16-bit, `delay=None`) agreed in voicing in every window and to within 1e-5 relative in F0.
  - On noise-free synthetic syllables, 16-bit quantization alone changed voicing in 4.8% of windows. All of these were in tails that decay to digital silence (RMS around 1e-6), which a real microphone does not produce.
- L7: the page uses the live pitch only for the recording it was tracked on. `heardPitch` checks `shown.pcm16 === heard.pcm16`.
- L6: 1712 columns fits a 17.11 s recording at a 10 ms hop. `tests/test_live.py` passes under sonore 0.11.
- Streams cannot resynthesize: sonore's changelog says `STFT.is_whole` "false for a part of a stream, which `to_sound`, `griffin_lim` and the frame's `synthesize` and `adjoint` refuse".
