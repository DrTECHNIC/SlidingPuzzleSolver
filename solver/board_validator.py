"""
Board validation utilities for sliding puzzle.

Утилиты валидации доски для головоломки "Пятнашки".
"""

from typing import List, Set
from utils.constants import EMPTY_TILE


class BoardValidator:
    """Validates puzzle board configurations."""
    """Валидирует конфигурации доски головоломки."""

    @staticmethod
    def validate_board(board: List[List[int]], rows: int, cols: int) -> None:
        """
        Validate the puzzle board configuration.

        Проверяет конфигурацию доски головоломки.

        Args:
            board: The puzzle board to validate
                   Доска головоломки для валидации
            rows: Expected number of rows
                  Ожидаемое количество строк
            cols: Expected number of columns
                  Ожидаемое количество столбцов

        Raises:
            ValueError: If the board configuration is invalid
                        Если конфигурация доски невалидна
        """
        # Check dimensions / Проверяем размерности
        if len(board) != rows:
            raise ValueError(f"Expected {rows} rows, got {len(board)}")

        for i, row in enumerate(board):
            if len(row) != cols:
                raise ValueError(f"Row {i}: expected {cols} columns, got {len(row)}")

        # Check numbers / Проверяем числа
        numbers: Set[int] = set()
        expected_numbers = set(range(rows * cols))
        empty_tile_count = 0

        for i in range(rows):
            for j in range(cols):
                num = board[i][j]
                if num not in expected_numbers:
                    raise ValueError(
                        f"Number {num} at position ({i}, {j}) is outside "
                        f"valid range [0, {rows * cols - 1}]"
                    )
                if num == EMPTY_TILE:
                    empty_tile_count += 1
                elif num in numbers:
                    raise ValueError(f"Duplicate number {num} found at position ({i}, {j})")
                numbers.add(num)

        # Check if empty tile exists / Проверяем наличие пустой плитки
        if empty_tile_count == 0:
            raise ValueError("No empty tile (0) found on the board")
        if empty_tile_count > 1:
            raise ValueError(f"Multiple empty tiles (0) found: {empty_tile_count}")

        # Check if all numbers are present / Проверяем, все ли числа присутствуют
        if len(numbers) != rows * cols:
            missing = expected_numbers - numbers
            raise ValueError(f"Missing numbers: {missing}")
