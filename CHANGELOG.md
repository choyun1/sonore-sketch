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
- Draw spectrogram, Draw path, Scatter events, Erase spectrogram and
  Erase modulation on the source did not change.

## 2026-10-14: the fingerprints (#58)

- `tests/test_fingerprints.py` started pinning each tab's sound. Changes
  before this date were not measured this way and are not listed.
