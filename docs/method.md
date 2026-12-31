# How the sound is made

Every sound is made by sonore 0.11, in `src/sonore_sketch/` (one module per
tab). The design documents in `docs/design/` hold the measurements behind
each choice; this page gives the method in one place, one tab at a time,
and [the guide](guide.md) explains the controls.

## Draw speech

The tracks are parameters of Klatt's (1980) cascade/parallel formant
synthesizer, given as breakpoints and interpolated in time
(`so.klatt_synthesize`). There is no iteration.

## Draw a voice

1. The pitch line is read every 5 ms, linearly between breakpoints; between
   two breakpoints at 0 the voice is unvoiced, and between a voiced one and
   one at 0 the voiced one's pitch is held, so it never glides down to 0.
2. The filter's curves (48 points equally spaced on the ERB scale) are a
   spectral envelope made by hand, `so.SpectralEnvelope`, which sonore reads
   linearly in time between moments and in dB between points; the
   breathiness is an aperiodicity made by hand, all noise where unvoiced.
3. `so.source_filter_synthesize` adds harmonics on the pitch, carrying
   `1 - breathiness` of the envelope's power, and white noise shaped to the
   rest (Fant, 1960, as WORLD resynthesizes: Morise et al., 2016). The
   harmonics follow the curve to within about 1 dB
   (`docs/design/tabs/draw_voice.md`, V2). They start in cosine phase, so
   each period is a sharp pulse, a little buzzier than a voice. The result
   is brought to one RMS.
4. Taking from a sound measures it as sonore analyzes a voice: its pitch
   with `so.f0_track`, its filter with `so.pitch_adaptive_envelope`
   (CheapTrick) and its noise share with `so.band_aperiodicity` (D4C)
   averaged over frequency, weighted by the envelope's power. The pitch
   becomes a line within a quarter of a semitone, unvoiced where the sound
   is; a copied curve is the envelope at the window nearest the moment, its
   loudest voiced window at 0 dB. Measuring takes about a second per second
   of sound natively.

## Draw harmonics

1. Each bar is a harmonic's amplitude in dB; those switched off are made at
   amplitude 0, so the others keep their phases, and those at or above
   8 kHz are left out. `so.harmonic_complex` adds the harmonics of the
   fixed F0 in the chosen phases (random ones drawn from the seed); each is
   heard at its bar's level to within 0.001 dB
   (`docs/design/tabs/draw_harmonics.md`, Q2). 10 ms raised-cosine ramps
   start and end it.
2. The tone is at RMS 1, and the page plays it at an RMS of −22.1 dBFS
   instead of scaling its peak to −1 dBFS as on the other tabs. No sum of
   64 harmonics is peakier than 64 equal ones in cosine phase, whose peak is
   √128 times the RMS (21.1 dB), so at that level no setting passes −1 dBFS,
   and the phases, which move the peak by up to 13.5 dB, leave the loudness
   alone (Q4, Q5).
3. The instrument shapes are one note each at mezzo-forte, measured by
   `tools/measure_instrument_spectra.py` from the University of Iowa Musical
   Instrument Samples (Fritts; anechoic): each harmonic's level over the
   note's middle second, following vibrato, power averaged. The diapason's
   are the sound pressure levels Harrison & Thompson-Allen (1998, Table II)
   give for harmonics 1 to 11 of middle C of one organ stop, measured in the
   hall.

## Draw spectrogram

The painting is read as an amplitude envelope over time and octaves,
bilinearly between cells, and `so.ripple_sound` puts it on a carrier, as
moving ripples are made (Kowalski et al., 1996), but with any envelope: 20
log-spaced tones per octave, the harmonics of F0 (weighted 1/√k for equal
energy per octave), or noise through a 1/24-octave filterbank. Each
component is multiplied by the envelope at its own frequency. A harmonic
carrier has components only at multiples of F0, so paint between them is
silent. There is no iteration.

## Erase spectrogram

The source is analyzed with a 32 ms Hann window every 8 ms
(`so.GaborFrame`). The mask is read at each coefficient, bilinearly in
amplitude, and multiplies it; `to_sound()` then gives the sound whose own
STFT is closest to the masked one (least squares; Griffin & Lim, 1984).
Neighboring coefficients overlap, so not every picture is a sound's
spectrogram, and the result panel shows what came back. With a 5 ms window
an erased band would come back at only −32 dB, which is why the window is
long (`docs/design/tabs/erase_spectrogram.md`, F-M2). There is no iteration.

