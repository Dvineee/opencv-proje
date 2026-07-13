from __future__ import annotations

import time
from typing import Optional

import cv2
import numpy as np
import mss
import pygetwindow as gw


class ScreenCapture:
    def __init__(self) -> None:
        self.sct = mss.mss()
        self.last_frame_time = 0.0

    def get_window_rect(self, window_title: str) -> Optional[tuple[int, int, int, int]]:
        try:
            # Try exact match first
            windows = gw.getWindowsWithTitle(window_title)
            if windows:
                window = windows[0]
            else:
                # Try partial match (case-insensitive)
                all_windows = gw.getAllWindows()
                matching = [w for w in all_windows if window_title.lower() in w.title.lower()]
                if matching:
                    window = matching[0]
                else:
                    return None
        except IndexError:
            return None
        return (window.left, window.top, window.width, window.height)

    def capture_window(self, window_title: str) -> Optional[np.ndarray]:
        rect = self.get_window_rect(window_title)
        if rect is None:
            return None
        left, top, width, height = rect
        if width <= 0 or height <= 0:
            return None
        screenshot = self.sct.grab({"left": left, "top": top, "width": width, "height": height})
        frame = np.array(screenshot)
        return cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

    def fps(self) -> float:
        now = time.time()
        elapsed = now - self.last_frame_time
        self.last_frame_time = now
        if elapsed <= 0:
            return 0.0
        return 1.0 / elapsed

    def capture_window_bytes(self, window_title: str) -> Optional[bytes]:
        """Capture the named window and return PNG bytes (or None)."""
        frame = self.capture_window(window_title)
        if frame is None:
            return None
        # Encode to PNG
        ok, buf = cv2.imencode(".png", frame)
        if not ok:
            return None
        return buf.tobytes()
