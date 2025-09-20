from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from playwright.sync_api import sync_playwright

if TYPE_CHECKING:
    from pathlib import Path


@dataclass
class BrowserConfig:
    headless: bool = True
    record_video_dir: Path | None = None


class BrowserSession:
    def __init__(self, cfg: BrowserConfig):
        self.cfg = cfg
        self.pw = None
        self.browser = None
        self.context = None
        self.page = None

    def __enter__(self):
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch(headless=self.cfg.headless)
        self.context = self.browser.new_context(
            record_video_dir=str(self.cfg.record_video_dir) if self.cfg.record_video_dir else None
        )
        self.page = self.context.new_page()
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.context:
            self.context.close()  # ensures video is saved
        if self.browser:
            self.browser.close()
        if self.pw:
            self.pw.stop()