## Draw modulation

This tab and Erase modulation share one description of a sound.
A cosine filterbank (McDermott & Simoncelli, 2011) splits it into bands
1/12 octave wide from 100 to 6400 Hz. Each band is a slow **envelope** (its loudness over time, sampled
at 1 kHz) times a fast **fine structure** (what is under the envelope).
The envelopes form an array, band by time, and its 2-D Fourier transform
is the **modulation spectrum** (Chi et al., 1999; Singh & Theunissen, 2003): **rate** (Hz) along time and **density**
(cycles/octave) along frequency. A positive rate with a positive density
is a downward sweep, a negative rate an upward one, and density 0 is
modulation shared by every band.

The spectrum the plane shows is only the transform's magnitude. Two
phases are missing from it, and something has to supply them before
there is a sound again:

- the **modulation phase**: when each event happens and how the bands
  line up;
- the **fine structure** under each band's envelope.

The **carrier** is what supplies them. Both tabs go back to sound by
the same three steps: magnitudes (drawn or edited) and a modulation phase
make envelopes by the inverse 2-D transform; the envelopes multiply each
band's fine structure; the bands are summed. The result is normalized to
RMS 1.

1. **Magnitudes from the blobs.** Each blob is a Gaussian patch of power
   over log rate and density; the patches add, are mirrored so that
   (rate, density) and (−rate, −density) match (as every real envelope's
   spectrum does), and their square root is scaled so that the envelopes
   vary about a mean of 1 by the **depth** (the RMS of the envelopes about
   their mean). Every band gets the same mean: a drawing sets modulation,
   not a spectral shape (`ModulationSpectrum.from_blobs`).
2. **The modulation phase is drawn at random** from the seed. **New draw**
   changes the seed: the same spectrum, another sound.
3. **Envelopes** come from the inverse 2-D transform. They cannot go below
   zero, so a draw that would need it is refused, with the largest depth
   that fits; within 10% of the depth asked, the sound is made at that
   depth instead.
4. **Fine structure**: a steady tone at each band's center (tones), each
   band of a noise (noise), or each band of a harmonic complex on F0
   (harmonic). The envelopes multiply it and the bands are summed.
5. **Bands**, if any are drawn, are applied last as a time-varying filter:
   a 20 ms STFT whose gain is the band's level within half its width of
   its center, a raised-cosine skirt of 1/6 octave on each side, and
   −60 dB outside every band.

**Iterations.** Putting envelopes on a fine structure is not the end of
the story: a fine structure that fluctuates within a band (noise, or a recording's own) adds
modulation of its own, so the sound, analyzed again, has a modulation
spectrum that differs from the target. Iterations search for a sound
that comes closer, as Griffin and Lim (1984) do for a spectrogram. Each
round:

1. analyzes the current sound through the same filterbank;
2. keeps its fine structure and its modulation phase;
3. imposes the target's magnitudes again (the drawing, or the edited
   source) to make new envelopes, clipped at zero;
4. puts those envelopes on that fine structure, and sums the bands.

Each round costs one analysis and one synthesis, so the page shows a
progress bar and drops a search when the drawing changes.

On this tab (0–10, default 0), without bands that is the whole search.
With bands it goes back and forth between the two constraints
(`blobs._toward_blobs`): each round divides the envelopes by the gain the
bands gave them, so the bands' own shape and motion are not what the
blobs act on; imposes the blobs' magnitudes on what is left; multiplies
the gain back; and puts the bands on again. The blobs then shape the
modulation *inside* the bands. Ten rounds give back most of what the bands
cost the blobs (+3–7.5 dB on tones and +11–15 dB on noise, in how far the
measured result stands out where the blobs are drawn over where they
are not) and get 85–95% of what 50 do, at a ceiling set by the bands'
width (`docs/design/tabs/bands.md`, K-M5 and K-M5a). On the harmonic carrier
iterations are offered only with bands: without them the harmonics that
share each band beat at F0 and pull the search away (K-M5b).

