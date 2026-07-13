import json
import uuid
from pathlib import Path
from typing import Any, Dict

DEFAULT_CONFIG = {
    "areas": [
        {
            "id": "area-1",
            "name": "Alan 1",
            "left": 100,
            "top": 100,
            "width": 300,
            "height": 300,
            "enabled": True,
        }
    ]
}


def load_config(path: str | Path | None = None) -> Dict[str, Any]:
    config_path = Path(path or Path(__file__).with_name("config.json"))
    if not config_path.exists():
        save_config(DEFAULT_CONFIG, config_path)
        return DEFAULT_CONFIG

    with config_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_config(config: Dict[str, Any], path: str | Path | None = None) -> None:
    config_path = Path(path or Path(__file__).with_name("config.json"))
    config_path.parent.mkdir(parents=True, exist_ok=True)
    with config_path.open("w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def add_area(config: Dict[str, Any], name: str, left: int, top: int, width: int, height: int) -> Dict[str, Any]:
    area = {
        "id": f"area-{uuid.uuid4().hex[:8]}",
        "name": name,
        "left": left,
        "top": top,
        "width": width,
        "height": height,
        "enabled": True,
    }
    config.setdefault("areas", []).append(area)
    return area


def update_area(config: Dict[str, Any], area_id: str, **updates: Any) -> Dict[str, Any] | None:
    for area in config.setdefault("areas", []):
        if area.get("id") == area_id:
            area.update(updates)
            return area
    return None
