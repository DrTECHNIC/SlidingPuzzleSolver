#!/usr/bin/env python3
"""
Main entry point for the Sliding Puzzle Solver application.

Главная точка входа приложения для решения головоломки «Пятнашки».
"""

import sys
import tkinter as tk
from gui.puzzle_gui import PuzzleGUI


def main() -> int:
    """Initialize and run the application, returning the exit status."""
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        print(f"Failed to start application: {exc}", file=sys.stderr)
        return 1

    try:
        PuzzleGUI(root)
    except tk.TclError as exc:
        root.destroy()
        print(f"Failed to initialize interface: {exc}", file=sys.stderr)
        return 1

    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
