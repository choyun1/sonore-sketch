# Developing sonore-sketch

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

The README's screenshots are of each tab's example; retake them with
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
shortened, and `tabs/` for each tab (`draw_speech.md` for Draw speech, `draw_voice.md` for Draw a voice,
`draw_harmonics.md` for Draw harmonics, `draw_spectrogram.md` for Draw spectrogram, `draw_modulation.md` and `bands.md` for Draw modulation,
`erase_spectrogram.md` for Erase spectrogram, `erase_modulation.md` for Erase modulation, `draw_path.md`
for Draw path, `draw_room.md` for Draw a room, `scatter_events.md` for Scatter events, `match_texture.md` for Match a texture).
Each records the measurements behind it, made by the scripts in `tools/`,
and the decisions Cho made.
