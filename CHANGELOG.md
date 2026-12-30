# Changelog

What changed in what sonore-sketch plays, and in the files it saves, with
the size of each change. A change to an existing tab's sound is listed
here; a new tab is not, since it has no old sound to compare with.
`tests/test_fingerprints.py` fails when a tab's sound moves, so every
entry below is a time its fixture was rewritten on purpose.

Sizes come from the fingerprints: a sound's level in 16 stretches of
time and in 24 frequency bands, compared before and after, with levels
below -100 dB counted as -100 dB. "Over time" is the largest change in
any stretch; "in bands" is the median and largest change over the bands.
The entries before 2026-12-30 were written on 2026-12-30 from the
fixture's history and the pull requests named.

The page has no releases; entries are dated by the day the change was
merged.

## 2026-12-30: Draw path keeps recordings' high frequencies and lays elevation along the path

- **Recordings opened from a file** that have sound above 8 kHz are now
  kept at 32 kHz, so Draw path's height cues reach them (#151). A file
  with nothing above 8 kHz (a share of its power below −60 dB) is decoded
  at 16 kHz as before and every tab plays it as it did. For a file kept
  at 32 kHz, the other tabs now hear a 16 kHz copy that Python makes with
  `scipy.signal.resample_poly`, where they heard the browser's own 16 kHz
  decode: in Chromium 159, on white noise at 44.1 kHz, it is +0.13 dB or
  less below 4 kHz, +0.9 dB at 5 to 6 kHz, +3.0 dB at 6 to 7 kHz, and
  +5.3 dB at 7 to 8 kHz, where Chromium's decode rolls off
  (`tools/measure_recording_rate.py`). Saved files hold such a recording
  at 32 kHz, about twice the size [estimate]. Microphone takes are
  unchanged (#156).
- **Draw path's elevation track** is laid along the path, as the speed
  track is, so changing the speed no longer moves where on the path the
  elevation changes, and changing the duration no longer stretches it
  (#152). It is saved as `"elevation_along"`. A file or link saved with
  `"elevation"` over time opens with the track converted: at every point
  of the path the sound uses, within 1.5° of the old elevation plus 0.01°
  of rounding (1.21° and 1.35° on the two paths tested). A rise drawn
  during a pause in a path drawn without a speed track becomes a step,
  and a path of no length keeps the track's first value. The
  fingerprints did not move: their states hold an elevation of 0.

## 2026-12-30: Cho's answers to the design reviews' questions

- **Erase modulation**, tones carrier: the tones now keep the source's
  timing, putting the edited envelopes, with the source's modulation
  phase, on tones (#133). Before, the phase was drawn at random, so the
  syllable rhythm was lost: with nothing erased on the 2 s syllable
  train, the result's envelopes correlated 0.358 with the source's and
  now 0.906 (`tools/measure_tones_timing.py`). The fingerprint case
  "tones" moved by at most 14.7 dB over time and, in bands, by a median
  of 2.9 dB and at most 64.8 dB; the largest drops are above 4 kHz,
  where the random phase's clipped envelopes had filled in the quiet
  bands. From about 90 Hz to 2.8 kHz its band levels are now within
  3.5 dB of the source carrier's case. The noise carrier is unchanged.
- **Links** carry only the tab shown and the tabs it takes its source
  from (#142); a link opened on the starting page's Draw speech goes from
  10,751 to 1,183 characters. The other tabs open at their defaults.
  Saved files still hold every tab, and old links keep opening.
- **Match a texture** has five boxes, one per class in the paper
  (Envelope marginals, Modulation power, Band correlation, C1, C2) where
  it had three (#137). A file or link saved with the three boxes opens
  with the same classes imposed and plays the same; the fingerprints did
  not move. Only C2 now needs 0.32 s.
- **Erase spectrogram** offers a 5 ms window besides the 32 ms default
  (#144), for erasing moments shorter than about 30 ms. The default and
  saved files play as before.

## 2026-12-30: smaller fixes from the design reviews

- **Draw a voice**: a time that falls on a breakpoint at 0 is now
  unvoiced, so an unvoiced run taken from a sound keeps its last 5 ms
  window and a run of one window is heard (#125). The fingerprint case
  "unvoiced gap, breathier", whose gap ends on the 5 ms grid, moved by at
  most 0.3 dB over time and, in bands, by a median of 0.15 dB and at most
  1.3 dB.
- **Draw path**: the HRIR file stores its directions as float64, so the
  −40° ring loads at −40° and a path at −40° and an azimuth of 45°, 135°,
  225°, or 315° renders instead of being refused (#130). The IRs are
  unchanged and the fingerprints did not move.
- **Erase modulation**: the clipping note now says that its figure is the
  first synthesis's, and that the iterations clip quietly and can clip
  more (#132): for the starting mask at 3 s it reads 14% where five
  iterations end at 22%. The sound is unchanged.
- **Draw modulation**: the measured picture's brightest color is now the
  brightest cell the plane shows (rates of 1 Hz and up), not a hidden
  slower one (#139). On the harmonic carrier the picture is 11 to 15 dB
  brighter at its top; the sound is unchanged.
- **Draw modulation**: a band's flat top now reaches at least 25 Hz
  either side of its center on the 50 Hz STFT bins, so a narrow band low
  down holds a bin (#140). A 1/6-octave band at 125 Hz kept 9.1% of the
  sound's power in the band and its skirts and now keeps 73.9%. Bands
  wider than 50 Hz are unchanged, and the fingerprints did not move.
- **The syllable train** (a source on Erase spectrogram, Erase
  modulation, Quilt a sound, Match a texture, and Draw a room): its F0
  falls from 130 to 90 Hz over its first 2 s and then holds, in seconds,
  instead of stretching the fall over the whole duration (#135). At 2 s,
  the default, it is the same sound. At other durations its pitch moves:
  at 1 s it ends at 110 Hz instead of 90. The 1 s fingerprint cases moved
  by: Erase spectrogram, syllables, at most 10.1 dB over time and, in
  bands, a median of 0.8 dB and at most 16.9 dB; Erase modulation on the
  source, 2.0 dB, 1.8 dB, 17.9 dB; Erase modulation on tones, 0.8 dB,
  1.1 dB, 3.8 dB; Match a texture, syllables, 7.3 dB, 0.7 dB, 6.9 dB; Draw
  a room, syllables, 4.4 dB, 1.6 dB, 18.6 dB. The largest band changes are
  where harmonics moved.
- **Draw path**: a new speed track is stored with the floor the sound
  already had (no speed below 1/20 of the fastest) and within the track's
  range, and the track and the top view now show the speed and the path
  heard, the path kept 25 cm from the head's center as the sound is
  (#131). The sound of a saved file is unchanged; a track drawn after
  this change keeps its shape where it was above the floor.
- **Match a texture**: with Correlations kept, a sound shorter than
  0.32 s is refused before synthesis with a message saying so, instead of
  failing partway (#127). Every sound that was made is unchanged.
- **Draw spectrogram**: a painting that gives silence on the harmonic
  carrier is refused with "nothing painted near a harmonic of F0" instead
  of sonore's "cannot normalize silence" (#134).
- **Draw a room**: "A real room, inverted" is labeled as inverted over
  the page's 50 Hz to 8 kHz (#128); the curve is unchanged.

## 2026-12-30: Scatter events refuses a noise band above its ceiling (#126)

- **Scatter events**: a noise burst whose band lies wholly above 0.45
  times the sampling rate (7200 Hz at 16 kHz) played silence with no
  message; it is now refused with a message. Every other sound is
  unchanged (the fingerprints did not move).

## 2026-12-30: Take the source gives back the breathiness (#124)

- **Draw a voice**, Take the source: the breathiness line it draws was
  near 0 whatever the source (a vowel drawn at 0.25 came back at 0.0012).
  It now comes back at 0.40 for 0.25 and 0.050 for 0.05
  (`tools/measure_breathiness_round_trip.py`), so a voice taken from a
  breathy source is heard noisier than before. A drawn voice, and a file
  saved before, play as they did: the fingerprints did not move.

## 2026-12-30: bands' gain applied once with iterations (#129)

- **Draw modulation** with bands and iterations on: the bands' gain was
  applied twice, so a band drawn at −20 dB played about 41 dB below a
  0 dB band; it now plays about 21 dB below. The fingerprint case
  "tones, band, 2 iterations" moved by at most 0.37 dB over time and, in
  bands, by a median of 8.6 dB and at most 13.6 dB; "harmonic, band,
  1 iteration" by at most 0.75 dB over time and, in bands, by a median of
  13.5 dB and at most 41.3 dB (the largest changes are in bands outside
  the drawn band, which were pushed down twice). Without bands, or at 0
  iterations, nothing changed.

## 2026-10-28: sonore 0.9.0 (#99)

- **Draw a voice** (its fingerprint case, "unvoiced gap, breathier")
  moved by at most 0.40 dB over time and, in bands, by a median of
  0.04 dB and at most 3.0 dB.
- **Draw path** comes out 2.8 dB louder before playback, because HRIRs
  resampled to 32 kHz now keep their gain. The page plays every tab at
  the same peak, so what is heard is the same (#99).

## 2026-10-20: tab ids (#90)

- Saved files and links name each tab by its label (`draw_speech`,
  `erase_modulation`, ...), in document version 3. Files and links with
  the old ids still open: the old ids are mapped on opening. No sound
  changed: the fingerprints passed with their stored values.

## 2026-10-20: sonore 0.8.0 (#89)

- **Draw speech:** Klatt no longer opens a voiced sound with a click; at
  most 0.22 dB over time.
- **Draw modulation:** tones start in zero phase and are filtered again
  by the filterbank, and the noise carrier is now a noise's fine
  structure. On tones, at most 0.77 dB over time and a median of 0.06 dB
  in bands; the three lowest bands and the top one, outside the
  filterbank's range, went from about 30 to 60 dB below the loudest band
  to silence. On noise with two iterations, at most 0.66 dB over time and
  in bands a median of 0.11 dB and at most 8.4 dB; on tones with a band
  and two iterations, at most 1.3 dB over time and a median of 11.2 dB
  in bands (at most 16.3 dB).
- **Erase modulation, tones carrier:** the same change to tones; at most
  0.56 dB over time and a median of 0.08 dB in bands, with the same four
  bands outside the filterbank's range now silent.
- **Quilt a sound:** one segment fewer, and the join is searched over
  every shift at the sound's ends (#89). Quilt a sound had no
  fingerprint case then, so its size was not measured.
- Draw spectrogram, Draw path, Scatter events, Erase spectrogram, and
  Erase modulation on the source did not change.

## 2026-10-14: the fingerprints (#58)

- `tests/test_fingerprints.py` started pinning each tab's sound. Changes
  before this date were not measured this way and are not listed.
