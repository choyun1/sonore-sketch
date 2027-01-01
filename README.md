<h1><a href="https://choyun1.github.io/sonore/gallery/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/logo/sonore-sketch-banner-mark-dark.svg"><img alt="sonore" src="docs/logo/sonore-sketch-banner-mark-light.svg" height="56"></picture></a><picture><source media="(prefers-color-scheme: dark)" srcset="docs/logo/sonore-sketch-banner-name-dark.svg"><img alt="sonore-sketch" src="docs/logo/sonore-sketch-banner-name-light.svg" height="56"></picture></h1>

[![tests](https://github.com/choyun1/sonore-sketch/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/choyun1/sonore-sketch/actions/workflows/test.yml) [![pages](https://github.com/choyun1/sonore-sketch/actions/workflows/pages.yml/badge.svg?branch=main)](https://github.com/choyun1/sonore-sketch/actions/workflows/pages.yml) [![sonore 0.11](https://img.shields.io/badge/sonore-0.11-blue)](https://pypi.org/project/sonore/) [![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](pyproject.toml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE.txt)

sonore-sketch is a web page for drawing pictures of sound and hearing the
result. Each of its twelve tabs makes one of
[sonore](https://github.com/choyun1/sonore)'s ways of making sound into a
surface to draw on: formant and pitch tracks for speech, a spectrogram, a
modulation spectrum, a path around your head, or how long a room rings. Other
tabs take a recording and erase parts of it, or rearrange it as a sound quilt.
sonore makes every sound in your browser, running as Python under Pyodide, and
this project is only the interface.

The page runs [in your browser](https://choyun1.github.io/sonore-sketch/)
with nothing to install, and each picture below opens its tab.
[sonore's gallery](https://choyun1.github.io/sonore/gallery/) plays what the
library can do next to plots of the same sounds, and
[sonore live](https://choyun1.github.io/sonore/live/) runs sonore's streaming
analyses on your microphone in the browser.

<table><tr>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=draw-speech"><img alt="The Draw speech tab: formant tracks over the spectrogram of sonore saying its name, with the F0 and voicing tracks below" src="docs/screenshots/draw-speech.png"></a><br><sub>On <b>Draw speech</b>, Klatt's synthesizer speaks the formant, F0, voicing, and noise tracks you draw.</sub></td>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=draw-spectrogram"><img alt="The Draw spectrogram tab: &quot;sonore&quot; written by hand on a spectrogram, and the waveform of the sound it makes" src="docs/screenshots/draw-spectrogram.png"></a><br><sub>On <b>Draw spectrogram</b>, you hear a sound whose spectrogram is the painting.</sub></td>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=draw-path"><img alt="The Draw path tab: a path drawn round the listener, seen from above, from front left to front right, with its speed and elevation tracks below" src="docs/screenshots/draw-path.png"></a><br><sub>On <b>Draw path</b>, a sound moves round your head along the path you draw (use headphones).</sub></td>
</tr><tr>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=draw-a-voice"><img alt="The Draw a voice tab: a pitch line and a breathiness track over time, the filter's curve at one of three moments, and the voice's spectrogram" src="docs/screenshots/draw-a-voice.png"></a><br><sub>On <b>Draw a voice</b>, you draw a voice's source and its filter separately.</sub></td>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=draw-a-room"><img alt="The Draw a room tab: a real room's RT60 across frequency with the RT60 measured back as dots, the room's impulse response, and a syllable train heard in it" src="docs/screenshots/draw-a-room.png"></a><br><sub>On <b>Draw a room</b>, you draw how long a room rings at each frequency.</sub></td>
<td width="33%"><a href="https://choyun1.github.io/sonore-sketch/#tab=match-a-texture"><img alt="The Match a texture tab: rain and noise made to have its texture statistics, one above the other as spectrograms, with the result's waveform" src="docs/screenshots/match-a-texture.png"></a><br><sub>On <b>Match a texture</b>, noise is given a sound's statistics and nothing else.</sub></td>
</tr></table>

## The tabs

The [guide](docs/guide.md) explains each tab's controls, and
[How the sound is made](docs/method.md) explains what each tab computes and
cites the papers it follows.

| Tab | What you draw, and what you hear |
|---|---|
| [Draw speech](https://choyun1.github.io/sonore-sketch/#tab=draw-speech) | Formant, pitch, voicing, and noise tracks over time, spoken by Klatt's (1980) formant synthesizer. |
| [Draw a voice](https://choyun1.github.io/sonore-sketch/#tab=draw-a-voice) | A voice's pitch and breathiness, and separately its filter as a curve at a few moments. |
| [Draw harmonics](https://choyun1.github.io/sonore-sketch/#tab=draw-harmonics) | The level of each harmonic of a steady tone, as bars on a graphic equalizer. |
| [Draw spectrogram](https://choyun1.github.io/sonore-sketch/#tab=draw-spectrogram) | Level painted on time and log frequency, heard as a sound with that spectrogram. |
| [Erase spectrogram](https://choyun1.github.io/sonore-sketch/#tab=erase-spectrogram) | Erasures on a sound's spectrogram, which leave the rest of the sound. |
| [Draw modulation](https://choyun1.github.io/sonore-sketch/#tab=draw-modulation) | Blobs on a modulation spectrum and frequency bands, heard as a sound with that modulation. |
| [Erase modulation](https://choyun1.github.io/sonore-sketch/#tab=erase-modulation) | Erasures on a sound's modulation spectrum, which take that modulation out of the sound. |
| [Draw path](https://choyun1.github.io/sonore-sketch/#tab=draw-path) | A path around the listener, heard through headphones as a sound moving along it. |
| [Draw a room](https://choyun1.github.io/sonore-sketch/#tab=draw-a-room) | How long a room rings at each frequency, heard as a sound in that room. |
| [Scatter events](https://choyun1.github.io/sonore-sketch/#tab=scatter-events) | The rate of one short event over time, from single events up to a texture. |
| [Quilt a sound](https://choyun1.github.io/sonore-sketch/#tab=quilt-a-sound) | A sound cut into short segments and put back in a new order (Overath et al., 2015). |
| [Match a texture](https://choyun1.github.io/sonore-sketch/#tab=match-a-texture) | Noise given a sound's texture statistics and nothing else (McDermott & Simoncelli, 2011). |

A saved drawing gives the same sound outside the browser:

```python
import json
from sonore_sketch import page

sound = page.synthesize(json.load(open("sketch.json")))
```

## Status

sonore-sketch is under active development, and so is sonore. A saved
drawing names the version that made it, but a later version may make a
different sound from it. Changes to what an existing tab plays are listed in
[CHANGELOG.md](CHANGELOG.md).

The published page counts visits with
[GoatCounter](https://www.goatcounter.com/help/privacy), as sonore's site
does: the totals of visits, of the tabs opened and of the tabs played,
with no cookies and no stored IP addresses. A drawing is never sent, since
it travels in the part of a link after "#". The counting is in
[app/count.js](app/count.js), and it does nothing outside
choyun1.github.io.

## Development

The page is static JavaScript with no build step, and its Python half, in
`src/sonore_sketch/`, runs sonore 0.11. The commands below run the page
locally and the tests that CI runs on every pull request:

```bash
pip install -e ".[test]" playwright
python tools/serve.py             # the page at http://localhost:8000/
python -m pytest                  # the Python half, against sonore directly
npm test                          # the page's model (Node 20+, no packages)
python tools/check_page.py        # the page in headless Chromium
```

[docs/development.md](docs/development.md) explains how the page and the
Python half fit together and what has to be kept in step between them. Every
tab was designed before it was built, in [docs/design/](docs/design/).

## How sonore-sketch was developed

sonore-sketch is developed the same way as sonore, together with Claude,
Anthropic's AI assistant (Claude Code), during 2026. Claude wrote most of the
code, tests, and documentation as pull requests, drafted the design
documents, and wrote and ran the measurement scripts in `tools/` behind them.
Cho decided what the page is for, which tabs it has, and how each one looks
and behaves, chose among the options each design document put forward, and
reviewed and merged each pull request. The Python half is tested against
sonore directly, the page's model under Node, and the page itself in headless
Chromium, on every pull request, and every measurement a design rests on is
made by a script in `tools/` and recorded in `docs/design/`.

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
