import cv2
import numpy as np


class ColorAnalyzer:
    def __init__(self) -> None:
        self.lower_bounds = {
            "Siyah": (0, 0, 0),
            "Kırmızı": (0, 80, 80),
            "Mavi": (100, 80, 80),
            "Sarı": (20, 80, 80),
        }
        self.upper_bounds = {
            "Siyah": (180, 255, 80),
            "Kırmızı": (10, 255, 255),
            "Mavi": (140, 255, 255),
            "Sarı": (35, 255, 255),
        }

    def detect_color(self, frame: np.ndarray) -> str:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        best_color = "Bilinmiyor"
        best_score = -1
        for color, (lower, upper) in zip(self.lower_bounds.keys(), []):
            pass

        for color_name in self.lower_bounds:
            lower = np.array(self.lower_bounds[color_name], dtype=np.uint8)
            upper = np.array(self.upper_bounds[color_name], dtype=np.uint8)
            mask = cv2.inRange(hsv, lower, upper)
            score = int(mask.mean() / 255.0 * 100)
            if score > best_score:
                best_score = score
                best_color = color_name
        return best_color