**The Result panels** of both modulation tabs analyze the sound that came
out the same way as the plane: the same filterbank, envelopes at 1 kHz, and the 2-D transform.
With bands, each band's envelope is first divided by the bands' gain and
weighted by it, so what is shown is the modulation inside the bands, the
same quantity the blobs draw, and the two can be compared directly.

## Erase modulation

1. The source is analyzed as above, which keeps both the magnitudes and
   the source's own modulation phase.
2. The mask is a gain on the magnitudes: 0 dB keeps a cell, −60 dB removes
   it. It is read at each cell of the analysis (the center column covers
   rates under 1 Hz) and averaged with its mirror image
   (`ModulationSpectrum.with_gain`).
3. Envelopes are rebuilt from the edited magnitudes and the **source's own
   modulation phase**, so the sound keeps its timing wherever nothing was
   erased. Envelopes that come out below zero are clipped, and the note
   under the plane says how many; this is why boosting barely works and
   erasing does (`docs/design/tabs/erase_modulation.md`, E-M5).
4. The fine structure is the source's own, or tones, or noise, as chosen.

**Iterations** (0–20, default 5) are the search described under Draw
modulation, here sonore's own `to_sound(iterations=n)`, taken one round at
a time. On the source's own fine structure an erasure is barely heard
without it: removing every rate above 4 Hz leaves 2.5 dB less power at
6–40 Hz with no iterations, 11.6 dB with 5, and 14.7 dB with 20 (`erase_modulation.md`, E-M3).

## Draw path

1. The stroke on the top view keeps the pointer's own timing, so how fast
   you draw is how fast the sound moves; it is stretched to the page's
   duration. Its points are put every 10 ms and smoothed with a 30 ms
   Gaussian, which takes out the speed changes the pointer adds at every
   screen frame (`docs/design/tabs/draw_path.md`, W-M2). The speed track
   under the top view starts as that drawn speed; drawing on it sets the
   speed along the path instead, from its start to its end (W7), scaled so
   the trip takes the duration and never slower than 1/20 of its fastest
   (W8).
2. Each point keeps its direction and distance around the listener (at
   least 25 cm from the head's center), and the elevation track lifts it
   on the sphere of that distance, from −40° to 90°, the range MIT
   measured. The elevation track is laid out along the path, as the speed
   track is (W12); a file saved before 2026-12-30, with the elevation over
   time, has it converted when it opens (W11).
3. sonore's `move_sound` renders the source along the path through the
   MIT KEMAR HRIRs (Gardner & Martin, 1995; `src/sonore_sketch/data/`):
   each ear hears the sound through its own smoothly changing delay and
   the HRIRs interpolated between measured directions. They were measured
   at 1.4 m only, so nearer and farther change only the level (1/r) and
   the delay, and their files leave out the travel time from 1.4 m, which
   the tab puts back so nearer paths render (W-M1). With **Room**, a
   synthetic stereo room response (`so.synth_ir`, RT60 0.6 s) is added,
   and it stays put while the source moves.
4. The sound is made at 32 kHz rather than the page's 16 kHz, since the
   cues that change most with elevation lie above 8 kHz (W-M4). It is
   played and saved in stereo, both ears at one gain. For those cues to
   reach a recording, the page keeps a file that has sound above 8 kHz at
   32 kHz (W9); a recording made with the microphone is kept at the page's
   16 kHz, so it has none.

## Draw a room

1. The curve is 64 RT60s, equally spaced in log frequency from 50 Hz to
   8 kHz. sonore's `synth_ir` reads it at the centers of its 32 cosine
   bands (20 Hz to 8 kHz at 16 kHz), linearly in log frequency and log
   RT60, held flat below 50 Hz. A real room is sonore's own
   (`band_rt60s`), the regressions of Traer & McDermott (2016) on 271
   rooms, scaled so its median is the RT60 asked for.
2. `synth_ir` splits Gaussian noise drawn from the seed into those bands,
   multiplies each by an exponential decay that falls 60 dB in its band's
   RT60, starting at the paper's level for that band, and sums them: two
   such tails, one per ear, and one direct sound at the chosen ratio to
   their energy.
3. The source, at the page's duration, is convolved with it and brought to
   the page's level; the tail runs on past the duration.
4. `so.measure_rt60` measures the room back, from its tail alone: each of
   30 bands' Schroeder decay from −5 to −25 dB, extended to −60 dB. In
   most bands it is within about 5% of the curve
   (`docs/design/tabs/draw_room.md`, V3).

## Scatter events

1. The event is made with sonore's own functions (`exponential_chirp`,
   `pure_tone`, `harmonic_complex`, or `gaussian_noise` through a
   Butterworth bandpass, under a Hann window; the impact is
   `gaussian_noise` under an exponential decay, through a causal
   4th-order Butterworth lowpass, `butter_filter`, so its onset stays
   sharp). It lasts eight time constants, and at least 50 ms.
