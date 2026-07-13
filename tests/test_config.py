from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from config import add_area, load_config, save_config, update_area


def test_load_config_defaults(tmp_path):
    config_path = tmp_path / "config.json"
    config = load_config(config_path)

    assert config["areas"][0]["name"] == "Alan 1"
    assert config["areas"][0]["enabled"] is True

    save_config(config, config_path)
    assert config_path.exists()


def test_add_and_update_area(tmp_path):
    config_path = tmp_path / "config.json"
    config = load_config(config_path)

    new_area = add_area(config, "Alan 2", 10, 20, 30, 40)
    assert new_area["name"] == "Alan 2"
    assert len(config["areas"]) == 2

    updated_area = update_area(config, new_area["id"], name="Alan 2 Güncel", enabled=False)
    assert updated_area["name"] == "Alan 2 Güncel"
    assert updated_area["enabled"] is False
