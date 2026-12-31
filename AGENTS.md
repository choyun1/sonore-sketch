# Notes for coding agents

sonore-sketch (always written with the hyphen) is a web page for drawing on
pictures of sound and hearing the result. The page is static JavaScript
with no build step; the sound is made by its Python half,
`src/sonore_sketch/`, which runs sonore under Pyodide in the browser. It is
developed with AI assistance, and Cho reviews and merges every pull request.
This file is for AI coding tools; people should start with the README.

Cho's own sessions also follow Cho's working-rules skill, which holds
the rules Cho uses in every project. Everything a contributor or another
AI tool needs for this repository stays in this file and the documents it
links.

## Read first

- [docs/development.md](docs/development.md): how the page and the Python half fit together,
  one name per tab across folders, modules, tests, and design docs, and the
  six things to keep in step (the sonore pin in two places, the worker's
  wheel list, the synthesis server, the examples, `files.json`, the HRIRs).
- [docs/design/app.md](docs/design/app.md) for the whole page, and
  `docs/design/tabs/<tab>.md` for each tab.
- sonore's [philosophy.md](https://github.com/choyun1/sonore/blob/main/docs/design/philosophy.md)
  for the conventions this project shares with sonore.

## Commands

```bash
pip install -e ".[test]" playwright
python -m pytest -q               # the Python half, against sonore directly
npm test                          # the page's model (Node 20+, no packages)
python tools/check_page.py        # the page in headless Chromium
python tools/serve.py             # the page at http://localhost:8000/ (?engine=local)
```

CI runs the first three on every pull request. A change is done when they
pass.

## Rules not written down elsewhere

- **Design document first** for a new tab or anything larger than a fix:
  options, a recommendation, and Cho's answer before code. Numbers in a
  design document come from a script in `tools/` (most are
  `measure_*.py`) and name it.
- **Reasons in words; a decision's label is only a pointer** (the same
  rule as sonore's philosophy.md, "Code"). Code, docstrings, and tests
  state the reason for a design choice in plain words, so they read
  without the design documents. The decision's label may follow the
  reason, with its document named: "(app.md, D5)". Many existing comments
  cite a bare label; rewrite one when its file is next edited.
- **The sound comes from sonore.** If a tab needs something sonore lacks,
  propose it as a change to sonore instead of writing the signal
  processing here.
- **When the sonore version changes,** update both pins, rerun
  `python tools/make_examples.py`, and retake the screenshots with
  `python tools/make_screenshots.py` if a tab's example looks different.
- **No silent change in what people hear.** `tests/test_fingerprints.py`
  fails when a tab's sound moves; when the change is meant, rewrite the
  fixture (`python tests/test_fingerprints.py`), say why in the pull
  request, and add an entry with the change's size to `CHANGELOG.md`.
- **Old saved files and links keep opening,** including those with the
  pre-2026-10-20 ids docs/development.md lists.
- **Writing:** American spelling, readable variable names (field-standard
  short names such as `fs` and `f0` are fine), and say only what the tests
  and measurements show.
- **Commits** are authored as Adrian Cho, with a `Co-Authored-By` trailer
  for the AI assistant.