2. sonore's `event_train` copies it. The intervals are drawn from a gamma
   distribution with mean 1 s and shape set by Regularity, and the drawn
   rate is `event_train`'s `rate_scale`, so the track is the rate in
   events per second at each moment. Each copy's level (dB) and pitch
   (cents) are drawn from normal distributions; a higher copy is also
   shorter, as a tape played fast is. The sound is brought to one RMS, since its
   power grows with the rate.
3. The pictures under it are sonore's `ModulationSpectrogram` of the
   sound: 16 cosine bands from 100 Hz, envelopes at 1 kHz, and one
   window for every modulation rate (an STFT of each envelope), every
   20 ms. The window is a third of the sound, at most 1 s; the rates go
   from two cycles per window (2 Hz from a 3 s sound on) to 64 Hz. One
   window keeps the gray edges the same at every rate; windows of three
   cycles of each rate, as on sonore's gallery page, leave the slow
   rates of a short sound almost all gray. Depth is the modulation's amplitude over the envelope's
   local mean (0 dB is 100% modulation), shown over its top 30 dB. With
   16 bands the lowest is 72 Hz wide, so no rate is faster than a band
   is wide; only the ends, where the window runs off the sound, cannot be
   measured. They are gray in the pooled picture, and there the band
   picture shows the nearest moment that was measured. Pooled depth weights the bands
   by their level. It is a one-way view: it drops the fine structure, the
   modulation phase and rates above 64 Hz.

## Quilt a sound

1. The source is made at the page's duration (a drawing tab's sound as that
   tab makes it, in mono) and cut into as many whole
   segments as fit; what is left over after the last one is not used.
2. sonore's `quilt` orders them (Overath et al., 2015): the first is drawn
   at random from the seed; after each segment comes the unused one whose
   join changes the cochleagram (30 ERB-spaced cosine bands, Hilbert
   envelopes raised to the power 0.3) by as much as the source changed
   after that segment, comparing the last 30 ms of one segment with the
   first 30 ms of the next.
   The source's own next segment never follows, and its last segment only
   ends the quilt.
