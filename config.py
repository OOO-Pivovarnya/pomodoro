import json
from pathlib import Path
from typing import Any


CONFIG_FILE = "pomodoro_config.json"

DEFAULT_CONFIG = {
    "default_melody": "IMBA",
    "default_timezone": "+03:00",
    "default_work_duration": "25m",
    "default_break_duration": "5m",
    "show_banner": True,
    "sound_enabled": True,
}


def load_config() -> dict[str, Any]:
    config_path = Path(CONFIG_FILE)

    if not config_path.exists():
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
            for key, value in DEFAULT_CONFIG.items():
                if key not in config:
                    config[key] = value
            return config
    except (json.JSONDecodeError, IOError):
        return DEFAULT_CONFIG.copy()


def save_config(config: dict[str, Any]) -> None:
    config_path = Path(CONFIG_FILE)

    try:
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"Ошибка при сохранении конфигурации: {e}")


def update_config(key: str, value: Any) -> None:
    config = load_config()
    config[key] = value
    save_config(config)


def reset_config() -> None:
    save_config(DEFAULT_CONFIG.copy())
