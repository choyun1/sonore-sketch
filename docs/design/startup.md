# Start-up: shipping the page's Python compiled

How the page shortens the wait, on every visit, until Python can make sounds
from the visitor's own drawings.

Status: accepted. Cho accepted B1 on 2026-12-31 ("ok still on hold, do
the precompiling", after the measurements below were shown), and B2-B5 as
recommended the same day ("ok all as recommended"). The synthesis server
(#115) stays on hold.

This project is AI-assisted: the document, `tools/measure_compile.py`, and
`tools/make_bytecode.py` were drafted by Claude (Claude Code), for Cho to
review.

## In short

Each tab's starting sound plays at once, but a sound from the visitor's own
drawing waits until Pyodide, NumPy, SciPy, and sonore have loaded in the
browser, which happens again on every visit (app.md, D6). On a later visit
in headless Chromium in a cloud container, that took 7.3 to 7.8 s, of which
`import sonore` was 4.3 to 4.5 s. Pyodide's NumPy and SciPy, and sonore's
wheel, hold their modules only as `.py` source, and Pyodide does not keep the
bytecode it compiles, so every visit compiles the same 624 modules again:
2.6 s of a 4.6 s import.

What is proposed: compile those modules once, inside Pyodide, when the page
is deployed, and ship the bytecode as one archive (6.0 MB). The worker
unpacks it before importing, and Python reads the compiled files instead of
compiling. With it, the same later visits took 5.3 to 5.6 s, with `import
sonore` at 1.8 to 2.0 s. Nothing that is computed changes, so no sound
changes.

## Terms

- **Bytecode**: what CPython compiles a module's source into before running
  it; kept in `__pycache__/*.pyc` files, which a later run reads instead of
  compiling, provided the Python version is the same.
- **Pyodide**: CPython compiled to WebAssembly, which runs sonore in the
  browser. Its file system lives in memory and is rebuilt on every visit.
- **Worker**: `app/worker.js`, the browser thread that runs Pyodide.
- **Checked-hash `.pyc`**: a `.pyc` file that holds a hash of the source it
  was made from (PEP 552). Python hashes the source it finds and uses the
  file only when the two agree; otherwise it compiles the source.
- **Later visit**: a visit with the HTTP cache an earlier visit left, as
  `tools/measure_load.py` makes them; the first visit also downloads
  everything.

## Measurements

All in headless Chromium 159 (Chrome for Testing 159.0.8154.112) in this
project's cloud container on 2026-12-31, with Pyodide 314.0.8 (the newest
release that day), NumPy 2.4.6, SciPy 1.18.0, and sonore 0.11.0. The
container is shared and its timings vary by about 1 s from visit to visit;
a visitor's own computer has not been timed.

**S1. Where `import sonore` goes.** `python tools/measure_compile.py
--repeats 3`: `import sonore` took 4.57 to 4.70 s, and `compile()` of the
source of the 624 modules it loaded from the packages took 2.61 to 2.88 s
(SciPy 1.84 to 2.08 s, NumPy 0.54 to 0.56 s, sonore 0.22 to 0.25 s). The
packages hold no `.pyc` files. (A first, rougher timing in a scratch
script gave 4.4 s of compiling; it did not reproduce, and is not used
here.) The standard library is compiled on every visit too: it comes from
Pyodide's `python314.zip`, which holds no bytecode and which the archive
cannot add to. The adversarial review counted 62 standard-library modules
compiled at start-up, about 0.3 s, in a scratch run; no `tools/` script
measures it.

**S2. The page before and after.** `python tools/measure_load.py --visits
6`, the page served from this checkout, the two runs one after the other
with the archive fetched as B5 recommends:

| | Ready for own drawings, later visits | `import sonore`, later visits |
|---|---|---|
| Without the archive (moved aside) | 7.3 to 7.8 s (median 7.65 s) | 4.3 to 4.5 s |
| With the archive | 5.3 to 5.6 s (median 5.4 s) | 1.8 to 2.0 s |

With the archive, unpacking it took 0.3 s on later visits. On the first
visit, over this machine's fast link to a local server, the archive arrived
within B5's 1 s and was used: ready in 6.4 s, against 8.4 s without.
Pyodide (1.5 to 1.7 s on later visits) and loading the packages (1.4 to
1.5 s) are the same in both. An earlier pair of runs, with the archive
fetched from the start (B5, option b), gave 7.9 to 9.4 s without and 6.2 to
7.5 s with; the container was busier then, as the slower baseline shows.

**S3. The same sound.** The bytecode is compiled from the same source by
the same Python that would otherwise compile it, so nothing it computes can
differ. Scratch checks agreed: the same resampling of a seeded noise gave
identical samples with and without the archive, and a new sound from a
drawing was made under Pyodide with the archive in place.

**S4. What else was looked at.** `python tools/try_snapshot.py` on Pyodide
314.0.8: a memory snapshot taken after loading the packages is still refused
("Unexpected hiwire entry at index 6"). A snapshot taken right after Pyodide
starts still works, and Pyodide was then ready in 0.27 to 0.28 s instead of
1.6 to 1.8 s. It still depends on a private Pyodide option (app.md, D6).

## Decisions

**B1. Ship bytecode.** (a) Ship the imported modules compiled; (b) make
`import sonore` lighter in sonore (import `scipy.signal` only where needed);
(c) a startup-only memory snapshot (S4); (d) the synthesis server (#115).
*Recommended:* (a): it needs no change in sonore and no server, and S2 shows
about 2.2 s of 7.7 s on later visits. (b) gains little: `sonore.Sound` needs `scipy.signal`,
so every tab would pay for it at its first sound, and the 1.8 to 2.0 s
of import left after (a) is running the modules' code, most of it SciPy's
(an import profile with `PYTHONPROFILEIMPORTTIME` in a scratch run put
three quarters of the import under `scipy.signal`; no `tools/` script
measures it). (c) saves about 1.4 s more but rests on
a private option. (d) would skip the wait altogether, and is on hold by
Cho's choice.
*Accepted by Cho (2026-12-31).*

**B2. Where the archive is made.** (a) The Pages workflow runs
`tools/make_bytecode.py` before each deploy, and the archive is not
committed (`.gitignore`); (b) commit the archive, and remake it whenever
Pyodide, sonore, or `src/sonore_sketch/` changes.
(c) As (a), but compile the wheels' source with an ordinary CPython 3.14
in the workflow, with no browser: `.pyc` files depend on the minor version
(3.14), not on Pyodide. The review compiled Pyodide's NumPy and SciPy
sources this way and 568 of 576 files came out byte-identical to the
archive's (8 differed, not looked into).
*Recommended:* (a). It always matches what is deployed, with nothing to keep
in step by hand, and puts no 6 MB file in the history at each upgrade. It
finds the modules to compile by importing them as the worker does, in the
Python that will read them; (c) would need that list from elsewhere, or
compile every module (B4), and leaves the 8 differing files unexplained,
in exchange for a lighter workflow step. The cost of (a) is that a deploy
needs the Pyodide CDN and PyPI and installs Chromium, which was not timed.
The step may fail, or time out after 15 minutes, without stopping the
deploy, which then ships without the archive (B5). A page served from a checkout has no
archive unless `tools/make_bytecode.py` is run there.
*Accepted by Cho (2026-12-31).*

**B3. Checked or unchecked `.pyc`.** (a) Checked-hash files: Python hashes
each source before using its `.pyc`; (b) unchecked-hash files, used without
looking at the source.
*Recommended:* (a). A `.pyc` that does not match its source is then ignored
and the source compiled. With (b), an archive from another version would run
that version's old code with no sign. A scratch run in CPython 3.13
confirmed it: a checked `.pyc` of `X = "old"` was ignored after the source
became `X = "new"`. The cost of hashing each source was not measured separately; it is
included in S2's import times.
*Accepted by Cho (2026-12-31).*

**B4. Which modules.** (a) Those the worker has imported when it says it is
ready (`import sonore, sonore_sketch.page, sonore_sketch.live`: 643 files,
6.0 MB: NumPy 132, SciPy 444, sonore 50, and sonore_sketch's own 17); (b) every module in NumPy, SciPy,
and sonore.
*Recommended:* (a). It is what every visit waits for. A module that one tab
imports later is compiled at that tab's first sound, as now. (b) was not
measured; SciPy has many more modules than the 444 that `import sonore`
loads, so its archive would be larger for every visitor.
`tests/test_page.py` checks that every module the worker's start-up
Python imports by name, other than the standard library's, is in
`make_bytecode.py`'s list.
*Accepted by Cho (2026-12-31).*

**B5. When the archive is fetched, and when it is missing.** (a) Fetch it
once the packages have loaded, and use it only if it arrives within 1 s,
otherwise compile as before and let the download finish for the next visit;
(b) fetch it from the start, alongside Pyodide and the packages, and wait
for it.
*Recommended:* (a). The adversarial review timed one cold visit each way
with (b), on a link throttled to 1.0 MB/s: ready in 34.2 s with the archive
and 32.4 s without, because the archive's 6.0 MB took bandwidth from
Pyodide's own 9.6 MB WebAssembly and the 17 MB of NumPy and SciPy. With (a)
a slow first visit downloads nothing extra before Python is ready, and a
later visit reads the archive from the HTTP cache well within 1 s (S2's
0.3 to 0.5 s includes unpacking). (a) was not timed on a throttled link.
In both, the worker reads gzip or plain tar (a server may undo the gzip on
the way), and on a failure to unpack says why in the progress line and the
Log and compiles the source. The Log's "loaded in" line names the step
"compiled files unpacked", or "no compiled files"; "unpacked" does not
show whether Python then used every file.
*Accepted by Cho (2026-12-31).*

## Order of work

All in one pull request: `tools/measure_compile.py`,
`tools/make_bytecode.py`, the worker change, the Pages workflow step, and
the test.

## Adversarial review (2026-12-31)

A fresh Claude reviewer, given this document, its scripts, and the code,
was asked to break it. It found no correctness problem: under Pyodide
314.0.8 none of the 643 archived modules were compiled with the archive in
place, a source changed after unpacking was recompiled (only that file),
the archive's paths land where Python looks, a junk archive fails safely,
and S1 and S2's 2 s gain reproduced. What it found, and what came of it:

1. With the archive fetched from the start, a cold visit throttled to 1.0
   MB/s was 1.8 s slower (34.2 s against 32.4 s). Fixed: B5 now fetches it
   after the packages and waits at most 1 s; that was not re-timed
   throttled.
2. Several numbers came from scratch scripts, not `tools/`. Removed or
   marked as scratch checks (S1, S3, B1, B3).
3. The archive is 6.0 MB as the script prints (decimal), not 5.8. Fixed.
4. A stalled download could hold the deploy for hours. Fixed: the step has
   a 15-minute timeout.
5. The test missed most ways the worker's imports could drift (`import
   scipy.io` passed). Fixed: it now reads every import in the worker's
   start-up Python; adding `from sonore_sketch.quilt_sound import x` there
   fails it.
6. The standard library is still compiled on every visit (about 0.3 s, in
   Pyodide's zip). Added to S1.
7. Compiling with an ordinary CPython 3.14 in the workflow would work for
   most files. Added to B2 as option (c), not recommended.
8. "compiled files" in the Log meant only that the archive unpacked, and a
   failed unpack put a whole traceback in the progress line. Renamed
   "compiled files unpacked"; the message keeps the exception's last line.

This is still Claude checking Claude, and does not replace Cho's review.
