import sys
import time
from datetime import timedelta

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
    format_timedelta,
    get_input,
    is_exit_command,
    parse_duration,
    wait_for_key,
)


def show_timer_menu() -> None:
    clear_screen()
    print_header("РЕЖИМ ТАЙМЕРА")

    config = load_config()
    default_melody = config.get("default_melody", "IMBA")

    print_info("Для выхода введите: q или exit")

    duration_str = get_input("Введите длительность (например: 5s, 20m, 1h30m, 1h8m15s)")
    if not duration_str or is_exit_command(duration_str):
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
    if is_exit_command(melody_choice):
        print_info("Возврат в главное меню...")
        time.sleep(0.5)
        return
    elif melody_choice.isdigit() and 1 <= int(melody_choice) <= len(melodies):
        melody = melodies[int(melody_choice) - 1]
    elif not melody_choice:
        melody = default_melody
    else:
        print_error("Неверный выбор мелодии. Используется по умолчанию.")
        melody = default_melody

    try:
        duration = parse_duration(duration_str)

        print_success(
            f"Таймер установлен на {duration}, " "для остановки нажмите Ctrl+C"
        )
        input("  Нажмите Enter для запуска...")

        restart = run_timer(duration, melody)
        if restart:
            show_timer_menu()

    except ValueError as e:
        print_error(f"Ошибка: {e}")
        wait_for_key()

    except KeyboardInterrupt:
        print_info("Таймер остановлен пользователем.")


def run_timer(duration: timedelta, melody: str = "IMBA") -> bool:
    print("\n  ⏱️ Режим таймера активирован!")
    print(f"  Длительность: {format_timedelta(duration)}")
    print(f"  Мелодия: {melody}")
    print("\n  Обратный отсчет начат...\n")

    save_action(
        action_type="timer",
        details={"duration": str(duration), "melody": melody},
    )

    try:
        start_time = time.time()
        total_seconds = int(duration.total_seconds())

        while True:
            elapsed = time.time() - start_time
            remaining_seconds = total_seconds - int(elapsed)

            if remaining_seconds <= 0:
                break

            remaining = timedelta(seconds=remaining_seconds)
            progress = (elapsed / total_seconds) * 100
            bar_length = 40
            filled = int((progress / 100) * bar_length)
            bar = "█" * filled + "░" * (bar_length - filled)

            clear_line()
            sys.stdout.write(
                f"  ⏱️  [{bar}] {progress:5.1f}% | " f"⏳ {format_timedelta(remaining)}"
            )
            sys.stdout.flush()

            time.sleep(0.1)

        print("\n\n  ⏰ ВРЕМЯ ВЫШЛО! ⏰")
        print("  Нажмите Ctrl+C для остановки...\n")

        while True:
            play_alarm(melody)

    except KeyboardInterrupt:
        elapsed = time.time() - start_time
        elapsed_td = timedelta(seconds=int(elapsed))
        remaining = duration - elapsed_td

        if remaining.total_seconds() > 0:
            print("\n\n  ✓ Таймер остановлен пользователем.")
            print(f"  ⏱️  Прошло времени: {format_timedelta(elapsed_td)}")
            print(f"  ⏳ Оставалось: {format_timedelta(remaining)}")
        else:
            print("\n\n  ✓ Таймер завершен!")
            print(f"  ⏱️  Всего времени: {format_timedelta(duration)}")

    print("\n" + "─" * 60)
    print("    [1] 🔄 Запустить новый таймер")
    print("    [2] ↩️  Вернуться в главное меню")
    print()

    try:
        choice = get_input("Выберите действие")
        return choice == "1"
    except (KeyboardInterrupt, EOFError):
        return False
