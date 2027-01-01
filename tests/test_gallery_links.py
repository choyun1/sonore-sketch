"""Each tab links to the section of sonore's gallery that explains its sound."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GALLERY = "https://choyun1.github.io/sonore/gallery/"


def test_every_tab_links_to_a_gallery_section():
    """Every tab button names a gallery page and section (#h-...) and the page's title. Whether the
    section is still there is not checked here, since the gallery is in sonore's repository."""
    index = (ROOT / "index.html").read_text()
    buttons = re.findall(r'<button role="tab"[^>]*>', index)
    assert buttons
    for button in buttons:
        tab = re.search(r'data-tab="(\w+)"', button).group(1)
        href = re.search(r'data-gallery="([^"]*)"', button)
        title = re.search(r'data-gallery-title="([^"]+)"', button)
        assert href and title, f"{tab} has no gallery link"
        assert re.fullmatch(re.escape(GALLERY) + r"\w+\.html#h-[\w-]+", href.group(1)), href.group(1)
