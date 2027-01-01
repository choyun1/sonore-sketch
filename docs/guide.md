# Using sonore-sketch

This guide explains the controls of [sonore-sketch](https://choyun1.github.io/sonore-sketch/),
first those every tab shares and then each tab in the order the page shows
them. [How the sound is made](method.md) explains what each tab computes.

## Controls on every tab

Each tab's starting drawing plays at once: its sound is made ahead of time.
Your own drawings are made by Python, NumPy, SciPy, and sonore in the browser,
which take several seconds to start on every visit even when the browser has
them cached; the first visit also downloads them. The page ships these
modules already compiled, which saves about 2 s of the wait
([design/startup.md](design/startup.md)). You can draw while they load. After that, a sound is made
each time you finish a change.

These controls work the same way on every tab:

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

## Draw speech

Select a track with its button, by clicking its line, or with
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

## Draw a voice

The voice is drawn in two parts that do not touch: its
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

## Draw harmonics

A steady tone with a bar for the level of each of its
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

## Draw spectrogram

It starts with "sonore" written by hand on the
harmonic carrier at 50 Hz. Drag to paint at the brush's level (0 dB is the
loudest); right-drag or **Erase** paints silence (B and E switch between
them). Size and Softness shape the brush. **Range**
sets the frequencies painted, 100–6400 Hz to start with; changing it keeps
what is painted inside the new range. The **carrier** is what the painting
shapes: log-spaced tones, harmonics of an F0, or noise. The harmonic
carrier sounds only at multiples of F0, which show as faint dashed lines;
paint between them is silent.

## Erase spectrogram

Choose a **source**, as on Erase modulation: a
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

## Draw modulation

It starts with one blob and one band, two octaves
wide round 500 Hz. The **Design** panels are what you draw: click the plane to
add a blob, drag it to move it, and drag its squares to change its width
and height (up to 8 blobs). **Add band** confines the sound to a band of
frequencies that you reshape on the spectrogram with Point, Line or
Freehand (P, L, F); Delete removes the selected blob, band, or breakpoint. The **Result** panels are measured from the sound that came out:
its own modulation spectrum and its waveform, beside what you drew. The
carrier (tones, harmonic, or noise), the modulation depth, and the seed
(**New draw** hears another random draw with the same spectrum) are below.

## Erase modulation

Choose a **source**: a syllable train made at the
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

## Draw path

Use headphones. It starts with noise passing in front of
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

## Draw a room

Use headphones. It starts with the syllable train in a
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

## Scatter events

Choose the **event** and its knobs: a chirp (its first
and last frequency), a tone pip (a pure tone at one frequency, or a
harmonic complex: its F0 and how many harmonics) or a noise burst (the
lowest and highest frequency of its band), each 10 to 500 ms long, or an
impact, a noise burst that dies away (its **Decay**) through a lowpass
(its **Cutoff**: low for a knock, higher for a clap).
**Event rate** sets how many copies come each second, from 1 to 1000, the
same throughout the sound. To make it change over time, drag on the rate
track above the spectrogram (a log axis); the box is empty while the drawn
rate varies, and typing a number or moving the slider makes it one rate
again, as Clear does with 10 per second. **Regularity** sets how evenly the copies are spaced at the same
rate: at 1 the gaps are random (Poisson timing), at 64 nearly like a
clock. **Level spread** and **Pitch spread** (up to 1200 cents) draw each
copy's level and pitch from a normal distribution. The sliders apply when
you let go; **New draw** hears another draw with the same settings. Under
the spectrogram is its modulation spectrogram: how deeply the envelope
rises and falls at each rate up to 64 Hz, pooled over frequency
bands over time, and beside it each band at one moment, which follows the
sound as it plays (click the spectrogram to choose the moment).

## Quilt a sound

Choose a **source**: a syllable train or rain made at the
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

## Match a texture

Choose a **source**, as on Quilt a sound; it starts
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
