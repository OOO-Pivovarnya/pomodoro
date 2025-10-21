import sys
import time
from datetime import datetime, timezone

from banner import (
    clear_screen,
    print_error,
    print_header,
    print_info,
    print_success,
)
from config import load_config
from history import save_action
from sounds import get_available_melodies, play_alarm
from utils import (
    clear_line,
    get_input,
    is_exit_command,
    parse_datetime_with_date,
    parse_time,
    parse_timezone,
    wait_for_key,
)


def show_alarm_menu() -> None:
    clear_screen()
    print_header("РЕЖИМ БУДИЛЬНИКА")

    config = load_config()
    default_tz = config.get("default_timezone", "+03:00")
    default_melody = config.get("default_melody", "IMBA")

    print_info(
        f"Текущие настройки: часовой пояс {default_tz}, " f"мелодия {default_melody}"
    )
    print_info("Для выхода введите: q или exit")

    date_str = get_input("Введите дату (DD.MM.YYYY или Enter для сегодня)")
    if is_exit_command(date_str):
        print_info("Возврат в главное меню...")
        time.sleep(0.5)
        return

    time_str = get_input("Введите время (HH:MM или HH:MM:SS)")
    if not time_str or is_exit_command(time_str):
        print_info("Возврат в главное меню...")
        time.sleep(0.5)
        return

    print()
    print("  Доступные мелодии:")
    melodies = get_available_melodies()
    for i, melody in enumerate(melodies, 1):
        print(f"    [{i}] {melody}")
    print()

    melody_choice = get_input(f"Выберите мелодию (Enter для {default_melody})")
    if melody_choice.isdigit() and 1 <= int(melody_choice) <= len(melodies):
        melody = melodies[int(melody_choice) - 1]
    elif not melody_choice:
        melody = default_melody
    else:
        print_error("Неверный выбор мелодии. Используется по умолчанию.")
        melody = default_melody

    try:
        tz = parse_timezone(default_tz)

        if date_str:
            alarm_time = parse_datetime_with_date(date_str, time_str, tz)
        else:
            alarm_time = parse_time(time_str, tz)

        now = datetime.now(tz)
        if alarm_time <= now:
            print_error("Нельзя установить будильник на время в прошлом!")
            wait_for_key()
            return

        date_display = alarm_time.strftime("%d.%m.%Y %H:%M:%S")
        print_success(
            f"Будильник установлен на {date_display}, " "для остановки нажмите Ctrl+C"
        )
        input("\n  Нажмите Enter для запуска...")

        restart = run_alarm(alarm_time, melody, tz)
        if restart:
            show_alarm_menu()

    except ValueError as e:
        print_error(f"Ошибка: {e}")
        wait_for_key()

    except KeyboardInterrupt:
        print_info("Будильник остановлен пользователем.")


def run_alarm(
    alarm_time: datetime, melody: str = "IMBA", tz: timezone = timezone.utc
) -> bool:
    print("\n  🔔 Режим будильника активирован!")
    alarm_str = alarm_time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"  Будильник сработает в: {alarm_str}")
    print(f"  Часовой пояс: {tz}")
    print(f"  Мелодия: {melody}")

    save_action(
        action_type="alarm",
        details={
            "alarm_time": alarm_time.isoformat(),
            "melody": melody,
            "timezone": str(tz),
        },
    )

    try:
        while True:
            now = datetime.now(tz)

            if now >= alarm_time:
                break

            clear_line()
            sys.stdout.write(
                f"  Текущее время: {now.strftime('%H:%M:%S')} | "
                f"До будильника: {str(alarm_time - now).split('.')[0]}"
            )
            sys.stdout.flush()

            time.sleep(0.1)

        print("  \n\n  ⏰ БУДИЛЬНИК! ⏰")
        print("  Нажмите Ctrl+C для остановки...\n")

        while True:
            play_alarm(melody)

    except KeyboardInterrupt:
        now = datetime.now(tz)
        if alarm_time > now:
            remaining = alarm_time - now

            if remaining.total_seconds() > 0:
                print("\n\n  ✓ Будильник остановлен пользователем.")
                print(
                    f"  ⏰ До будильника оставалось: " f"{str(remaining).split('.')[0]}"
                )
        else:
            print("\n\n  ✓ Будильник прозвенел в назначенное время!")

    print("\n" + "─" * 60)
    print("    [1] 🔄 Поставить новый будильник")
    print("    [2] ↩️  Вернуться в главное меню")
    print()

    try:
        choice = get_input("Выберите действие")
        return choice == "1"
    except (KeyboardInterrupt, EOFError):
        return False
