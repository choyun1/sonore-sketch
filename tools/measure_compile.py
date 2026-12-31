"""Time how much of the page's ``import sonore`` is compiling Python source.

In headless Chromium, it loads Pyodide, NumPy, SciPy, and sonore's wheel as
the worker does, times ``import sonore``, and then times ``compile()`` of the
source of every module that import loaded from a ``.py`` file in the
packages, which is the work Python does again on every visit when it has no
bytecode to read (docs/design/startup.md, B1). It prints both, the compile
time per package, and whether the packages hold any ``.pyc`` files.

    pip install -e . playwright
    python tools/measure_compile.py --repeats 3

Needs cdn.jsdelivr.net and files.pythonhosted.org.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKER = (ROOT / "app" / "worker.js").read_text()
PYODIDE = re.search(r'PYODIDE_VERSION = "([^"]+)"', WORKER).group(1)
WHEEL = re.search(r'SONORE_WHEEL =\s*"([^"]+)"', WORKER).group(1)

MEASURE = r"""
import collections, json, os, time
start = time.perf_counter()
import sonore
imported = time.perf_counter() - start
import numpy
packages = os.path.dirname(os.path.dirname(numpy.__file__)) + "/"
seconds = collections.Counter()
for name, module in list(sys.modules.items()):
    path = getattr(module, "__file__", None)
    if isinstance(path, str) and path.endswith(".py") and path.startswith(packages):
        source = open(path, "rb").read()
        start = time.perf_counter()
        compile(source, path, "exec")
        seconds[name.split(".")[0]] += time.perf_counter() - start
pyc = sum(name.endswith(".pyc") for top in ("numpy", "scipy", "sonore") for _, _, names in os.walk(packages + top) for name in names)
json.dumps({"import": imported, "compile": sum(seconds.values()), "modules": len([1 for m in list(sys.modules.values()) if str(getattr(m, "__file__", "")).startswith(packages) and str(m.__file__).endswith(".py")]),
            "by_package": {k: round(v, 2) for k, v in seconds.most_common()}, "pyc_files": pyc})
"""

SCRIPT = r"""
async ([indexURL, wheel, measure]) => {
  const { loadPyodide } = await import(`${indexURL}pyodide.mjs`);
  const py = await loadPyodide({ indexURL });
  await py.loadPackage(["numpy", "scipy", wheel]);
  return py.runPython("import sys\n" + measure);
}
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repeats", type=int, default=3, help="how many fresh browsers to measure in")
    parser.add_argument("--chromium", help="path to a Chromium to use instead of Playwright's own")
    args = parser.parse_args()

    from playwright.sync_api import sync_playwright

    index_url = f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE}/full/"
    with sync_playwright() as playwright:
        for _ in range(args.repeats):
            browser = playwright.chromium.launch(headless=True, executable_path=args.chromium)
            try:
                page = browser.new_page()
                page.goto("about:blank")
                result = json.loads(page.evaluate(SCRIPT, [index_url, WHEEL, MEASURE]))
            finally:
                browser.close()
            print(
                f"import sonore {result['import']:.2f} s; compiling its {result['modules']} modules {result['compile']:.2f} s "
                f"{result['by_package']}; .pyc files in numpy, scipy, sonore: {result['pyc_files']}",
                flush=True,
            )
    print(f"(Pyodide {PYODIDE}, {WHEEL.rsplit('/', 1)[1]})")


if __name__ == "__main__":
    sys.exit(main())
