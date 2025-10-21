from banner import (
    clear_screen,
    print_error,
    print_header,
    print_info,
    print_menu_item,
    print_separator,
    print_success,
)
from config import load_config, reset_config, update_config
from sounds import get_available_melodies
from utils import get_input, parse_duration, parse_timezone, wait_for_key


def show_settings_menu() -> None:
    while True:
        try:
            clear_screen()
            print_header("НАСТРОЙКИ")

            config = load_config()

            print("  Текущие настройки:")
            print()
            melody = config.get("default_melody", "IMBA")
            tz = config.get("default_timezone", "+03:00")
            work = config.get("default_work_duration", "25m")
            brk = config.get("default_break_duration", "5m")
            banner = "Да" if config.get("show_banner", True) else "Нет"
            sound = "Да" if config.get("sound_enabled", True) else "Нет"

            print(f"    Мелодия по умолчанию:        {melody}")
            print(f"    Часовой пояс:                {tz}")
            print(f"    Длительность работы:         {work}")
            print(f"    Длительность перерыва:       {brk}")
            print(f"    Показывать баннер:           {banner}")
            print(f"    Звук включен:                {sound}")
            print()

            print_separator()
            print_menu_item(1, "Изменить мелодию по умолчанию")
            print_menu_item(2, "Изменить часовой пояс")
            print_menu_item(3, "Изменить длительность работы")
            print_menu_item(4, "Изменить длительность перерыва")
            print_menu_item(5, "Вкл/Выкл баннер при запуске")
            print_menu_item(6, "Вкл/Выкл звук")
            print_separator()
            print_menu_item(7, "🔄 Сбросить настройки")
            print_menu_item(0, "↩️  Назад")

            print()
            choice = get_input("Выберите пункт меню")

            if choice == "1":
                change_default_melody()
            elif choice == "2":
                change_timezone()
            elif choice == "3":
                change_work_duration()
            elif choice == "4":
                change_break_duration()
            elif choice == "5":
                toggle_banner()
            elif choice == "6":
                toggle_sound()
            elif choice == "7":
                confirm = get_input("Сбросить все настройки? (yes/no)")
                if confirm.lower() in ["yes", "y", "да", "д"]:
                    reset_config()
                    print_success("Настройки сброшены к значениям по умолчанию")
                    wait_for_key()
            elif choice == "0":
                break
            else:
                print_error("Неверный выбор. Попробуйте снова.")
                wait_for_key()

        except KeyboardInterrupt:
            break


def change_default_melody() -> None:
    clear_screen()
    print_header("ВЫБОР МЕЛОДИИ")

    melodies = get_available_melodies()
    for i, melody in enumerate(melodies, 1):
        print(f"    [{i}] {melody}")
    print()

    choice = get_input("Выберите мелодию")
    if choice.isdigit() and 1 <= int(choice) <= len(melodies):
        melody = melodies[int(choice) - 1]
        update_config("default_melody", melody)
        print_success(f"Мелодия по умолчанию изменена на: {melody}")
    else:
        print_error("Неверный выбор")

    wait_for_key()


def change_timezone() -> None:
    clear_screen()
    print_header("ЧАСОВОЙ ПОЯС")

    print_info("Формат: +HH:MM или -HH:MM (например: +03:00, -05:00)")

    tz_str = get_input("Введите часовой пояс")
    if tz_str:
        try:
            parse_timezone(tz_str)
            update_config("default_timezone", tz_str)
            print_success(f"Часовой пояс изменен на: {tz_str}")
        except ValueError as e:
            print_error(f"Ошибка: {e}")

    wait_for_key()


def change_work_duration() -> None:
    clear_screen()
    print_header("ДЛИТЕЛЬНОСТЬ РАБОТЫ")

    duration_str = get_input("Введите длительность (примеры: 5s, 20m, 1h30m)")
    if duration_str:
        try:
            parse_duration(duration_str)
            update_config("default_work_duration", duration_str)
            print_success(f"Длительность работы изменена на: {duration_str}")
        except ValueError as e:
            print_error(f"Ошибка: {e}")

    wait_for_key()


def change_break_duration() -> None:
    clear_screen()
    print_header("ДЛИТЕЛЬНОСТЬ ПЕРЕРЫВА")

    duration_str = get_input("Введите длительность (примеры: 5s, 20m, 1h30m)")
    if duration_str:
        try:
            parse_duration(duration_str)
            update_config("default_break_duration", duration_str)
            print_success(f"Длительность перерыва изменена на: {duration_str}")
        except ValueError as e:
            print_error(f"Ошибка: {e}")

    wait_for_key()


def toggle_banner() -> None:
    config = load_config()
    current = config.get("show_banner", True)
    update_config("show_banner", not current)

    status = "включен" if not current else "выключен"
    print_success(f"Баннер при запуске {status}")
    wait_for_key()


def toggle_sound() -> None:
    config = load_config()
    current = config.get("sound_enabled", True)
    update_config("sound_enabled", not current)

    status = "включен" if not current else "выключен"
    print_success(f"Звук {status}")
    wait_for_key()
