#!/usr/bin/env python3
"""
Main entry point for the Sliding Puzzle Solver application.

Главная точка входа для приложения решения головоломки "Пятнашки".
"""

import tkinter as tk
from gui.puzzle_gui import PuzzleGUI


def main() -> None:
    """
    Initialize and run the application.

    Инициализирует и запускает приложение.
    """
    try:
        root = tk.Tk()
        app = PuzzleGUI(root)
        root.mainloop()
    except Exception as e:
        # Fallback error handling if GUI fails to initialize
        # Резервная обработка ошибок, если GUI не может инициализироваться
        print(f"Failed to start application: {e}")
        input("Press Enter to exit...")


if __name__ == "__main__":
    main()
