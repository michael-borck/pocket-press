"""Headless Chrome: HTML file to PDF, and an overflow check.

The browser is found in this order:
1. the CHROME environment variable,
2. Chrome, Chromium or Edge installed on the system,
3. the Chromium that Playwright downloads (``pip install "pocket-press[full]"``,
   then ``pocket-press setup``).
"""
from __future__ import annotations

import functools
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SYSTEM = [
    # macOS
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    # Windows
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    # on PATH (Linux and others)
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome",
    "microsoft-edge", "msedge",
]

INSTALL_HELP = """\
pocket-press needs Google Chrome, Chromium or Microsoft Edge to make PDFs,
and none was found. Pick one:

  1. Install Google Chrome: https://www.google.com/chrome/

  2. Let pocket-press download its own Chromium (about 150 MB), via Playwright:
       uv tool install "pocket-press[full]"    or: pipx install "pocket-press[full]"
       pocket-press setup

  3. Use a browser you already have:
       CHROME=/path/to/chrome pocket-press build mybook.md
"""

NEEDS_DOWNLOAD = """\
No Chrome found. Playwright is installed, but its Chromium isn't downloaded yet.
Run:  pocket-press setup
"""


class BrowserNotFound(RuntimeError):
    pass


def has_playwright() -> bool:
    try:
        import playwright  # noqa: F401
    except ImportError:
        return False
    return True


def system_browser() -> str | None:
    env = os.environ.get("CHROME")
    if env:
        return env
    for c in SYSTEM:
        if os.path.isabs(c):
            if os.path.exists(c):
                return c
        else:
            found = shutil.which(c)
            if found:
                return found
    return None


def playwright_browser() -> str | None:
    """Path to Playwright's Chromium if the package is installed and the browser downloaded."""
    if not has_playwright():
        return None
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            path = p.chromium.executable_path
    except Exception:
        return None
    return path if path and os.path.exists(path) else None


def install_playwright_chromium() -> bool:
    """Download Playwright's Chromium. Returns True on success."""
    r = subprocess.run([sys.executable, "-m", "playwright", "install", "--no-shell", "chromium"])
    playwright_browser_cached.cache_clear()
    return r.returncode == 0 and playwright_browser_cached() is not None


@functools.lru_cache(maxsize=None)
def playwright_browser_cached() -> str | None:
    return playwright_browser()


def locate() -> tuple[str | None, str]:
    """(path, where) for the browser that would be used; path is None if there is none."""
    path = system_browser()
    if path:
        return path, "CHROME" if os.environ.get("CHROME") else "system"
    path = playwright_browser_cached()
    if path:
        return path, "playwright"
    return None, "none"


def _ask(question: str) -> bool:
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        return False
    try:
        return input(question).strip().lower() in ("y", "yes")
    except EOFError:
        return False


@functools.lru_cache(maxsize=None)
def find_chrome() -> str:
    path, _ = locate()
    if path:
        return path
    if has_playwright():
        if _ask("No Chrome found. Download Chromium for pocket-press now (about 150 MB)? [y/N] "):
            if install_playwright_chromium():
                return playwright_browser_cached()  # type: ignore[return-value]
        raise BrowserNotFound(NEEDS_DOWNLOAD)
    raise BrowserNotFound(INSTALL_HELP)


def _run(args: list[str]) -> str:
    base = [find_chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--no-pdf-header-footer", "--virtual-time-budget=10000"]
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        base.append("--no-sandbox")   # Chrome refuses to run as root (e.g. in Docker) without it
    r = subprocess.run(base + args, capture_output=True, text=True, timeout=180)
    return r.stdout


def to_pdf(html_path: Path, pdf_path: Path) -> None:
    _run([f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()])
    if not pdf_path.exists():
        raise RuntimeError(f"Chrome did not write {pdf_path}")


def overflowing(html_path: Path) -> list[str]:
    """Titles of pages/cards whose content does not fit."""
    dom = _run(["--dump-dom", html_path.resolve().as_uri()])
    return re.findall(r'data-overflow="1"[^>]*data-title="([^"]*)"', dom) + \
        re.findall(r'data-title="([^"]*)"[^>]*data-overflow="1"', dom)
