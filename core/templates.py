from pathlib import Path

import cv2
import numpy as np


class TemplateMatcher:
    def __init__(self, template_dir: str | Path | None = None) -> None:
        self.template_dir = Path(template_dir or Path(__file__).resolve().parents[1] / "templates_number")
        self.templates = {}
        self._load_templates()

    def _load_templates(self) -> None:
        for path in sorted(self.template_dir.glob("*.png")):
            if path.stem.isdigit():
                img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    self.templates[int(path.stem)] = img

    def match(self, roi: np.ndarray) -> tuple[int | None, float]:
        if roi is None or roi.size == 0:
            return None, 0.0
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        best_value = None
        best_score = 0.0
        for number, template in self.templates.items():
            if template.shape[0] > gray.shape[0] or template.shape[1] > gray.shape[1]:
                continue
            res = cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED)
            _, score, _, _ = cv2.minMaxLoc(res)
            if score > best_score:
                best_score = float(score)
                best_value = number
        return best_value, best_score
