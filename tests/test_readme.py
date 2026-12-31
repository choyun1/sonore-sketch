"""The README's images and links to files in this repository."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_readme_images_exist():
    """Every local image the README shows is in the repository."""
    readme = (ROOT / "README.md").read_text()
    for path in re.findall(r'(?:src|srcset)="((?:docs|app)/[^"]+)"', readme):
        assert (ROOT / path).is_file(), path


def test_readme_links_to_docs_that_exist():
    """Every link from the README to a file in this repository lands on one."""
    readme = (ROOT / "README.md").read_text()
    for path in re.findall(r"\]\(((?:docs/|[A-Z]+\.)[^)#]*)\)", readme):
        assert (ROOT / path).exists(), path
