"""Quarto post-render step (site/_quarto.yml, project: post-render): show every page number under a listing.

Quarto gives list.js no pagination window, so list.js shows two page numbers on each side of the current page and an
ellipsis button that does nothing (Dan, 2026-11-28: "the square with the three dots doesn't take me anywhere"). Quarto
has no listing option for the window, so this step widens it in the rendered pages. With innerWindow 50 every page
number is shown for listings of up to about 100 pages; Find a test has 6 at 60 records a page.
"""
import os
from pathlib import Path

OLD = "pagination: { item:"
NEW = "pagination: { innerWindow: 50, item:"

out = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
for f in out.rglob("*.html"):
    s = f.read_text(encoding="utf-8")
    if OLD in s:
        f.write_text(s.replace(OLD, NEW), encoding="utf-8", newline="")
