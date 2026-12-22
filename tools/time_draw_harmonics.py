"""Time the Draw harmonics tab under Pyodide in headless Chromium
(docs/design/tabs/draw_harmonics.md, Q1).

This script runs the page to measure it; it is not an independent check.
It opens the page with ``?engine=pyodide``, waits for sonore to load, and
for the schwa (40 harmonics of about 100 Hz) and the heaviest setting (64
equal harmonics of about 50 Hz) at 2, 10 and 30 s times three sounds each
from Play (or the edit, at 2 s, which plays by itself) to the sound, with
the synthesis alone from the page's log. Each sound has a new F0 (0.1 Hz
apart), so none was made before.

Pyodide comes from a local copy, as cdn.jsdelivr.net may be unreachable:
the release tarball from github.com/pyodide/pyodide/releases (the version
in app/worker.js), unpacked and linked into the repository as ``_pyodide``
(git ignores it), so tools/serve.py serves it on the page's own origin. The
sonore wheel the worker asks PyPI for is answered from ``--wheel``
(``pip download --no-deps sonore==<the pinned version>``).

    ln -s /path/to/pyodide _pyodide
    python tools/time_draw_harmonics.py --wheel sonore-0.11.0-py3-none-any.whl [--chromium PATH]
"""

import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_page import free_port  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument(
    "--wheel", required=True, help="the sonore wheel app/worker.js installs"
)
parser.add_argument(
    "--chromium", help="path to a Chromium to use instead of Playwright's own"
)
args = parser.parse_args()
WHEEL = str(Path(args.wheel).resolve())
PORT = free_port()
server = subprocess.Popen(
    [sys.executable, str(ROOT / "tools" / "serve.py"), "--port", str(PORT)],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
MADE = r"made (\S+) s in ([\d.]+) s \(synthesis ([\d.]+) s\)"


def made_count(page):
    return len(re.findall(MADE, page.locator("#log-lines").text_content()))


def settle(page):
    time.sleep(1)
    page.wait_for_function(
        "!document.querySelector('.synth-progress')", timeout=300_000
    )
    time.sleep(1)


try:
    time.sleep(2)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=args.chromium,
            args=["--autoplay-policy=no-user-gesture-required"],
        )
        context = browser.new_context()
        context.route(
            "https://files.pythonhosted.org/**",
            lambda route: route.fulfill(
                path=WHEEL,
                content_type="application/octet-stream",
                headers={"Access-Control-Allow-Origin": "*"},
            ),
        )
        page = context.new_page()
        page.goto(
            f"http://127.0.0.1:{PORT}/?engine=pyodide&pyodide=http://127.0.0.1:{PORT}/_pyodide/#tab=draw-harmonics"
        )
        page.wait_for_function(
            "document.getElementById('versions').textContent.length > 0",
            timeout=300_000,
        )
        log = page.locator("#log-lines").text_content()
        print(re.search(r"loaded in [^\n]*", log).group(0), flush=True)
        f0box = "#tab-draw_harmonics .slider-value"
        cases = [
            ("schwa, 40 harmonics", "schwa", 100.0, 40),
            ("flat, 64 harmonics", "flat", 50.0, 64),
        ]
        bump = 0
        for name, shape, f0, count in cases:
            for duration in (2, 10, 30):
                for run in range(3):
                    page.fill("#duration", str(duration))
                    page.press("#duration", "Enter")
                    page.select_option("#tab-draw_harmonics .shape", shape)
                    page.fill("#tab-draw_harmonics .count", str(count))
                    page.press("#tab-draw_harmonics .count", "Enter")
                    settle(page)
                    bump += 1
                    before = made_count(page)
                    page.fill(f0box, f"{f0 + 0.1 * bump:.1f}")
                    page.press(f0box, "Enter")  # a new F0: a sound not made before
                    if duration > 3:
                        time.sleep(0.2)
                        page.click("#play")
                    page.wait_for_function(
                        f"document.getElementById('log-lines').textContent.match(/made \\S+ s in [\\d.]+ s \\(synthesis/g)?.length > {before}",
                        timeout=300_000,
                    )
                    seconds, waited, synth = re.findall(
                        MADE, page.locator("#log-lines").text_content()
                    )[-1]
                    print(
                        f"{name}, F0 ~{f0:g} Hz, {duration:2d} s: Play to sound {waited} s (synthesis {synth} s)",
                        flush=True,
                    )
                    if page.locator("#play").text_content().startswith("■"):
                        page.click("#play")
        browser.close()
finally:
    server.terminate()
