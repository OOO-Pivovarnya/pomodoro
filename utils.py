import sys
from datetime import datetime, timedelta, timezone


def parse_timezone(tz_string: str) -> timezone:
    if not tz_string:
        return timezone(timedelta(hours=3))

    try:
        if tz_string[0] not in ["+", "-"]:
            raise ValueError("Часовой пояс должен начинаться с + или -")

        sign = 1 if tz_string[0] == "+" else -1

        parts = tz_string[1:].split(":")
        if len(parts) != 2:
            raise ValueError("Формат должен быть +HH:MM или -HH:MM")

        hours = int(parts[0])
        minutes = int(parts[1])

        offset = sign * (hours * 60 + minutes)
        return timezone(timedelta(minutes=offset))

    except (ValueError, IndexError) as e:
        raise ValueError(f"Некорректный формат часового пояса: {e}")


def parse_time(time_string: str, tz: timezone) -> datetime:
    try:
        parts = time_string.split(":")
        if len(parts) == 2:
            hours, minutes = int(parts[0]), int(parts[1])
            seconds = 0
        elif len(parts) == 3:
            hours, minutes, seconds = (
                int(parts[0]),
                int(parts[1]),
                int(parts[2]),
            )
        else:
            raise ValueError("Формат должен быть HH:MM или HH:MM:SS")

        now = datetime.now(tz)
        alarm_time = now.replace(
            hour=hours, minute=minutes, second=seconds, microsecond=0
        )

        if alarm_time <= now:
            alarm_time += timedelta(days=1)

        return alarm_time

    except (ValueError, IndexError) as e:
        raise ValueError(f"Некорректный формат времени: {e}")


def parse_datetime_with_date(
    date_string: str, time_string: str, tz: timezone
) -> datetime:
    try:
        date_parts = date_string.split(".")
        if len(date_parts) != 3:
            raise ValueError("Формат даты должен быть DD.MM.YYYY")

        day = int(date_parts[0])
        month = int(date_parts[1])
        year = int(date_parts[2])

        time_parts = time_string.split(":")
        if len(time_parts) == 2:
            hours, minutes = int(time_parts[0]), int(time_parts[1])
            seconds = 0
        elif len(time_parts) == 3:
            hours, minutes, seconds = (
                int(time_parts[0]),
                int(time_parts[1]),
                int(time_parts[2]),
            )
        else:
            raise ValueError("Формат времени должен быть HH:MM или HH:MM:SS")

        alarm_time = datetime(year, month, day, hours, minutes, seconds, tzinfo=tz)

        now = datetime.now(tz)
        if alarm_time <= now:
            raise ValueError("Нельзя установить будильник на время в прошлом")

        return alarm_time

    except ValueError as e:
        raise ValueError(f"Некорректный формат даты/времени: {e}")


def parse_duration(duration_string: str) -> timedelta:
    try:
        total_seconds = 0
        current_number = ""

        for char in duration_string:
            if char.isdigit():
                current_number += char
            elif char in ["h", "m", "s"]:
                if not current_number:
                    raise ValueError("Число должно предшествовать единице")

                value = int(current_number)
                if char == "h":
                    total_seconds += value * 3600
                elif char == "m":
                    total_seconds += value * 60
                elif char == "s":
                    total_seconds += value

                current_number = ""
            else:
                raise ValueError(f"Неизвестный символ: {char}")

        if current_number:
            raise ValueError("Число должно сопровождаться единицей (h/m/s)")

        if total_seconds <= 0:
            raise ValueError("Длительность должна быть положительной")

        return timedelta(seconds=total_seconds)

    except (ValueError, IndexError) as e:
        raise ValueError(f"Некорректный формат длительности: {e}")


def format_timedelta(td: timedelta) -> str:
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def clear_line() -> None:
    sys.stdout.write("\r\033[K")
    sys.stdout.flush()


def get_input(prompt: str, process_interrupt: bool = False) -> str:
    try:
        return input(f"  ➤ {prompt}: ").strip()
    except (KeyboardInterrupt, EOFError) if process_interrupt else (EOFError):
        print("\n")
        return ""


def is_exit_command(user_input: str) -> bool:
    return user_input.lower() in ["q", "exit", "quit"]


def wait_for_key() -> None:
    input("\n  Нажмите Enter для продолжения...")
