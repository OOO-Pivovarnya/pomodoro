import csv
import json

from banner import (
    clear_screen,
    print_error,
    print_header,
    print_info,
    print_menu_item,
    print_success,
)
from utils import get_input, wait_for_key
from history import get_history
from stats import get_statistics


def show_export_menu() -> None:
    while True:
        try:
            clear_screen()
            print_header("ЭКСПОРТ ДАННЫХ")

            print_menu_item(1, "Экспорт истории в CSV")
            print_menu_item(2, "Экспорт статистики в JSON")
            print_menu_item(0, "↩️  Назад")

            print()
            choice = get_input("Выберите пункт меню")

            if choice == "1":
                filename = get_input("Имя файла (Enter для pomodoro_export.csv)")
                if not filename:
                    filename = "pomodoro_export.csv"
                export_history_to_csv(filename)
                wait_for_key()
            elif choice == "2":
                filename = get_input("Имя файла (Enter для pomodoro_stats.json)")
                if not filename:
                    filename = "pomodoro_stats.json"
                export_statistics_to_json(filename)
                wait_for_key()
            elif choice == "0":
                break
            else:
                print_error("Неверный выбор. Попробуйте снова.")
                wait_for_key()

        except KeyboardInterrupt:
            break


def export_history_to_csv(filename: str = "pomodoro_export.csv") -> None:
    history = get_history()

    if not history:
        print_info("Нет данных для экспорта")
        return

    all_detail_keys = set()
    for entry in history:
        if "details" in entry and isinstance(entry["details"], dict):
            all_detail_keys.update(entry["details"].keys())

    fieldnames = ["timestamp", "action_type"] + sorted(all_detail_keys)

    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for entry in history:
            row = {
                "timestamp": entry["timestamp"],
                "action_type": entry["action_type"],
            }

            if "details" in entry and isinstance(entry["details"], dict):
                for key in all_detail_keys:
                    row[key] = entry["details"].get(key, "-")

            writer.writerow(row)

    print_success(f"Данные экспортированы в {filename}")


def export_statistics_to_json(filename: str = "pomodoro_stats.json") -> None:
    stats = get_statistics()

    stats["total_time"] = str(stats["total_time"])

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    print_success(f"Статистика экспортирована в {filename}")
