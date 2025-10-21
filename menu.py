import sys

from alarm import show_alarm_menu
from banner import (
    clear_screen,
    print_banner,
    print_error,
    print_header,
    print_info,
    print_menu_item,
    print_separator,
)
from config import load_config
from history import show_history
from pomodoro import show_pomodoro_menu
from settings import show_settings_menu
from stats import show_statistics_menu
from export import show_export_menu
from timero import show_timer_menu
from utils import get_input, wait_for_key


def show_main_menu() -> None:
    while True:
        clear_screen()
        config = load_config()

        if config.get("show_banner", True):
            print_banner()

        print_header("ГЛАВНОЕ МЕНЮ")

        print_menu_item(1, "⏰ Будильник", "- звонок в указанное время")
        print_menu_item(2, "⏱️  Таймер", "  - обратный отсчет")
        print_menu_item(3, "🍅 Помодоро", "- циклы работы и отдыха")
        print_separator()
        print_menu_item(4, "📊 Статистика", "- анализ продуктивности")
        print_menu_item(5, "📝 История", "- просмотр всех действий")
        print_menu_item(6, "💾 Экспорт", "- сохранить данные")
        print_separator()
        print_menu_item(7, "⚙️  Настройки", "  - конфигурация программы")
        print_separator()
        print_menu_item(0, "🚪 Выход", "")

        print()
        choice = get_input("Выберите пункт меню")

        if choice == "1":
            show_alarm_menu()
        elif choice == "2":
            show_timer_menu()
        elif choice == "3":
            show_pomodoro_menu()
        elif choice == "4":
            show_statistics_menu()
        elif choice == "5":
            show_history()
        elif choice == "6":
            show_export_menu()
        elif choice == "7":
            show_settings_menu()
        elif choice == "0":
            print_info("До свидания! Успешной работы! 🍅")
            sys.exit(0)
        else:
            print_error("Неверный выбор. Попробуйте снова.")
            wait_for_key()
