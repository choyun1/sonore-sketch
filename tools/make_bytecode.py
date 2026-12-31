"""Make app/python-bytecode.tar.gz: the page's Python modules compiled ahead of time.

Pyodide's NumPy and SciPy, and sonore's wheel, hold their modules as ``.py``
source with no compiled bytecode, and Pyodide does not keep what it compiles,
so every visit compiles about 600 modules again while ``import sonore`` runs
(2.6 s of a 4.6 s import in headless Chromium, tools/measure_compile.py;
docs/design/startup.md, B1).
This script loads the page's Python as the worker does, in headless Chromium,
imports what the worker imports, and packs the bytecode of every module that
came from a ``.py`` file into one archive. The worker unpacks it before
importing, so Python reads the compiled files instead of compiling.

The bytecode is made inside Pyodide because a ``.pyc`` file is only read by
the Python version that wrote it. Each file holds a hash of its source
(``CHECKED_HASH``), so Python checks it against the source it has and
compiles the source as before when they differ: an archive made for another
version of a package cannot run that version's old code (startup.md, B3).

    pip install -e . playwright
    python tools/make_bytecode.py                  # writes app/python-bytecode.tar.gz
    python tools/make_bytecode.py --out other.tar.gz

The Pages workflow runs it before each deploy, so the archive always matches
the deployed pins and is not committed (startup.md, B2). Needs
cdn.jsdelivr.net and files.pythonhosted.org.
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from check_page import free_port  # noqa: E402

WORKER = (ROOT / "app" / "worker.js").read_text()
PYODIDE = re.search(r'PYODIDE_VERSION = "([^"]+)"', WORKER).group(1)
WHEEL = re.search(r'SONORE_WHEEL =\s*"([^"]+)"', WORKER).group(1)
FILES = json.loads((ROOT / "src" / "sonore_sketch" / "files.json").read_text())
ARCHIVE = ROOT / "app" / "python-bytecode.tar.gz"

# What the worker imports before it says it is ready (app/worker.js, load).
# A module imported later, by one tab, is compiled when that tab first needs
# it, as before, which keeps the archive to what every visit waits for.
IMPORTS = "import sonore, sonore_sketch.page, sonore_sketch.live"

COMPILE = r"""
import gzip, importlib.util, io, json, os, py_compile, sys, tarfile
import numpy
roots = (os.path.dirname(os.path.dirname(numpy.__file__)) + "/", "/home/pyodide/")  # the packages, and sonore_sketch
files = sorted({m.__file__ for m in list(sys.modules.values())
                if isinstance(getattr(m, "__file__", None), str) and m.__file__.endswith(".py") and m.__file__.startswith(roots)})
buffer = io.BytesIO()
with tarfile.open(fileobj=buffer, mode="w") as tar:
    for source in files:
        cached = importlib.util.cache_from_source(source)
        py_compile.compile(source, cfile=cached, doraise=True, invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)
        tar.add(cached, arcname=cached.lstrip("/"))
packed = gzip.compress(buffer.getvalue(), compresslevel=9, mtime=0)
import base64, scipy, sonore
json.dumps({"modules": len(files), "archive": base64.b64encode(packed).decode(),
            "versions": f"NumPy {numpy.__version__}, SciPy {scipy.__version__}, sonore {sonore.__version__}, Python {sys.version.split()[0]}"})
"""

SCRIPT = r"""
async ([indexURL, wheel, files, imports, compile]) => {
  const { loadPyodide } = await import(`${indexURL}pyodide.mjs`);
  const py = await loadPyodide({ indexURL });
  await py.loadPackage(["numpy", "scipy", wheel]);
  py.FS.mkdirTree("/home/pyodide/sonore_sketch");
  for (const name of files) py.FS.writeFile(`/home/pyodide/sonore_sketch/${name}`, await (await fetch(`src/sonore_sketch/${name}`)).text());
  py.runPython(`import sys; sys.path.insert(0, "/home/pyodide")\n${imports}`);
  return py.runPython(compile);
}
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ARCHIVE, help="where to write the archive")
    parser.add_argument("--chromium", help="path to a Chromium to use instead of Playwright's own")
    args = parser.parse_args()

    from playwright.sync_api import sync_playwright

    port = free_port()
    server = subprocess.Popen([sys.executable, str(ROOT / "tools" / "serve.py"), "--port", str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True, executable_path=args.chromium)
            try:
                page = browser.new_page()
                page.goto(f"http://127.0.0.1:{port}/?engine=local")  # an origin to fetch the sources from, with no Pyodide of its own
                index_url = f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE}/full/"
                result = json.loads(page.evaluate(SCRIPT, [index_url, WHEEL, FILES, IMPORTS, COMPILE]))
            finally:
                browser.close()
    finally:
        server.terminate()
    archive = base64.b64decode(result["archive"])
    args.out.write_bytes(archive)
    print(f"{args.out}: {result['modules']} modules, {len(archive) / 1e6:.1f} MB ({result['versions']}, Pyodide {PYODIDE})")


if __name__ == "__main__":
    main()
