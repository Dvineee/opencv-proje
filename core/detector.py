from __future__ import annotations

import cv2
import numpy as np

from .colors import ColorAnalyzer
from .templates import TemplateMatcher


class TileDetector:
    def __init__(self) -> None:
        self.color_analyzer = ColorAnalyzer()
        self.template_matcher = TemplateMatcher()

    def detect(self, frame: np.ndarray) -> dict:
        if frame is None or frame.size == 0:
            return {"number": None, "color": "Bilinmiyor", "confidence": 0.0}

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 120, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return {"number": None, "color": "Bilinmiyor", "confidence": 0.0}

        largest = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest)
        roi = frame[y : y + h, x : x + w]
        if roi.size == 0:
            return {"number": None, "color": "Bilinmiyor", "confidence": 0.0}

        color = self.color_analyzer.detect_color(roi)
        number, score = self.template_matcher.match(roi)
        return {
            "number": number,
            "color": color,
            "confidence": round(float(score), 3),
        }
