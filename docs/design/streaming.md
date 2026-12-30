# Streaming (sonore 0.10)

What sonore 0.10.0's streams change on the page, and what they could add.

Status: accepted. Cho asked on 2026-10-29 to upgrade to sonore 0.10.0
(PR #100) and "consider what its new live streaming feature enables, or
changes in sonore-sketch", and accepted every recommendation (L1-L8) the
same day. L1 is built (PR #100); the rest follow "Order of work".

This project is AI-assisted: the document and `tools/measure_streaming.py`
were drafted by Claude (Claude Code), for Cho to review.

(2026-12-30: the page is now on sonore 0.11, pinned `>=0.11,<0.12` in
`pyproject.toml`. The measurements below were taken on sonore 0.9.0 and
0.10.0 and were not retaken on 0.11.)

## In short

sonore 0.10.0 added streams: a view of a sound (a spectrogram, a
cochleagram, a pitch track) can be computed one block of samples at a
time, as a microphone delivers them, and the joined parts equal the
analysis of the whole sound. This document asks what that changes on the
page and what it makes possible. Streams analyze sound; they do not make
it, so they cannot let a tab play its sound before its synthesis has
finished.

What was built: the upgrade to sonore 0.10.0 (L1); on the three tabs whose
pictures take a while after the sound, the worker sends the sound first so
it plays before its pictures are measured (L4); a Record button on every
tab that takes a recording, with the recording's spectrogram drawn while it
records (L6); on Draw a voice, the recording's pitch tracked while it
records, so "Take from a sound" skips its pitch step (L7); and a README link
to sonore's own live page instead of a live-analysis tab (L8). Playback
before synthesis finishes (L2), a change to the start-up wait (L3), and
hearing Erase modulation's iterations as they come (L5) were decided
against.

## Terms

- **Stream**: sonore's way of running an analysis over a sound in pieces:
  `start(fs)`, then `step(state, block)` for each block of samples, then
  `finish(state)`.
- **Block**: a run of consecutive samples handed to a stream at once; here
  about 10 ms or 50 ms of sound.
- **Batch**: the ordinary analysis of the whole sound at once, which a
  stream's joined parts are compared with.
- **Native**: ordinary Python on the machine, as opposed to Pyodide.
- **Pyodide**: Python compiled to WebAssembly, which runs sonore inside the
  browser; slower than native.
- **Worker**: the browser thread (`app/worker.js`) that runs Pyodide, so
  the page stays responsive while Python works.
- **STFT** (short-time Fourier transform): the spectrogram's analysis,
  sonore's `GaborFrame`; a window length and a hop in seconds.
- **F0 track**: the fundamental frequency (pitch, in Hz) in each time
  window, with whether the window is voiced.
- **`delay`**: in sonore's `F0TrackStream`, the extra seconds of sound
  waited for before a time window's F0 is decided.
- **Render quantum**: the 128 samples that Web Audio hands an AudioWorklet
  at a time.
- **`synthesis_s`**: seconds a tab takes to make its sound, before any
  picture is measured from it.

## What sonore 0.10 adds

[read] From sonore's CHANGELOG (0.10.0, 2026-10-29) and `sonore/core/stream.py`:

- **Streams are analysis, not synthesis.** A view that streams has
  `start(fs)`, `step(state, block)`, and `finish(state)`; `so.stream(view,
  blocks)` runs them over any blocks, and the parts joined (`concatenate`)
  equal the batch analysis of the whole sound bit for bit. What streams:
  the STFT (`GaborFrame`), cepstrum and MFCCs (with a fixed `reference=`),
  a time-domain gammatone bank and its pooled envelopes (a cochleagram),
  the causal modulation spectrogram, and the F0 track (`F0TrackStream`,
  each time window decided 50 ms after it).
  (2026-12-30: two corrections. The modulation spectrogram's joined parts
  match the batch result only to within 1e-12 of its peak, not bit for
  bit; sonore's 0.10.0 changelog says so, because the stream carries
  sliding sums restarted every 1024 samples while the batch path convolves
  by FFT. And `delay` is 50 ms beyond the samples a window's candidates
  already need from after it, per `F0TrackStream`'s docstring: at 16 kHz in
  10 ms blocks on 2 s of syllables, the last decided window trailed the
  newest sample by 0.110 s at every block, measured with the 2026-12-30 review's
  scratch script `docs/design/reviews/2026-12-30/streaming/f0_delay.py`.)
- **A part of a stream cannot be resynthesized.** `STFT.is_whole` is false
  for a part, and `to_sound`, `griffin_lim`, `synthesize`, and `adjoint`
  refuse it. Nothing in sonore makes a sound one block at a time.
- `live_blocks(fs, size)` reads a sound card through python-sounddevice
  (the new `live` extra). That is for a native Python; in a browser the
  page has to take the microphone itself (Web Audio) and hand blocks to
  Python. sonore's own docs/live/ page does exactly that under Pyodide.
- `f0_track` runs about twice as fast and its F0s move by rounding only.

## How the claims are verified

**[measure]**: printed by `tools/measure_streaming.py`, natively on one
core of a 4-core Linux cloud container, Python 3.13, 16 kHz, best of 3
(the per-tab table is one run). It runs sonore to measure it; it is not an
independent check. **[browser]**: Pyodide numbers already in
`docs/design/app.md` (D10, sonore 0.7.0). **[read]**: read from sonore's
source or changelog. **[estimate]**: not measured; Pyodide timings cannot
run in this container (the CDN is blocked) and are left to Cho.

## Measurements

**V1. The upgrade changes no sound.** [measure] The fingerprint test passes
unchanged and every starting sound in `app/examples/` is byte-identical
under 0.10.0 (PR #100).

**V2. Startup is unchanged.** [measure] `import sonore`, fresh interpreter:
0.9.0 1.05 s, 0.10.0 1.11 s. In the browser the import is about 3 s of the
~5 s wait (app.md, M1; PR #54), nearly all of it
`scipy.signal`; 0.10 adds modules but not that cost.

**V3. The pictures hold back the sound on two tabs.** [measure] Each tab's
starting drawing: seconds until the sound exists (`synthesis_s`), and
until `page.handle` returns the sound with its pictures. The page plays
only when both are done.

| Tab | 2 s: sound | 2 s: all | 30 s: sound | 30 s: all |
|---|---|---|---|---|
| Draw speech | 0.04 | 0.08 | 3.1 | 3.3 |
| Draw a voice | 0.81 | 0.90 | 93.8 | 93.9 |
| Draw spectrogram | 0.24 | 0.31 | 10.8 | 10.9 |
| Draw modulation | 0.37 | 1.40 | 14.7 | 21.4 |
| Erase modulation | 9.8 | 10.5 | 116.3 | 123.1 |
| Erase spectrogram | 0.29 | 0.37 | 5.7 | 5.8 |
| Draw path | 0.52 | 0.59 | 5.5 | 5.6 |
| Draw a room | 0.53 | 0.80 | 5.1 | 5.3 |
| Scatter events | 0.26 | 0.33 | 4.4 | 4.5 |
| Quilt a sound | 0.50 | 0.65 | 9.6 | 9.8 |
| Match a texture | 14.9 | 15.1 | 261 | 261 |

[browser] The same gap at 30 s in Pyodide (app.md, D10): Draw modulation
6.5 s of synthesis, 20.5 s from Play to sound; Erase modulation 176 s and
188 s. Every other tab's gap is under half a second.

(2026-12-30: the review reran four tabs with sonore 0.10.0 and the code at
this document's commit, three runs each on a quiet machine, and the table
did not reproduce at 30 s (sound / all, seconds): Draw spectrogram
2.86-3.45 / 2.91-3.52 against 10.8 / 10.9 here; Draw modulation
3.74-4.21 / 8.74-9.07 against 14.7 / 21.4, a gap of about 5 s rather than
6.7 s; Scatter events 2.89-3.72 against 4.4; Draw speech 1.66-2.87 against
3.1. A first rerun on a shared machine gave Scatter events 11.8 s, so one
run on a shared container is not a stable measure, and the table above is
one such run. Draw speech's starting drawing is 0.6 s long
(`starting_states()`), so its "2 s" cells are at 0.6 s. The table has not
been remeasured. The [browser] sentence also overstates D10: D10's gaps for
Draw speech and Draw path are 0.5 s, and D10 timed only seven tabs, not
Draw a voice, Draw a room, Quilt a sound, or Match a texture; the gap is at
most half a second on the five other tabs D10 timed.)

**V4. Live views are cheap, except the F0 track.** [measure] Per 10 ms of
sound (under 10 ms keeps up with a microphone), on 30 s of the Syllables
source:

| Stream | 10 ms blocks | 50 ms blocks |
|---|---|---|
| Spectrogram, 5 ms windows every 2.5 ms | 0.40 ms | 0.23 ms |
| F0 track, decided 50 ms late | 8.4 ms | 4.1 ms |
| Cochleagram, 32 gammatones, 10 ms | 1.7 ms | 0.67 ms |

The streamed spectrogram equals the batch one (12001 time windows, every
value identical). [estimate] Pyodide has run 2 to 4 times slower than
native here, so a live spectrogram keeps up easily, and a live F0 track
keeps up only in 50 ms blocks and only just. sonore's live page check notes
that it restarts when it falls behind.

(2026-12-30: the "2 to 4 times" has no source; D10 makes no comparison with
native timings. The document's own numbers give other ratios: the L7
browser table against this table, 14.4/8.4 = 1.7 for 10 ms blocks and
6.6/4.1 = 1.6 for 50 ms blocks; Draw modulation at 10 s, 11.79 s in the
browser (As built, L4) against 1.63 s natively in the review's rerun, about
7. The conclusion for the F0 track was checked in the browser anyway, in As
built, L7.)

**V5. Taking a voice from a long sound waits on the F0 track.** [measure]
`f0_track` on 30 s of syllables: 0.9.0 19.4 s, 0.10.0 10.1 s. Draw a
voice's "Take from a sound" at 30 s (one run): making the source 6.2 s,
the pitch 9.8 s, the filter 2.5 s, the breathiness 4.9 s.

## What streaming does not change

**Playback before synthesis finishes.** Not possible with 0.10: every tab's
synthesis is a whole-sound computation (least-squares resynthesis, the
modulation iterations, quilting, texture matching, WORLD, and Klatt over the
whole track), and sonore refuses to resynthesize a part of a stream
[read]. A streaming synthesis would be a sonore change, and most of these
algorithms (iterations over the whole envelope, least squares over the
whole frame) have no causal form to stream.

**The ~5 s start.** Unchanged (V2). The time is Pyodide, the packages, and
`scipy.signal`; streams do not touch any of it.

**The slow tabs.** Erase modulation and Match a texture spend their time
iterating on the whole sound (V3); streams do not help. (L4 is the one
change that helps a slow tab, and it does not need streams.)

**The synthesis server.** Still on hold, and streams give no new reason
for it: a server would speed synthesis, which streams do not touch, and a
live view needs the microphone near the analysis (in the browser), not a
round trip.

## Decisions

**L1. Upgrade to sonore 0.10.0.** Pin `>=0.10,<0.11`, the worker's wheel,
and the version stamps. *Recommended:* yes, as PR #100 (V1: no sound
changes; Draw a voice's "Take from a sound" gets faster, V5).

*What came of it (2026-10-29):* built as recommended in PR #100; the
fingerprint test (`tests/test_fingerprints.py`) passed unchanged, and the
2026-12-30 review found it passes at that commit on both 0.9.0 and 0.10.0.

*What came of it (2026-12-30):* the pin has since moved to
`>=0.11,<0.12` (`pyproject.toml`).

**L2. Playback before synthesis finishes.** (a) Not now: nothing in sonore
0.10 makes a sound in blocks; (b) ask sonore for streaming synthesis.
*Recommended:* (a). A streaming synthesis would have to change what the
tabs' algorithms are (V3's slow tabs iterate on the whole sound), and L4
gets the sound out sooner without it.

*What came of it (2026-10-29):* not built, as recommended; no request went
to sonore.

**L3. The start-up wait.** *Recommended:* no change (V2). Re-try the
Pyodide memory snapshot when Pyodide is next upgraded, as before.

*What came of it (2026-10-29):* no change, as recommended.

**L4. Send the sound before its pictures.** Today the worker sends one
result: the sound and every picture measured from it. (a) Keep it;
(b) send the sound as soon as it exists, play it, and draw the pictures
when they arrive (the measured modulation spectrum, the source's
spectrogram and so on, in a second message). *Recommended:* (b). At 30 s
it cuts Draw modulation's wait from about 20.5 s to 6.5 s in the browser
and Erase modulation's by 12 s (V3); elsewhere it saves under half a
second, and nothing gets slower. This is not sonore's streaming, but it is
the "hear it sooner" the streaming release suggests. `page.handle_steps`
already yields between steps, so the worker can post the samples at the
step where the sound is made; the picture panes show "Measuring…" until
theirs arrives.

*What came of it (2026-10-29):* built as (b) on three tabs (Draw
modulation, Erase modulation, and Draw a room, `page.MEASURED_AFTER`); see
As built, L4, which checked it in headless Chromium under Pyodide.

*What came of it (2026-12-30):* the 30 s savings above (20.5 s to 6.5 s,
12 s) are D10's browser numbers, measured on sonore 0.7.0, and do not
describe the page L4 changed: As built, L4 measured Draw modulation at
10 s in the browser playing at 11.8 s instead of 18.8 s, so its synthesis
alone took 11.8 s at 10 s where D10 has 1.8 s. The saving measured on the
built page is 7.0 s at 10 s; it was not measured at 30 s.

**L5. Hear Erase modulation's iterations as they come.** Each iteration
makes a whole sound (`edited.iterate(sound)`). (a) Keep waiting for the
last; (b) with L4, play the first synthesis as soon as it is made (about
3/8 of the wait with 5 iterations), and replace it after each iteration,
the progress label saying which one is heard. *Recommended:* (a) for now.
Swapping the sound while it plays is confusing, and fewer iterations
already make the tab faster [untested: no one has tried a swapped sound];
revisit if Cho finds the wait the problem after L4.

*What came of it (2026-10-29):* not built, as recommended. The 2026-12-30
review checked "about 3/8": the first synthesis came at 36% of the
synthesis time at 2 s (3.04 of 8.53 s) and at 10 s (8.66 of 24.33 s), one
clean native run each.

**L6. Record from the microphone, with a live spectrogram.** The page
opens audio files but cannot record. (a) Leave it; (b) a Record button
wherever a recording can be the source (Erase spectrogram, Erase
modulation, Quilt a sound, Match a texture, Draw a voice, Draw a room),
up to the page's 30 s, with the recording's spectrogram drawn as it comes
in by sonore's streamed STFT. *Recommended:* (b). This is what streams
make possible: the live picture costs well under 1 ms per 10 ms of sound
(V4), and because the streamed picture equals the batch one, the picture
drawn while recording is the one the tab shows afterwards (with a fixed
reference level instead of the whole sound's loudest cell, which is not
known until the end). The page takes the microphone with Web Audio
(`getUserMedia` and an AudioWorklet), not `live_blocks`. A recording
started before Python has loaded is kept and analyzed when it is ready
(streams take blocks of any size, so it catches up). A recording is kept
like an opened file, so links still do not carry it.

*What came of it (2026-10-29):* built as (b); see As built, L6, checked by
`tests/test_live.py` and in headless Chromium with a stand-in microphone.

*What came of it (2026-12-30):* the reason given above does not hold as
built. The live picture equals the batch STFT of the recording with
`live.py`'s own settings, not the tab's picture, which differs in four
ways: hop (`page.spectrogram` uses the duration over 1200 windows, 25 ms
at 30 s, against `live.HOP_S` = 10 ms), FFT length (512 against
`GaborFrame`'s default), level reference (the loudest cell against a
full-scale 1 kHz sine), and samples (the saved recording, peak-scaled to
16 bits and resampled to the page's rate, against the microphone's samples
as they arrive). As built, L6 names only the rate.

**L7. Sing a pitch on Draw a voice.** With L6, track the recording's F0 as
it comes in (`F0TrackStream`), drawn onto the pitch track as you sing, so
"Take from a sound" on a recording has its pitch the moment recording
stops instead of after the pitch pass (about 10 s natively at 30 s, V5).
(a) Not now; (b) yes, after L6, once Cho has timed the F0 stream in a
browser. *Recommended:* (b), on 50 ms blocks. V4 puts it near the limit
in Pyodide, so it needs the browser timing first; if it falls behind, the
page should keep recording and finish the track after, not drop samples.

*What came of it (2026-10-29):* built as (b) after timing the F0 stream in
headless Chromium under Pyodide; the timing showed it keeps up only at
16 kHz in 50 ms blocks, so Record asks for 16 kHz and the pitch is tracked
only at the page's rate. See As built, L7.

*What came of it (2026-12-30):* "as you sing" is later than it sounds: the
gray dots trail the voice by about 110 ms of analysis lookahead plus up to
one block (about 56 ms at 16 kHz), so about 110 to 170 ms (see the note in
"What sonore 0.10 adds"). The review found the live track and a fresh
`f0_track` of the saved recording agreed in voicing in every window and to
within 1e-5 relative in F0, on syllables with added noise.

**L8. A live-analysis tab.** sonore's views of a microphone (spectrogram,
cochleagram, modulation spectrogram, F0) as a tab of their own. (a) No:
sonore's docs/live/ page does this already, and every tab here is about
drawing a sound; (b) yes. *Recommended:* (a), with a link to sonore's
live page from the README.

*What came of it (2026-10-29):* built as (a); see As built, L8.

## Also seen

Not about streaming, but measured on the way: Draw a voice's starting
drawing takes 0.8 s at 2 s and 94 s at 30 s natively (V3), far more than
in proportion (15 times the duration, about 115 times the time). Every
other tab grows about in proportion. The cause should be found before L7 adds
recordings to Draw a voice (filed as #153 on 2026-12-30).

(2026-12-30: V3's table as printed does not show "about in proportion":
Draw spectrogram grows 45 times and Draw modulation 40 times for 15 times
the duration. The review's clean reruns do support it, about 20 times and
15 times, and reproduce Draw a voice's growth: 0.65 s at 2 s and 92.6 s at
30 s.)

## Order of work

1. L1 (PR #100).
2. L4: the worker posts the sound, then the pictures; tests for the two
   messages; Draw modulation and Erase modulation panes wait for theirs.
3. L6: Record (Web Audio capture, blocks to the worker, the streamed
   spectrogram drawn as it grows), on every tab that takes a recording.
4. Cho times the F0 stream in a browser; then L7.

## Adversarial review (2026-12-30)

A fresh Claude agent reviewed this document against its code, its sources,
and sonore 0.11.0 (with 0.9.0 and 0.10.0 installed beside it to rerun the
measurements), given only the document and what it cites. This is still
Claude checking Claude and does not replace review by Cho.

Fixed in this document:

- L4's 30 s browser savings came from D10 on sonore 0.7.0 and contradict
  As built, L4: answered by L4's 2026-12-30 line.
- "2 to 4 times slower than native" has no source and the document's own
  numbers give 1.6 to about 7: answered by the note under V4. The same
  phrase in `tools/measure_streaming.py`'s docstring, citing D10, is left
  for a change to that file.
- V3's table does not reproduce, its "2 s" for Draw speech is 0.6 s, and
  as printed it contradicts "Also seen": answered by the note under V3 and
  the note in "Also seen"; the table itself has not been remeasured.
- L6's reason (the live picture is the one the tab shows) does not hold as
  built: answered by L6's 2026-12-30 line.
- "Decided 50 ms after it" understates the pitch's lateness (110 ms
  measured, plus a block): answered by the note in "What sonore 0.10 adds"
  and L7's 2026-12-30 line.
- "Bit for bit" does not cover the modulation spectrogram (1e-12 of its
  peak): answered by the note in "What sonore 0.10 adds".
- The blocks are about 56 ms at 16 kHz, not 50 ms: answered by the note in
  As built, L6.
- "Every other tab's gap is under half a second" overstates D10: answered
  by the note under V3.

Filed as issues: none.

Not taken up:

- Cutting recorder blocks at exactly 50 ms (finding 7's optional change):
  the stream gives the same result for any cut (`tests/test_live.py`), so
  the block size is a matter of wording, now fixed.

## References

- sonore 0.10.0 CHANGELOG, and docs/design/streaming.md and
  docs/design/live-page.md in sonore's repository.
- `docs/design/app.md` (D10, browser timings at 30 s).

## As built

**L4** (2026-10-29). `page.MEASURED_AFTER` names the tabs whose pictures
take a while after the sound (Draw modulation, Erase modulation, Draw a
room); on those, `page.handle_steps` yields one step with the sound alone
(`shared.SoundStep`: the result's `fs`, samples, spectrogram, and
`synthesis_s`). The worker posts it as a `sound` message, the Pyodide
engine hands it to `onSound`, and the page shows and plays it ("Made 10 s
in 11.79 s; measuring it…") and draws the pictures when the whole result
comes ("Made 10 s in 11.79 s, measured in 18.82 s."). Play pressed while
the pictures are measured plays the sound at once. The server and local
engines still answer in one piece. Checked under Pyodide 314.0.7 in
headless Chromium (served locally): Draw modulation at 10 s played at
11.8 s instead of 18.8 s; Draw a room and Erase modulation at 4 s also
played before their pictures; Draw spectrogram is unchanged.

**L8** (2026-10-29). The README links sonore's live page
(https://choyun1.github.io/sonore/live/, the address Cho gave) beside the
gallery link.

**L6** (2026-10-29). Every Source list (Erase spectrogram, Erase
modulation, Draw a voice, Draw a room, Quilt a sound, Match a texture) has
**● Record** under **Open audio file…**. `app/recorder.js` takes the
microphone with Web Audio (an AudioWorklet, `app/recorder-worklet.js`; no
echo cancellation, noise suppression, or level control) at its own rate,
in blocks of 50 ms (2026-12-30: about 50 ms; `app/recorder.js` sends a
block once it holds at least `Math.round(0.05 * fs)` samples, in whole
128-sample render quanta, so 896 samples, 56 ms, at 16 kHz and 2432 at
48 kHz; `tests/test_live.py` also checks irregular cuts), up to 30 s, and at the end resamples it to the page's
rate (`OfflineAudioContext`); it then opens like a file ("Recording 1").
While it records, each block goes to the worker, where
`src/sonore_sketch/live.py` (`LiveSpectrogram`) runs sonore's streamed
STFT (5 ms windows every 10 ms, 0 to 8 kHz, dB below a full-scale sine,
floor -70 dB) and returns the columns each block completed; the Source box
draws them on a strip spanning the 30 s limit. The picture is the
recording's own STFT at the microphone's rate, not the tab's (that comes
when the sound is made). A recording started before Python has loaded
keeps recording, and the picture catches up once it has
(`tests/test_live.py`: any cut into blocks gives the same columns). The
synthesis server and the local engine make no live picture; Record still
works there. Checked in headless Chromium with a stand-in microphone: under
Pyodide, a recording started while Python loaded ran 17.1 s and its
picture caught up to every one of its 1712 columns; `tools/check_page.py`
now records 1.5 s on Erase spectrogram (local engine).

**L7** (2026-10-29). Timed first under Pyodide 314.0.7 in headless
Chromium in the cloud container (3 s of syllables, one run), ms per 10 ms
of sound, with the slowest single block:

| Stream | 16 kHz, 10 ms blocks | 16 kHz, 50 ms blocks | 48 kHz, 10 ms | 48 kHz, 50 ms |
|---|---|---|---|---|
| F0 track, decided 50 ms late | 14.4 (worst 40) | 6.6 (worst 74) | 21.7 (worst 54) | 16.4 (worst 146) |
| live.py's STFT | 0.71 (worst 17) | 0.22 (worst 1.9) | 0.39 (worst 1.0) | 0.18 (worst 3.6) |

So the pitch keeps up only at 16 kHz in 50 ms blocks (two thirds of real
time), and batch `f0_track` on 3 s at 48 kHz ran out of memory under
Pyodide. Record therefore asks Web Audio for the page's rate (16 kHz)
and falls back to the microphone's own where the browser refuses; the
pitch is tracked only when the recording is at the page's rate. On Draw a
voice, `live.LivePitch` (sonore's `F0TrackStream`) runs beside the
picture; each stretch is drawn as gray dots on the pitch track as it is
heard, and once the recording is the page's and its last stretch has come,
Take the source and Copy the filter here send it with the measuring
request (`pitch`), and `draw_voice.measure_steps` uses it instead of
tracking the pitch again (`recorded_pitch`: cut or padded, unvoiced, to the
sound's length). It is `f0_track(..., delay=0.05)` of the recording as
recorded (before its peak is scaled to full scale for saving), so it can
differ from a fresh track by rounding. Checked with a stand-in microphone
under Pyodide: 4.8 s recorded, the pitch drawn while recording, and Take
the source done in 2.4 s with no pitch step.
