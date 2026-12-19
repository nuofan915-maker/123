# -*- coding: utf-8 -*-
"""Windows UI sound playback with throttling and a quiet fallback."""
import sys
import time
from pathlib import Path

try:
    import winsound
except ImportError:
    winsound = None

STYLES = {"柔铃": "bell", "水滴": "drop", "木音": "wood"}


class SoundFeedback:
    def __init__(self):
        root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
        self.paths = {(style, kind): root / "assets" / f"{style}_{kind}.wav"
                      for style in STYLES.values() for kind in ("hover", "click")}
        self.enabled = True
        self.style = "bell"
        self.last_played = 0.0

    def set_style(self, label):
        if label in STYLES:
            self.style = STYLES[label]

    def play(self, kind):
        if not self.enabled or winsound is None:
            return
        now = time.monotonic()
        if kind == "hover" and now - self.last_played < .13:
            return
        path = self.paths[self.style, kind]
        if not path.is_file():
            return
        try:
            winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
            self.last_played = now
        except (OSError, RuntimeError):
            pass
