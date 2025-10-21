import json
from datetime import datetime
from pathlib import Path
from typing import Any

from banner import clear_screen, print_header
from utils import get_input


HISTORY_FILE = "pomodoro_history.json"


def save_action(
    action_type: str,
    details: dict[str, Any],
    timestamp: datetime | None = None,
) -> None:
    if timestamp is None:
        timestamp = datetime.now()

    history_entry = {
        "timestamp": timestamp.isoformat(),
        "action_type": action_type,
        "details": details,
    }

    history = _load_history()
    history.append(history_entry)
    _save_history(history)


def get_history() -> list[dict[str, Any]]:
    return _load_history()


def _load_history() -> list[dict[str, Any]]:
    history_path = Path(HISTORY_FILE)

    if not history_path.exists():
        return []

    try:
        with open(history_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def _save_history(history: list[dict[str, Any]]) -> None:
    history_path = Path(HISTORY_FILE)

    try:
        with open(history_path, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"Ошибка при сохранении истории: {e}")


def show_history() -> None:
    while True:
        clear_screen()
        print_header("ИСТОРИЯ ДЕЙСТВИЙ")

        history = get_history()

        if not history:
            print("История пуста.")
        else:
            for i, entry in enumerate(history, 1):
                timestamp = datetime.fromisoformat(entry["timestamp"])
                action_type = entry["action_type"]
                details = entry["details"]

                print(
                    f"  {i}. [{timestamp.strftime('%Y-%m-%d %H:%M:%S')}] "
                    f"  {action_type.upper()}"
                )

                for key, value in details.items():
                    print(f"     {key}: {value}")
                print()

        print("─" * 60)
        print("    [1] 🔄 Обновить историю")
        print("    [2] ↩️  Вернуться в главное меню")
        print()

        try:
            choice = get_input("Выберите действие")
            if choice == "1":
                continue
            else:
                break
        except (KeyboardInterrupt, EOFError):
            break
