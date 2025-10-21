from math import ceil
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


def show_pomodoro_menu() -> None:
    clear_screen()
    print_header("РЕЖИМ ПОМОДОРО")

    config = load_config()
    default_work = config.get("default_work_duration", "25m")
    default_break = config.get("default_break_duration", "5m")
    default_melody = config.get("default_melody", "IMBA")

    print_info(f"Текущие настройки: работа {default_work}, " f"перерыв {default_break}")
    print_info("Для выхода введите: q или exit")

    work_str = get_input(
        f"Длительность работы (примеры: 5s, 20m, 1h30m. " f"Enter для {default_work})"
    )
    if is_exit_command(work_str):
        print_info("Возврат в главное меню...")
        time.sleep(0.5)
        return
    if not work_str:
        work_str = default_work

    break_str = get_input(
        f"Длительность перерыва (примеры: 5s, 20m, 1h30m. "
        f"Enter для {default_break})"
    )
    if is_exit_command(break_str):
        print_info("Возврат в главное меню...")
        time.sleep(0.5)
        return
    if not break_str:
        break_str = default_break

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
        work_duration = parse_duration(work_str)
        break_duration = parse_duration(break_str)

        print_success(
            f"Помодоро: {work_duration} работы, {break_duration}"
            + " перерыва, для остановки нажмите Ctrl+C",
        )
        input("  Нажмите Enter для запуска...")

        restart = run_pomodoro(work_duration, break_duration, melody)
        if restart:
            show_pomodoro_menu()

    except ValueError as e:
        print_error(f"Ошибка: {e}")
        wait_for_key()

    except KeyboardInterrupt:
        print_info("Помодоро остановлен пользователем.")


def run_pomodoro(
    work_duration: timedelta, break_duration: timedelta, melody: str = "IMBA"
) -> bool:
    print("\n  🍅 Режим Помодоро активирован!")
    print(f"  Рабочий интервал: {format_timedelta(work_duration)}")
    print(f"  Перерыв: {format_timedelta(break_duration)}")
    print(f"  Мелодия: {melody}")

    round_number = 1
    completed_rounds = 0  # Завершенные полные раунды (работа + перерыв)
    is_work_phase = True
    session_start_time = time.time()

    try:
        while True:
            if is_work_phase:
                phase_name = "РАБОТА"
                phase_emoji = "💼"
                current_duration = work_duration
            else:
                phase_name = "ПЕРЕРЫВ"
                phase_emoji = "☕"
                current_duration = break_duration

            print(f"\n  {phase_emoji} Раунд #{round_number} - {phase_name}")
            print(f"  Длительность: {format_timedelta(current_duration)}\n")

            start_time = time.time()
            total_seconds = int(current_duration.total_seconds())

            while True:
                elapsed = time.time() - start_time
                remaining_seconds = total_seconds - int(elapsed)

                if remaining_seconds <= 0:
                    break

                remaining = timedelta(seconds=remaining_seconds)
                progress = (elapsed / total_seconds) * 100
                bar_length = 30
                filled = ceil((progress / 100) * bar_length)
                bar = "█" * filled + "░" * (bar_length - filled)

                clear_line()
                sys.stdout.write(
                    f"  [{bar}] {progress:4.0f}% | " f"⏳ {format_timedelta(remaining)}"
                )
                sys.stdout.flush()

                time.sleep(0.1)

            ending = "А" if is_work_phase else ""
            print(f"\n\n  🔔 {phase_name} ЗАВЕРШЕН{ending}!")

            play_alarm(melody, duration=10)

            if is_work_phase:
                is_work_phase = False
            else:
                is_work_phase = True
                completed_rounds += 1
                round_number += 1

            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\n  ✓ Помодоро остановлен пользователем.")
        print(f"  📊 Всего выполнено раундов: {completed_rounds}")

        if "start_time" in locals():
            elapsed_total = time.time() - start_time
        else:
            elapsed_total = 0
        elapsed_mins = int(elapsed_total // 60)
        elapsed_secs = int(elapsed_total % 60)
        print(f"  ⏱️  Времени в текущем раунде: {elapsed_mins}м {elapsed_secs}с")

    total_session_time = time.time() - session_start_time
    save_action(
        action_type="pomodoro",
        details={
            "work_duration": str(work_duration),
            "break_duration": str(break_duration),
            "completed_rounds": completed_rounds,
            "total_time": str(timedelta(seconds=int(total_session_time))),
            "melody": melody,
        },
    )

    print("\n" + "─" * 60)
    print("    [1] 🔄 Запустить новый помодоро")
    print("    [2] ↩️  Вернуться в главное меню")
    print()

    try:
        choice = get_input("Выберите действие")
        return choice == "1"
    except (KeyboardInterrupt, EOFError):
        return False
