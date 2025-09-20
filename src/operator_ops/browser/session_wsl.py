# src/operator_ops/browser/session_wsl.py
"""WSL-optimized browser session that prefers Windows Edge when available."""

from __future__ import annotations

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

# Re-export the regular session for compatibility
from .session import BrowserSession


class WSLBrowserSession(BrowserSession):
    """Enhanced session for WSL that attempts to use Windows Edge."""

    def _find_edge_path(self) -> str | None:
        """Try to find Windows Edge executable from WSL."""
        possible_paths = [
            "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
            "/mnt/c/Program Files/Microsoft/Edge/Application/msedge.exe",
        ]
        for path in possible_paths:
            if Path(path).exists():
                return path
        return None

    def __enter__(self):
        # Try Edge first in WSL, fall back to regular Chromium
        edge_path = self._find_edge_path() if os.name != "nt" else None

        self.playwright = sync_playwright().start()

        if edge_path and self.config.headless:
            # Edge doesn't support headless well in WSL, use chromium
            self.browser = self.playwright.chromium.launch(
                headless=self.config.headless, args=self.config.browser_args
            )
        elif edge_path:
            # Try to use Edge in headful mode
            try:
                self.browser = self.playwright.chromium.launch(
                    executable_path=edge_path, headless=False, args=self.config.browser_args
                )
            except Exception:
                # Fall back to regular chromium
                self.browser = self.playwright.chromium.launch(
                    headless=self.config.headless, args=self.config.browser_args
                )
        else:
            # Regular launch
            self.browser = self.playwright.chromium.launch(
                headless=self.config.headless, args=self.config.browser_args
            )

        context_options = {}
        if self.config.record_video_dir:
            context_options["record_video_dir"] = str(self.config.record_video_dir)
            context_options["record_video_size"] = {"width": 1280, "height": 720}

        self.context = self.browser.new_context(**context_options)
        self.page = self.context.new_page()
        return self


# Export WSL version as default if needed
if os.name != "nt" and "microsoft" in os.uname().release.lower():
    BrowserSession = WSLBrowserSession
