<h1><a href="https://choyun1.github.io/sonore/gallery/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/logo/sonore-sketch-banner-mark-dark.svg"><img alt="sonore" src="docs/logo/sonore-sketch-banner-mark-light.svg" height="56"></picture></a><picture><source media="(prefers-color-scheme: dark)" srcset="docs/logo/sonore-sketch-banner-name-dark.svg"><img alt="sonore-sketch" src="docs/logo/sonore-sketch-banner-name-light.svg" height="56"></picture></h1>

[![tests](https://github.com/choyun1/sonore-sketch/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/choyun1/sonore-sketch/actions/workflows/test.yml) [![pages](https://github.com/choyun1/sonore-sketch/actions/workflows/pages.yml/badge.svg?branch=main)](https://github.com/choyun1/sonore-sketch/actions/workflows/pages.yml) [![sonore 0.11](https://img.shields.io/badge/sonore-0.11-blue)](https://pypi.org/project/sonore/) [![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](pyproject.toml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE.txt)

sonore-sketch is a web page for drawing pictures of sound and hearing the
result. Each of its tabs gives one of [sonore](https://github.com/choyun1/sonore)'s
ways of making sound a surface to draw on. You can draw speech as formant
and pitch tracks, draw a voice as its source and its filter separately, or
paint a spectrogram or a modulation spectrum and hear what sonore makes of
it. You can also open a recording and erase parts of its spectrogram or of
its modulation spectrum, copy one short event at a rate you draw until the
events pile up into a texture, or cut a sound into short segments and hear
them in a new order, as a sound quilt. sonore makes every sound, in your
browser (Python under Pyodide), and this project is only the interface.

The page itself, with its twelve tabs, runs [in your browser](https://choyun1.github.io/sonore-sketch/)
with nothing to install. [sonore's gallery](https://choyun1.github.io/sonore/gallery/)
shows what the library can do, with each sound playable next to its plots,
and [sonore live](https://choyun1.github.io/sonore/live/) runs sonore's
streaming analyses on your microphone in the browser, one block of sound at
a time.

<table><tr>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=draw-speech"><img alt="The Draw speech tab: formant tracks over the spectrogram of sonore saying its name, with the F0 and voicing tracks below" src="docs/screenshots/draw-speech.png"></a><br><sub>On <b>Draw speech</b>, Klatt's synthesizer speaks the formant, F0, voicing, and noise tracks you draw.</sub></td>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=draw-spectrogram"><img alt="The Draw spectrogram tab: &quot;sonore&quot; written by hand on a spectrogram, and the waveform of the sound it makes" src="docs/screenshots/draw-spectrogram.png"></a><br><sub>On <b>Draw spectrogram</b>, you hear a sound whose spectrogram is the painting.</sub></td>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=draw-path"><img alt="The Draw path tab: a path drawn round the listener, seen from above, from front left to front right, with its speed and elevation tracks below" src="docs/screenshots/draw-path.png"></a><br><sub>On <b>Draw path</b>, a sound moves round your head along the path you draw (use headphones).</sub></td>
</tr><tr>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=draw-a-voice"><img alt="The Draw a voice tab: a pitch line and a breathiness track over time, the filter's curve at one of three moments, and the voice's spectrogram" src="docs/screenshots/draw-a-voice.png"></a><br><sub>On <b>Draw a voice</b>, you draw a voice's source and its filter separately.</sub></td>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=draw-a-room"><img alt="The Draw a room tab: a real room's RT60 across frequency with the RT60 measured back as dots, the room's impulse response, and a syllable train heard in it" src="docs/screenshots/draw-a-room.png"></a><br><sub>On <b>Draw a room</b>, you draw how long a room rings at each frequency.</sub></td>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=match-a-texture"><img alt="The Match a texture tab: rain and noise made to have its texture statistics, one above the other as spectrograms, with the result's waveform" src="docs/screenshots/match-a-texture.png"></a><br><sub>On <b>Match a texture</b>, noise is given a sound's statistics and nothing else.</sub></td>
</tr></table>

sonore-sketch is under active development, and so is sonore. A saved
drawing names the version that made it, but a later version may make a
different sound from it.

<!-- Contents: one entry per ## section, in order (tests/test_readme.py checks it). -->
<table><tr><td>

<small><b>Contents</b><br>
1&ensp;Using it<br>
&emsp;1.1&ensp;[The tabs](#the-tabs)<br>
&emsp;1.2&ensp;[Using the page](#using-the-page)<br>
&emsp;1.3&ensp;[The same sound in Python](#the-same-sound-in-python)<br>
2&ensp;Background<br>
&emsp;2.1&ensp;[How the sound is made](#how-the-sound-is-made)<br>
&emsp;2.2&ensp;[References](#references)<br>
3&ensp;The project<br>
&emsp;3.1&ensp;[Development](#development)<br>
&emsp;3.2&ensp;[Design documents](#design-documents)<br>
&emsp;3.3&ensp;[How sonore-sketch was developed](#how-sonore-sketch-was-developed)<br>
&emsp;3.4&ensp;[Credits](#credits)<br>
&emsp;3.5&ensp;[License and citation](#license-and-citation)</small>

</td></tr></table>

## The tabs

| Tab | You draw | You hear | State |
|---|---|---|---|
| **[Draw speech](https://choyun1.github.io/sonore-sketch/#tab=draw-speech)** | tracks over time: formants (F1–F5) and their bandwidths, F0, voicing (AV), frication (AF), aspiration (AH) and the nasal zero (FNZ) | the speech Klatt's (1980) synthesizer makes from them, after Track-Draw (Assmann et al., 1994) | built |
| **[Draw a voice](https://choyun1.github.io/sonore-sketch/#tab=draw-a-voice)** | the source and the filter apart: a pitch line (with unvoiced stretches) and how breathy the voice is, over time; and the filter as a curve of level over frequency at a few moments | the voice they make together, its vowel following the curves and its pitch the line (sonore's `source_filter_synthesize`; Fant, 1960) | built |
| **[Draw harmonics](https://choyun1.github.io/sonore-sketch/#tab=draw-harmonics)** | the level of each harmonic of a steady tone, as bars, as on a graphic equalizer, from a schwa, an instrument at middle C (flute, clarinet, trumpet, violin, organ diapason) or a textbook shape; its F0 and its phases | the tone, its timbre following the bars, played at one loudness whatever its phases (sonore's `harmonic_complex`) | built |
| **[Draw spectrogram](https://choyun1.github.io/sonore-sketch/#tab=draw-spectrogram)** | level painted on time × log-frequency | a sound whose spectrogram is the painting (sonore's `ripple_sound`) | built |
| **[Erase spectrogram](https://choyun1.github.io/sonore-sketch/#tab=erase-spectrogram)** | erasures on a sound's spectrogram (a syllable train, the Draw speech tab's sound, or a recording) | what is left of the sound (sonore's least-squares STFT resynthesis) | built |
| **[Draw modulation](https://choyun1.github.io/sonore-sketch/#tab=draw-modulation)** | blobs on a modulation spectrum (rate × density), and optional frequency bands | a sound with that modulation (sonore's `ModulationSpectrum.from_blobs`), confined to the bands | built |
| **[Erase modulation](https://choyun1.github.io/sonore-sketch/#tab=erase-modulation)** | erasures on a sound's modulation spectrum (a syllable train, the Draw speech tab's sound, or a recording) | the sound with that modulation taken out (sonore's `ModulationSpectrum.with_gain`) | built |
| **[Draw path](https://choyun1.github.io/sonore-sketch/#tab=draw-path)** | a path around the listener on a view from above, its speed along the path, and its elevation along the path | the sound moving along it, one channel per ear, for headphones (sonore's `move_sound`, through the MIT KEMAR HRIRs; Gardner & Martin, 1995) | built |
| **[Draw a room](https://choyun1.github.io/sonore-sketch/#tab=draw-a-room)** | a room's RT60 (how long it rings) across frequency, from a real room, a flat one, or an inverted one, and how loud the direct sound is | a sound in that room, its tail in each ear on its own, and the RT60 measured back from the room made (sonore's `synth_ir`; Traer & McDermott, 2016) | built |
| **[Scatter events](https://choyun1.github.io/sonore-sketch/#tab=scatter-events)** | the rate of one short event over time (a chirp, a tone pip, a noise burst, or an impact), with sliders for the timing's regularity and the spread of levels and pitches | the copies, from single events to a texture (sonore's `event_train`), and their modulation spectrogram, which follows the sound as it plays (sonore's `ModulationSpectrogram`; Atlas & Shamma, 2003) | built |
| **[Quilt a sound](https://choyun1.github.io/sonore-sketch/#tab=quilt-a-sound)** | nothing: a sound (a syllable train, rain, a recording, or the sound of the Draw speech, Draw spectrogram, Draw modulation, or Scatter events tab), the segment length, and a seed | the sound's segments in a new order, each join chosen to change the sound as the sound itself changed (sonore's `quilt`; Overath et al., 2015) | built |
| **[Match a texture](https://choyun1.github.io/sonore-sketch/#tab=match-a-texture)** | nothing: a sound (as on Quilt a sound), which classes of its texture statistics to keep, the iterations, and a seed | noise made to have those statistics of the sound and nothing else (sonore's texture synthesis; McDermott & Simoncelli, 2011), and how well each class matches | built |

## Using the page

Each tab's starting drawing plays at once: its sound is made ahead of time.
Your own drawings are made by Python, NumPy, SciPy, and sonore in the browser,
which take several seconds to start on every visit even when the browser has
them cached; the first visit also downloads them. The page ships these
modules already compiled, which saves about 2 s of the wait
(`docs/design/startup.md`). You can draw while they load. After that, a sound is made
each time you finish a change.

These controls work the same way on every tab.

- **Play** (or Space) plays the sound. Tick **Auto-play** to hear each
  change as soon as it is drawn (for sounds up to 3 s).
- The **duration** (up to 30 s on every tab) stretches everything drawn.
  Longer sounds take longer to make: 30 s takes about 3–20 s on most tabs
  in the browser, and about 3 minutes on Erase modulation with its 5
  iterations.
- **Undo** and **Redo** (Ctrl+Z, Ctrl+Shift+Z, or Ctrl+Y) cover every change.
  **Clear** blanks the tab you are on (Draw speech, which cannot be
  silent, goes to a steady neutral vowel, a schwa), keeping the duration.
  **Reset** puts the tab back as it was when the page opened, or when you
  last opened a file or link, at that duration. Undo brings yours back
  after either.
- **Save** writes the drawing as JSON, **Open** reads it back, **Link**
  copies an address that opens it, and **WAV** saves the sound. A saved
  file or a link opens on the tab it was made on. A link holds only the
  tab it was made on and any tab whose sound that tab uses; the other tabs
  open at their starting drawings.
- Every sound is played and saved at the same peak level (−1 dBFS), so a
  change that only turns the whole sound down is not heard; erasing a
  loud part makes the rest louder.
- **Log** shows what the page did and any errors, with Python's traceback.
  Its **Copy** puts the log, the versions, and the current drawing on the
  clipboard, for a bug report.

**Draw speech.** Select a track with its button, by clicking its line, or with
the keys 1–5 for F1–F5, 0 (or `` ` ``) for F0, and V, S, H, and Z for AV, AF, AH, and FNZ. The tools have keys too:
P, L, and F. **Point** adds a breakpoint or drags one;
double-click removes it. **Line** replaces a span with a straight line.
**Freehand** draws a stroke, kept as the fewest breakpoints within a small
tolerance (Douglas & Peucker, 1973). With any tool, dragging a breakpoint's circle up or down moves
it; with Line or Freehand, dragging from a circle along time draws from it
instead. **Bandwidths** shows a strip for the selected formant's bandwidth, and the **F0 axis** can be
spaced in octaves (Log, from 20 to 800 Hz) or in Hz (Linear). **Spectrogram up to** sets the top of the spectrogram's frequency axis, and so how high formants can be drawn: 4 kHz
(the most room for F1–F3), 5 kHz (the default, with F4 and F5), or 8 kHz, where most of the hiss of /s/ is. Unticking **Show formant tracks** hides
F1–F5 to show the spectrogram under them; they still shape the sound, and selecting one shows them again.
Draw speech starts with sonore saying its name. Its consonants come from three more tracks: **AF**
(frication, the hiss of /s/, through the high formants) and **AH** (aspiration, breath) in the Noise
strip, and **FNZ**, the nasal zero, drawn with the formants (raised above 250 Hz for /n/ or /m/).
Drawing AF in a drawing with the high formants' levels all off turns them on, at the /s/'s settings.

**Draw a voice.** The voice is drawn in two parts that do not touch: its
**source** (the larynx) and its **filter** (the vocal tract). On the source's
tracks, drag to draw the **pitch** (50 to 500 Hz, in octaves), or with the
**Unvoice** brush drag across a stretch to take its pitch out: there the
filter shapes noise alone, as in a whisper. Under it, the **breathiness**
is the share of the voice's power that is noise, at every frequency. The
filter is a curve of level over frequency (on the ERB scale of Glasberg &
Moore, 1990, 50 Hz to
8 kHz, 60 dB tall) at each of a few **moments**, the marks on the strip
under the tracks, and between two moments the curve blends from one to the
other. Press a mark to choose its moment and draw its curve below (the
others show faint, and while the sound plays, a dashed curve shows the one
heard); drag a mark to move it; double-click the strip, or **Add moment**,
to add one with the curve heard there; **Set to a vowel** gives the chosen
moment a vowel's curve (Peterson & Barney's, 1952, men's formants). It starts as ah, ee, oo on a falling pitch. Change
the pitch and the vowels stay; change the curves and the pitch stays.
**Clear** leaves a steady 100 Hz buzz through one flat curve. Or start
from a sound: choose it in the **Source** list (as on Quilt a sound) and
**Take the source** to make the pitch and breathiness its own, or **Copy
the filter here** to make the chosen moment's curve its filter at that
time. Put one voice's source under another's filter, or a voice's filter
over a drawn pitch. **Record** here and the pitch is tracked as you sing or
speak, drawn in gray on the pitch track, so Take the source does not have
to track it again.

**Draw harmonics.** A steady tone with a bar for the level of each of its
harmonics, 0 to −60 dB. Drag across the bars to set them, as on a graphic
equalizer; drag into the **off** strip under the axis to switch harmonics
off. Pointing at a bar shows its frequency and level. **F0** moves every
harmonic and keeps its level, so the shape of the spectrum moves with the
pitch; **Harmonics** sets how many bars there are (up to 64; those at or
above 8 kHz are grayed and not heard). **Shape** sets the bars: it starts on
a **schwa** (Draw speech's neutral vowel, on 100 Hz), and offers a
**flute**, **clarinet**, **trumpet** and **violin** at middle C, measured
from the University of Iowa's recordings, an **organ diapason** (Harrison
& Thompson-Allen, 1998), and textbook shapes (flat, 1/n, odd only, no
fundamental, one harmonic up). **Phases** changes the waveform but not the
spectrum: in cosine phase each period is one sharp pulse, in Schroeder
phase a flat sweep, as the three periods drawn under the bars show. This
tab plays at one loudness (an RMS of −22.1 dBFS) rather than at one peak,
so changing the phases changes the sound, not how loud it is. **Clear**
sets every bar to 0 dB.

**Draw spectrogram.** It starts with "sonore" written by hand on the
harmonic carrier at 50 Hz. Drag to paint at the brush's level (0 dB is the
loudest); right-drag or **Erase** paints silence (B and E switch between
them). Size and Softness shape the brush. **Range**
sets the frequencies painted, 100–6400 Hz to start with; changing it keeps
what is painted inside the new range. The **carrier** is what the painting
shapes: log-spaced tones, harmonics of an F0, or noise. The harmonic
carrier sounds only at multiples of F0, which show as faint dashed lines;
paint between them is silent.

**Erase spectrogram.** Choose a **source**, as on Erase modulation: a
syllable train, the Draw speech tab's sound, or a recording (**Open audio
file…** or **Record**); a recording opened on either tab can be the other's source too.
The plane shows the source's spectrogram from 0 Hz to half the sampling
rate, on a linear axis so harmonics are evenly spaced lines. Paint on it to
erase that part of the sound (right-drag or **Restore** brings it back);
**Erase**'s **Depth** goes down to -60 dB, which removes it (E and R switch
between Erase and Restore; Erase never makes something already erased
come back). The **Result** panel shows the spectrogram of what came out, in the same
window and on the same scale, with what you erased outlined, and its
waveform. When the duration changes, erasures on a recording or the
syllable train stay at their seconds (those sounds are not stretched),
while on the Draw speech sound they stretch with it. The **Window** list
sets the spectrogram the erasing is done on: 32 ms, the default, keeps a
cut in frequency such as a harmonic as painted, and 5 ms keeps a cut in
time shorter than about 30 ms, such as a click.

**Draw modulation.** It starts with one blob and one band, two octaves
wide round 500 Hz. The **Design** panels are what you draw: click the plane to
add a blob, drag it to move it, and drag its squares to change its width
and height (up to 8 blobs). **Add band** confines the sound to a band of
frequencies that you reshape on the spectrogram with Point, Line or
Freehand (P, L, F); Delete removes the selected blob, band, or breakpoint. The **Result** panels are measured from the sound that came out:
its own modulation spectrum and its waveform, beside what you drew. The
carrier (tones, harmonic, or noise), the modulation depth, and the seed
(**New draw** hears another random draw with the same spectrum) are below.

**Erase modulation.** Choose a **source**: a syllable train made at the
page's duration, the Draw speech tab's sound, or a recording (**Open audio
file…**, or **Record** from the microphone, which shows the recording's
spectrogram as it is made; either sets the duration to the recording's, up
to 30 s). Each
sound made shows the source's modulation spectrum on the plane, with a
center strip for rates under 1 Hz. Paint on it to erase that modulation
(right-drag or **Restore** brings it back; E and R switch between them);
**Erase**'s **Depth** goes down to -60 dB, which removes it. The presets replace the mask: keep the rates
below some Hz, or remove the downward or upward sweeps. The **carrier** is
the source's own fine structure, tones, or noise; **Iterations** search for
a sound whose own modulation comes closer to the edit, which the source's
own fine structure needs to be heard well. The **Result** panels show the
sound that came out: its own modulation spectrum, measured, with what was
erased outlined over it, its spectrogram, and its waveform. When an edit needs
envelopes below zero, sonore clips them and a note under the plane says how
much. A recording is kept in saved files but never in links.

**Draw path.** Use headphones. It starts with noise passing in front of
you from left to right. Drag on the top view, seen from above with you at
its center, to draw where the sound goes: how fast you draw is how fast it
moves, stretched to the duration. Drag on the **speed** track below it to
change how fast it goes along the path (the duration sets the average);
**Even speed** makes it one speed from start to end, and **Speed as
drawn** goes back to the speed you drew. Drag on the **elevation** track to
raise or lower it, from −40° to 90°. Like the speed track, it runs along the
path, so a change of speed leaves each rise where it was; **Elevation back to 0°**
puts the whole path at ear height. The **source** is noise, a syllable
train, the Draw speech tab's sound, or a recording, and the **room** is dry
or a room's reverberation. The head is MIT's KEMAR mannequin, measured at
1.4 m (the dashed ring): nearer and farther change only the level and the
delay, and height comes through weakly, since it is heard through the
shape of your own ears, and these are the mannequin's.

**Draw a room.** Use headphones. It starts with the syllable train in a
real room of 1 s: mid frequencies ring longest, lows and highs die sooner.
Drag on the curve to draw how long the room rings at each frequency, its
RT60 (the time it takes to fall 60 dB), from 0.1 to 10 s, on log axes from
50 Hz to 8 kHz. **Start from** redraws the curve as a real room, a flat one
(the same RT60 everywhere) or a real room inverted (slow where real rooms
are fast, which listeners hear as wrong), and **RT60** sets the curve's
median, scaling the curve you drew. **Direct sound** is how loud the sound
comes straight to you against the room's tail, from −20 dB (far away) to
20 dB (close). The **source** is a clap (one click, the room alone), any
of Quilt a sound's, or a recording. Each ear hears its own tail, and the
result runs on until the room has died away. The dots over the curve are
the RT60 measured from the room made; below about 300 Hz, and in very
short rooms, they follow the curve less closely. **New draw** makes
another room with the same curve, and Clear makes the curve flat at its
median.

**Scatter events.** Choose the **event** and its knobs: a chirp (its first
and last frequency), a tone pip (a pure tone at one frequency, or a
harmonic complex: its F0 and how many harmonics) or a noise burst (the
lowest and highest frequency of its band), each 10 to 500 ms long, or an
impact, a noise burst that dies away (its **Decay**) through a lowpass
(its **Cutoff**: low for a knock, higher for a clap).
Drag on the rate track to draw how many copies come each second, from 1
to 1000 on a log axis; **Rate back to 10/s** makes it flat again, as does
Clear. **Regularity** sets how evenly the copies are spaced at the same
rate: at 1 the gaps are random (Poisson timing), at 64 nearly like a
clock. **Level spread** and **Pitch spread** (up to 1200 cents) draw each
copy's level and pitch from a normal distribution. The sliders apply when
you let go; **New draw** hears another draw with the same settings. Under
the spectrogram is its modulation spectrogram: how deeply the envelope
rises and falls at each rate up to 64 Hz, pooled over frequency
bands over time, and beside it each band at one moment, which follows the
sound as it plays (click the spectrogram to choose the moment).

**Quilt a sound.** Choose a **source**: a syllable train or rain made at the
page's duration, a recording (**Open audio file…**), or the sound of the
Draw speech, Draw spectrogram, Draw modulation, or Scatter events tab, made
from what is drawn there (go back to that tab to change it). The source is cut into **segments** of
30 to 960 ms, and the quilt puts them back in a new order, each used once.
Short segments keep the sound's texture and lose its words; long ones keep
syllables and words whole. The **seed** picks the segment the quilt starts
with, and **New order** draws a random seed and hears its order. The **Source** panel shows the
source's spectrogram cut into its segments, the **Result** panel the
quilt's, with lines where the segments are joined. A quilt needs at least
three whole segments, so at long segments lengthen the duration. Clear has
nothing to blank here.

**Match a texture.** Choose a **source**, as on Quilt a sound; it starts
on rain made here (drops at random times over a soft bed of noise). Its texture
statistics are measured over the whole sound, and the result starts as
noise and is pushed, one **iteration** at a time, until it has the
statistics you **keep**. The spectrum is always kept, and you can add any of
the paper's five classes: the envelope marginals (each band's envelope mean,
variance, skew, and kurtosis), the modulation power (how much each band's
envelope moves at each rate), the correlation between bands' envelopes, and
C1 and C2, two kinds of correlation between modulation bands. A
texture such as rain or applause comes back from its statistics; speech
does not. The **seed** draws the starting noise, and **New draw** draws a
random one and hears it. The **Result** panel shows the result's
spectrogram and, for each class of statistics, how well it matches the
source's (sonore's SNR in dB): solid bars were imposed, outlined ones were
not. The dashed line is at 20 dB, which the paper uses on the average over
the classes as a sign that synthesis has converged. Each
iteration analyzes and resynthesizes the whole sound, so the tab is slow:
an estimated 10 to 15 s for 10 iterations of a 2 s sound. Clear has nothing to
blank here.

## The same sound in Python

A saved drawing gives the same sound outside the browser:

```python
import json
from sonore_sketch import page

sound = page.synthesize(json.load(open("sketch.json")))
```

## How the sound is made

Every sound is made by sonore 0.11, in `src/sonore_sketch/` (one module per
tab). The design documents in `docs/design/` hold the measurements behind
each choice; this section is the method in one place, one tab at a time.

### Draw speech

The tracks are parameters of Klatt's (1980) cascade/parallel formant
synthesizer, given as breakpoints and interpolated in time
(`so.klatt_synthesize`). There is no iteration.

### Draw a voice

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

### Draw harmonics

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

### Draw spectrogram

The painting is read as an amplitude envelope over time and octaves,
bilinearly between cells, and `so.ripple_sound` puts it on a carrier, as
moving ripples are made (Kowalski et al., 1996), but with any envelope: 20
log-spaced tones per octave, the harmonics of F0 (weighted 1/√k for equal
energy per octave), or noise through a 1/24-octave filterbank. Each
component is multiplied by the envelope at its own frequency. A harmonic
carrier has components only at multiples of F0, so paint between them is
silent. There is no iteration.

### Erase spectrogram

The source is analyzed with a 32 ms Hann window every 8 ms
(`so.GaborFrame`). The mask is read at each coefficient, bilinearly in
amplitude, and multiplies it; `to_sound()` then gives the sound whose own
STFT is closest to the masked one (least squares; Griffin & Lim, 1984).
Neighboring coefficients overlap, so not every picture is a sound's
spectrogram, and the result panel shows what came back. With a 5 ms window
an erased band would come back at only −32 dB, which is why the window is
long (`docs/design/tabs/erase_spectrogram.md`, F-M2). There is no iteration.

### Draw modulation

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

### Erase modulation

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

### Draw path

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

### Draw a room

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

### Scatter events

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

### Quilt a sound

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

### Match a texture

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
## Development

The page is static: `index.html` and the ES modules in `app/`, with no
build step and no JavaScript dependencies. The Python half, which the page
runs under Pyodide, is in `src/sonore_sketch/` (one module per tab,
`sources.py` and `shared.py`, which the tabs share, and `page.py`, which
the page calls). It needs sonore 0.11.

Each tab has one name, from its label on the page, used everywhere: its
folder in `app/`, its Python module, its section in a saved file, its tests
and its design document.

| Tab | Page (JavaScript) | Sound (Python) | Tests |
|---|---|---|---|
| Draw speech | `app/draw_speech/` | `draw_speech.py` | `test_draw_speech.py`, `draw_speech.test.mjs` |
| Draw a voice | `app/draw_voice/` | `draw_voice.py` | `test_draw_voice.py`, `draw_voice.test.mjs` |
| Draw harmonics | `app/draw_harmonics/` | `draw_harmonics.py` | `test_draw_harmonics.py`, `draw_harmonics.test.mjs` |
| Draw spectrogram | `app/draw_spectrogram/` | `draw_spectrogram.py` | `test_draw_spectrogram.py`, `draw_spectrogram.test.mjs` |
| Erase spectrogram | `app/erase_spectrogram/` | `erase_spectrogram.py` | `test_erase_spectrogram.py`, `erase_spectrogram.test.mjs` |
| Draw modulation | `app/draw_modulation/` | `draw_modulation.py` | `test_draw_modulation.py`, `draw_modulation.test.mjs` |
| Erase modulation | `app/erase_modulation/` | `erase_modulation.py` | `test_erase_modulation.py`, `erase_modulation.test.mjs` |
| Draw path | `app/draw_path/` | `draw_path.py` | `test_draw_path.py`, `draw_path.test.mjs` |
| Draw a room | `app/draw_room/` | `draw_room.py` | `test_draw_room.py`, `draw_room.test.mjs` |
| Scatter events | `app/scatter_events/` | `scatter_events.py` | `test_scatter_events.py`, `scatter_events.test.mjs` |
| Quilt a sound | `app/quilt_sound/` | `quilt_sound.py` | `test_quilt_sound.py`, `quilt_sound.test.mjs` |
| Match a texture | `app/match_texture/` | `match_texture.py` | `test_match_texture.py`, `match_texture.test.mjs` |

In each tab's folder, `model.js` holds the tab's state and the edits to it,
with no DOM, so `npm test` can run it; `tab.js` draws the tab and handles
the pointer, and hands the shell the new state when an edit ends. The shell,
`app/main.js`, keeps the page's document (`app/document.js`), undo, links
and playback, and sends `{tab, state}` to `app/engine.js`, which passes it
to the Pyodide worker (`app/worker.js`). The worker calls
`sonore_sketch.page.handle_steps`, whose `TABS` names each tab's
`synthesize(state)`; the state is the same JSON on both sides. Saved files
and links from before 2026-10-20, which used older ids (`tracks`,
`painted`, `mask`, `blobs`, `edit`, `paths`, `events`, `quilt`), open as
they did.

```
pip install -e ".[test]" playwright
python tools/serve.py             # the page at http://localhost:8000/
python -m pytest                  # the Python half, against sonore directly
npm test                          # the page's model (Node 20+, no packages)
python tools/check_page.py        # the page in headless Chromium
python tools/make_screenshots.py  # the README's screenshots, in docs/screenshots/
```

Open `http://localhost:8000/?engine=local` to run the synthesis in your
own Python instead of the browser: no download, and it works offline.
`tools/check_page.py` uses the local engine by default; add
`--engine pyodide` to test the page as visitors get it. CI runs all three
test commands on every pull request (`.github/workflows/test.yml`), and
`main` is published to GitHub Pages (`.github/workflows/pages.yml`).

The screenshots above are of each tab's example; retake them with
`tools/make_screenshots.py` when the header, the toolbar, or an example
changes.

Six things to keep in step:

- The sonore version is pinned twice, in `pyproject.toml` and as
  `SONORE_VERSION` in `app/worker.js`.
- The worker loads NumPy, SciPy, and sonore's wheel itself rather than
  sonore's dependency list (it leaves out matplotlib and soundfile), so a
  new sonore version needs `SONORE_WHEEL` in `app/worker.js` updated too,
  and any new dependency of sonore added to its `loadPackage` call
  (`tests/test_page.py` checks both).
- The synthesis server (`server/README.md`), once `SYNTH_SERVER` in
  `app/engine.js` names one, runs this repository's Python: update it
  whenever `src/sonore_sketch/` or the sonore version changes on `main`.
- Each tab's starting sound is made ahead of time in `app/examples/`, by
  `python tools/make_examples.py`. Run it again when a tab's starting
  drawing, its synthesis, or the sonore version changes
  (`tests/test_examples.py` fails until then).
- `src/sonore_sketch/files.json` lists every module in
  `src/sonore_sketch/`, for the browser worker. A new module must be added
  there, or the page fails in the browser while the local engine still works
  (`tests/test_page.py` checks).
- The Draw path tab's HRIRs, `src/sonore_sketch/data/mit_kemar.npz`, are
  made by `tools/make_hrirs.py` from MIT's SOFA file; the worker fetches
  that file the first time the tab makes a sound.

The compiled Python files that the worker unpacks before importing,
`app/python-bytecode.tar.gz`, need no such step: the Pages workflow makes
them with `tools/make_bytecode.py` at each deploy. A page served from a
checkout has none and compiles the source, unless you run that script first.

## Design documents

Every tab is designed before it is built, in `docs/design/`: `app.md` for
the page as a whole, `startup.md` for how its Python start-up is
shortened, `streaming.md` for what sonore's streams changed, and `tabs/` for each tab (`draw_speech.md` for Draw speech, `draw_voice.md` for Draw a voice,
`draw_harmonics.md` for Draw harmonics, `draw_spectrogram.md` for Draw spectrogram, `draw_modulation.md` and `bands.md` for Draw modulation,
`erase_spectrogram.md` for Erase spectrogram, `erase_modulation.md` for Erase modulation, `draw_path.md`
for Draw path, `draw_room.md` for Draw a room, `scatter_events.md` for Scatter events, `match_texture.md` for Match a texture).
Each records the measurements behind it, made by the scripts in `tools/`,
and the decisions Cho made.

## How sonore-sketch was developed

sonore-sketch is developed the same way as sonore, together with Claude,
Anthropic's AI assistant (Claude Code), during 2026.

**What Claude did.** Wrote most of the code, tests, and documentation,
delivered as pull requests; drafted the design documents; and wrote and
ran the measurement scripts in `tools/` behind them.

**What Cho did.** Decided what the page is for, which tabs it has, and how
each one looks and behaves, chose among the options each design document
put forward, and reviewed and merged each pull request.

**How it is verified.** The Python half is tested against sonore directly,
the page's model under Node, and the page itself in headless Chromium, on
every pull request; every measurement a design rests on is made by a
script in `tools/` and recorded in `docs/design/`; and every sound can be
heard on the page.

## Credits

sonore-sketch grew out of TrackDraw (2016), by Adrian Y. Cho and Daniel R.
Guest, whose history this repository keeps; the Draw speech tab is after
Assmann et al.'s (1994) Track-Draw. Every sound is made by
[sonore](https://github.com/choyun1/sonore), by Adrian Y. Cho, running in
the browser under Pyodide (The Pyodide development team, 2021). The logo
is sonore's own (MIT), drawn from the spectrogram of sonore saying its name;
the banner above is sonore's with the longer name (`tools/make_banner.py`), and
its logo opens sonore's listening gallery. The name, in the banner and at
the top of the page, is set in Spectral SemiBold (The Spectral Project Authors; SIL Open
Font License, `app/fonts/OFL.txt`).

## License and citation

MIT; see [LICENSE.txt](LICENSE.txt). To cite sonore-sketch, use
[CITATION.cff](CITATION.cff); the *Cite this repository* button in the
GitHub sidebar gives the same citation in APA and BibTeX. Please cite
[sonore](https://github.com/choyun1/sonore#license-and-citation) too, which
makes every sound.
