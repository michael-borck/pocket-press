"""Headless Chrome: HTML file to PDF, and an overflow check."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome",
]


def find_chrome() -> str:
    env = os.environ.get("CHROME")
    if env:
        return env
    for c in CANDIDATES:
        if os.path.isabs(c) and os.path.exists(c):
            return c
        found = shutil.which(c)
        if found:
            return found
    raise SystemExit("Chrome or Chromium not found. Install it or set CHROME=/path/to/chrome.")


def _run(args: list[str]) -> str:
    base = [find_chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--no-pdf-header-footer", "--virtual-time-budget=10000"]
    r = subprocess.run(base + args, capture_output=True, text=True, timeout=180)
    return r.stdout


def to_pdf(html_path: Path, pdf_path: Path) -> None:
    _run([f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()])
    if not pdf_path.exists():
        raise SystemExit(f"Chrome did not write {pdf_path}")


def overflowing(html_path: Path) -> list[str]:
    """Titles of pages/cards whose content does not fit."""
    dom = _run(["--dump-dom", html_path.resolve().as_uri()])
    return re.findall(r'data-overflow="1"[^>]*data-title="([^"]*)"', dom) + \
        re.findall(r'data-title="([^"]*)"[^>]*data-overflow="1"', dom)
