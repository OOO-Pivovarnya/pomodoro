import sys

from menu import show_main_menu


def main() -> None:
    try:
        show_main_menu()
    except KeyboardInterrupt:
        print("\n\n✓ Программа остановлена пользователем. До свидания!\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
