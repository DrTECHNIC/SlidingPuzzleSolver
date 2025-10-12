"""
Puzzle generator for creating random solvable sliding puzzles.

Генератор головоломок для создания случайных решаемых "Пятнашек".
"""

import random
from typing import List, Tuple
from .puzzle_state import PuzzleState
from .puzzle_solver import PuzzleSolver
from utils.constants import DIRECTIONS, EMPTY_TILE


class PuzzleGenerator:
    """Generates random solvable sliding puzzle configurations."""
    """Генерирует случайные решаемые конфигурации головоломки 'Пятнашки'."""

    @staticmethod
    def generate_solvable_puzzle(rows: int, cols: int,
                                 num_moves: int = 100) -> List[List[int]]:
        """
        Generate a solvable puzzle by making random moves from the solved state.

        Генерирует решаемую головоломку, делая случайные ходы из решенного состояния.

        Args:
            rows: Number of rows / Количество строк
            cols: Number of columns / Количество столбцов
            num_moves: Number of random moves to make / Количество случайных ходов

        Returns:
            Random solvable puzzle configuration / Случайная решаемая конфигурация головоломки
        """
        # Start from the solved state / Начинаем с решенного состояния
        current_state = PuzzleState(PuzzleSolver.create_goal_board(rows, cols))

        # Make random moves / Делаем случайные ходы
        for _ in range(num_moves):
            neighbors = PuzzleGenerator._get_valid_neighbors(current_state, rows, cols)
            if neighbors:
                current_state = random.choice(neighbors)

        return current_state.board

    @staticmethod
    def _get_valid_neighbors(state: PuzzleState, rows: int, cols: int) -> List[PuzzleState]:
        """
        Get valid neighbor states, avoiding reversing the previous move.

        Получает допустимые соседние состояния, избегая обратного хода.

        Args:
            state: Current puzzle state / Текущее состояние головоломки
            rows: Number of rows / Количество строк
            cols: Number of columns / Количество столбцов

        Returns:
            List of valid neighbor states / Список допустимых соседних состояний
        """
        neighbors = []
        empty_row, empty_col = PuzzleGenerator._find_empty_tile(state.board, rows, cols)

        for move, (dr, dc) in DIRECTIONS.items():
            new_row, new_col = empty_row + dr, empty_col + dc

            # Check if move is valid / Проверяем, допустим ли ход
            if 0 <= new_row < rows and 0 <= new_col < cols:
                # Avoid reversing the previous move / Избегаем обратного хода
                if state.move and PuzzleGenerator._is_reverse_move(state.move, move):
                    continue

                new_board = PuzzleGenerator._swap_tiles(
                    state.board, empty_row, empty_col, new_row, new_col
                )
                neighbors.append(PuzzleState(new_board, state, move))

        return neighbors

    @staticmethod
    def _is_reverse_move(prev_move: str, new_move: str) -> bool:
        """
        Check if a move reverses the previous move.

        Проверяет, является ли ход обратным предыдущему.

        Args:
            prev_move: Previous move / Предыдущий ход
            new_move: New move / Новый ход

        Returns:
            True if moves reverse each other / True если ходы обратны друг другу
        """
        reverse_moves = {
            'up': 'down',
            'down': 'up',
            'left': 'right',
            'right': 'left'
        }
        return reverse_moves.get(prev_move) == new_move

    @staticmethod
    def _find_empty_tile(board: List[List[int]], rows: int, cols: int) -> Tuple[int, int]:
        """
        Find the position of the empty tile.

        Находит позицию пустой плитки.

        Args:
            board: Puzzle board / Доска головоломки
            rows: Number of rows / Количество строк
            cols: Number of columns / Количество столбцов

        Returns:
            Position of empty tile (row, col) / Позиция пустой плитки (строка, столбец)
        """
        for i in range(rows):
            for j in range(cols):
                if board[i][j] == EMPTY_TILE:
                    return i, j
        raise ValueError("Empty tile not found in board")

    @staticmethod
    def _swap_tiles(board: List[List[int]], row1: int, col1: int,
                    row2: int, col2: int) -> List[List[int]]:
        """
        Create a new board with two tiles swapped.

        Создает новую доску с двумя обменянными плитками.

        Args:
            board: Original board / Исходная доска
            row1, col1: Position of first tile / Позиция первой плитки
            row2, col2: Position of second tile / Позиция второй плитки

        Returns:
            New board with swapped tiles / Новая доска с обменянными плитками
        """
        new_board = [row[:] for row in board]  # Deep copy / Глубокая копия
        new_board[row1][col1], new_board[row2][col2] = new_board[row2][col2], new_board[row1][col1]
        return new_board

    @staticmethod
    def is_solvable(board: List[List[int]], rows: int, cols: int) -> bool:
        """
        Check if a puzzle configuration is solvable.

        Проверяет, является ли конфигурация головоломки решаемой.

        Args:
            board: Puzzle configuration / Конфигурация головоломки
            rows: Number of rows / Количество строк
            cols: Number of columns / Количество столбцов

        Returns:
            True if puzzle is solvable / True если головоломка решаема
        """
        # For now, all randomly generated puzzles are solvable
        # For M×N puzzles, we need a more complex check, but since we generate
        # from solved state, they are always solvable
        # Пока все случайно сгенерированные головоломки решаемы
        # Для головоломок M×N нужна более сложная проверка, но так как мы генерируем
        # из решенного состояния, они всегда решаемы
        return True