3. The segments are joined with 30 ms raised-cosine cross-fades, each one
   moved by up to 15 ms to line its waveform up with what precedes it, and
   with ramps that keep the level across a join of unlike segments
   (sonore's `splice`).
4. Each segment is used at most once, and one is kept spare so that the
   rule always has a choice left, so the quilt is all but one of the
   source's whole segments. The rest of the page's duration, less than two
   segments, is silent.

## Match a texture

1. The source is made at the page's duration, as on Quilt a sound, and
   sonore's `TextureStats.measure` measures its statistics with the paper's
   model (McDermott & Simoncelli, 2011) at 20 kHz: 30 cochlear bands from
   20 Hz to 10 kHz, envelopes compressed (power 0.3) and taken at 400 Hz,
   20 modulation bands on each.
2. sonore's texture synthesis starts from Gaussian noise drawn from the
   seed and, in each iteration, imposes the statistics kept on each band
   in turn, then sets each band's variance to the source's (the spectrum,
   imposed whatever is kept) and resynthesizes. The page runs one
   iteration at a time, each starting from the last, so it can show
   progress; that gives the same sound as running them together
   (`docs/design/tabs/match_texture.md`, V4). All its filtering is
   circular, so the result loops seamlessly.
3. The result is brought back to the page's rate and level, and its
   statistics are measured again and compared with the source's: the bars
   are sonore's SNR per class, from -20 to 60 dB.

## References

Assmann, P. F., Ballard, W. J., Bornstein, L., & Paschall, D. D. (1994).
Track-Draw: A graphical interface for controlling the parameters of a
speech synthesizer. *Behavior Research Methods, Instruments, & Computers*,
*26*(4), 431–436. https://doi.org/10.3758/BF03204661

Atlas, L., & Shamma, S. A. (2003). Joint acoustic and modulation
frequency. *EURASIP Journal on Advances in Signal Processing*, *2003*(7),
668–675. https://doi.org/10.1155/S1110865703305013

Chi, T., Gao, Y., Guyton, M. C., Ru, P., & Shamma, S. (1999).
Spectro-temporal modulation transfer functions and speech intelligibility.
*The Journal of the Acoustical Society of America*, *106*(5), 2719–2732.
https://doi.org/10.1121/1.428100

Douglas, D. H., & Peucker, T. K. (1973). Algorithms for the reduction of
the number of points required to represent a digitized line or its
caricature. *Cartographica*, *10*(2), 112–122.
https://doi.org/10.3138/FM57-6770-U75U-7727

Fant, G. (1960). *Acoustic theory of speech production*. Mouton.

Fritts, L. (1997–). *University of Iowa Musical Instrument Samples*
[Audio recordings]. University of Iowa Electronic Music Studios.
https://theremin.music.uiowa.edu/MIS.html

Gardner, W. G., & Martin, K. D. (1995). HRTF measurements of a KEMAR.
*The Journal of the Acoustical Society of America*, *97*(6), 3907–3908.

Glasberg, B. R., & Moore, B. C. J. (1990). Derivation of auditory filter
shapes from notched-noise data. *Hearing Research*, *47*(1–2), 103–138.
https://doi.org/10.1016/0378-5955(90)90170-T

Griffin, D. W., & Lim, J. S. (1984). Signal estimation from modified
short-time Fourier transform. *IEEE Transactions on Acoustics, Speech, and
Signal Processing*, *32*(2), 236–243. https://doi.org/10.1109/TASSP.1984.1164317

Harrison, J. M., & Thompson-Allen, N. (1998). Steady-state spectra of
diapason class stops of the Newberry Memorial organ, Yale University.
*The Journal of the Acoustical Society of America*, *103*(1), 626–629.
https://doi.org/10.1121/1.421134

Klatt, D. H. (1980). Software for a cascade/parallel formant synthesizer.
*The Journal of the Acoustical Society of America*, *67*(3), 971–995.
https://doi.org/10.1121/1.383940

Kowalski, N., Depireux, D. A., & Shamma, S. A. (1996). Analysis of dynamic
spectra in ferret primary auditory cortex. I. Characteristics of
single-unit responses to moving ripple spectra. *Journal of
Neurophysiology*, *76*(5), 3503–3523. https://doi.org/10.1152/jn.1996.76.5.3503

McDermott, J. H., & Simoncelli, E. P. (2011). Sound texture perception via
statistics of the auditory periphery: Evidence from sound synthesis.
*Neuron*, *71*(5), 926–940. https://doi.org/10.1016/j.neuron.2011.06.032

Morise, M., Yokomori, F., & Ozawa, K. (2016). WORLD: A vocoder-based
high-quality speech synthesis system for real-time applications. *IEICE
Transactions on Information and Systems*, *E99-D*(7), 1877–1884.
https://doi.org/10.1587/transinf.2015EDP7457

Overath, T., McDermott, J. H., Zarate, J. M., & Poeppel, D. (2015). The
cortical analysis of speech-specific temporal structure revealed by
responses to sound quilts. *Nature Neuroscience*, *18*(6), 903–911.
https://doi.org/10.1038/nn.4021

Peterson, G. E., & Barney, H. L. (1952). Control methods used in a study
of the vowels. *The Journal of the Acoustical Society of America*, *24*(2),
175–184. https://doi.org/10.1121/1.1906875

The Pyodide development team. (2021). *pyodide/pyodide* [Computer
software]. Zenodo. https://doi.org/10.5281/zenodo.5156931

Singh, N. C., & Theunissen, F. E. (2003). Modulation spectra of natural
sounds and ethological theories of auditory processing. *The Journal of the
Acoustical Society of America*, *114*(6), 3394–3411.
https://doi.org/10.1121/1.1624067
