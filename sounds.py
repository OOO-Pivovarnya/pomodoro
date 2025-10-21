import time
import os
import subprocess
from typing import Callable

from banner import print_error


def play_local_mp3(filename):
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        sounds_dir = os.path.join(current_dir, "assets/sounds")
        filepath = os.path.join(sounds_dir, filename)

        if os.path.exists(filepath):
            subprocess.run(["afplay", filepath])
            return True
        else:
            print_error(f"Файл не найден: {filename}")
            return False
    except Exception as e:
        print_error(f"Ошибка воспроизведения: {e}")
        return False


def beep_melody_1() -> None:
    play_local_mp3("1.mp3")


def beep_melody_2() -> None:
    play_local_mp3("2.mp3")


def beep_melody_3() -> None:
    play_local_mp3("3.mp3")


def beep_melody_4() -> None:
    play_local_mp3("4.mp3")


def beep_melody_5() -> None:
    play_local_mp3("5.mp3")


def beep_melody_6() -> None:
    play_local_mp3("assets/sounds6.mp3")


MELODIES: dict[str, Callable[[], None]] = {
    "simple": beep_melody_1,
    "triple": beep_melody_2,
    "long-short": beep_melody_3,
    "fast": beep_melody_4,
    "IMBA": beep_melody_5,
    "ascending": beep_melody_6,
}


def play_alarm(melody_name: str = "ascending", duration: int | None = None) -> None:
    if melody_name not in MELODIES:
        melody_name = "IMBA"

    start_time = time.time()

    while (duration is None) or (time.time() - start_time < duration):
        melody_func = MELODIES[melody_name]
        melody_func()
        time.sleep(1)


def get_available_melodies() -> list[str]:
    return list(MELODIES.keys())
