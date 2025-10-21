from datetime import datetime, timedelta
from typing import Any

from banner import clear_screen
from utils import get_input
from history import get_history


def show_statistics_menu() -> None:
    while True:
        clear_screen()

        stats = get_statistics()

        print("\n" + "═" * 75)
        print("📊 СТАТИСТИКА ПРОДУКТИВНОСТИ".center(75))
        print("═" * 75 + "\n")

        print("  📈 ОБЩАЯ СТАТИСТИКА:")
        print(f"     • Всего сеансов: {stats['total_sessions']}")
        print(f"     • Общее время работы: {stats['total_time']}")
        print()

        print("  🎯 ПО ТИПАМ ДЕЙСТВИЙ:")
        draw_bar_chart(stats["by_type"], 40)

        if stats["by_day"]:
            print("  📅 АКТИВНОСТЬ ПО ДНЯМ (последние 7):")
            last_days = dict(sorted(stats["by_day"].items(), reverse=True)[:7])
            draw_bar_chart(last_days, 40)

        print("─" * 60)
        print("    [1] 🔄 Обновить статистику")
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


def get_statistics() -> dict[str, Any]:
    history = get_history()

    if not history:
        return {
            "total_sessions": 0,
            "total_time": timedelta(0),
            "by_type": {},
            "by_day": {},
        }

    stats = {
        "total_sessions": len(history),
        "total_time": timedelta(0),
        "by_type": {"alarm": 0, "timer": 0, "pomodoro": 0},
        "by_day": {},
    }

    for entry in history:
        action_type = entry["action_type"]
        current = stats["by_type"].get(action_type, 0)
        stats["by_type"][action_type] = current + 1

        timestamp = datetime.fromisoformat(entry["timestamp"])
        day_key = timestamp.strftime("%Y-%m-%d")
        stats["by_day"][day_key] = stats["by_day"].get(day_key, 0) + 1

        if action_type == "timer" and "duration" in entry["details"]:
            duration_str = entry["details"]["duration"]
            hours, minutes, seconds = map(int, duration_str.split(":"))
            stats["total_time"] += timedelta(
                hours=hours, minutes=minutes, seconds=seconds
            )
        elif action_type == "pomodoro":
            if "total_time" in entry["details"]:
                time_str = entry["details"]["total_time"]
                hours, minutes, seconds = map(int, time_str.split(":"))
                stats["total_time"] += timedelta(
                    hours=hours, minutes=minutes, seconds=seconds
                )

    return stats


def draw_bar_chart(data: dict[str, int], max_width: int = 50) -> None:
    if not data:
        print("  Нет данных для отображения")
        return

    max_value = max(data.values())
    if max_value == 0:
        print("  Нет данных для отображения")
        return

    print()
    for key, value in sorted(data.items()):
        bar_length = int((value / max_value) * max_width)
        bar = "█" * bar_length
        print(f"  {key:12} │ {bar} {value}")
    print()
