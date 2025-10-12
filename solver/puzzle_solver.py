"""
A* algorithm implementation for solving sliding puzzles.

Реализация алгоритма A* для решения головоломки "Пятнашки".
"""

import heapq
from typing import List, Tuple, Optional, Dict, Set
from .puzzle_state import PuzzleState
from utils.constants import DIRECTIONS, EMPTY_TILE


class PuzzleSolver:
    """Handles the puzzle solving logic using A* algorithm."""
    """Обрабатывает логику решения головоломки с использованием алгоритма A*."""

    @staticmethod
    def manhattan_distance(state: PuzzleState, rows: int, cols: int) -> int:
        """
        Calculate Manhattan distance heuristic for A* algorithm.

        Вычисляет эвристику манхэттенского расстояния для алгоритма A*.

        Args:
            state: Current puzzle state
                   Текущее состояние головоломки
            rows: Number of rows in the puzzle
                  Количество строк в головоломке
            cols: Number of columns in the puzzle
                  Количество столбцов в головоломке

        Returns:
            Sum of Manhattan distances for all tiles
            Сумма манхэттенских расстояний для всех плиток
        """
        distance = 0
        for i in range(rows):
            for j in range(cols):
                tile_value = state.board[i][j]
                if tile_value != EMPTY_TILE:  # Skip empty tile / Пропускаем пустую плитку
                    # Calculate target position for this tile
                    # Вычисляем целевую позицию для этой плитки
                    target_row = (tile_value - 1) // cols
                    target_col = (tile_value - 1) % cols
                    distance += abs(i - target_row) + abs(j - target_col)
        return distance

    @staticmethod
    def get_neighbors(state: PuzzleState, rows: int, cols: int) -> List[PuzzleState]:
        """
        Generate all possible neighbor states by moving the empty tile.

        Генерирует все возможные соседние состояния путем перемещения пустой плитки.

        Args:
            state: Current puzzle state
                   Текущее состояние головоломки
            rows: Number of rows in the puzzle
                  Количество строк в головоломке
            cols: Number of columns in the puzzle
                  Количество столбцов в головоломке

        Returns:
            List of possible next states
            Список возможных следующих состояний
        """
        neighbors = []

        # Find empty tile position / Находим позицию пустой плитки
        empty_row, empty_col = PuzzleSolver._find_empty_tile(state.board, rows, cols)
        if empty_row is None:
            return neighbors

        for move, (dr, dc) in DIRECTIONS.items():
            new_row, new_col = empty_row + dr, empty_col + dc
            if 0 <= new_row < rows and 0 <= new_col < cols:
                new_board = PuzzleSolver._swap_tiles(
                    state.board, empty_row, empty_col, new_row, new_col
                )
                neighbors.append(PuzzleState(new_board, state, move))

        return neighbors

    @staticmethod
    def _find_empty_tile(board: List[List[int]], rows: int, cols: int) -> Tuple[Optional[int], Optional[int]]:
        """
        Find the position of the empty tile (0).

        Находит позицию пустой плитки (0).

        Args:
            board: Puzzle board / Доска головоломки
            rows: Number of rows / Количество строк
            cols: Number of columns / Количество столбцов

        Returns:
            Tuple (row, col) of empty tile, or (None, None) if not found
            Кортеж (строка, столбец) пустой плитки или (None, None) если не найдена
        """
        for i in range(rows):
            for j in range(cols):
                if board[i][j] == EMPTY_TILE:
                    return i, j
        return None, None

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
    def create_goal_board(rows: int, cols: int) -> List[List[int]]:
        """
        Create the goal configuration for the puzzle.

        Создает целевую конфигурацию для головоломки.

        Args:
            rows: Number of rows / Количество строк
            cols: Number of columns / Количество столбцов

        Returns:
            Goal board configuration / Целевая конфигурация доски
        """
        goal_board = []
        num = 1
        for i in range(rows):
            row = []
            for j in range(cols):
                if i == rows - 1 and j == cols - 1:
                    row.append(EMPTY_TILE)  # Empty tile in bottom right / Пустая плитка в правом нижнем углу
                else:
                    row.append(num)
                    num += 1
            goal_board.append(row)
        return goal_board

    @staticmethod
    def solve(initial_board: List[List[int]], rows: int, cols: int) -> Optional[List[str]]:
        """
        Solve the sliding puzzle using A* search algorithm.

        Решает головоломку "Пятнашки" с использованием алгоритма поиска A*.

        Args:
            initial_board: Starting configuration / Начальная конфигурация
            rows: Number of rows / Количество строк
            cols: Number of columns / Количество столбцов

        Returns:
            List of moves to solve the puzzle, or None if no solution exists
            Список ходов для решения головоломки или None, если решения нет
        """
        goal_board = PuzzleSolver.create_goal_board(rows, cols)
        start_state = PuzzleState(initial_board)
        goal_state = PuzzleState(goal_board)

        # Check if already solved / Проверяем, не решена ли уже головоломка
        if start_state == goal_state:
            return []

        # Initialize A* algorithm data structures
        # Инициализируем структуры данных алгоритма A*
        open_set = []
        heapq.heappush(open_set, (0, start_state))
        g_score: Dict[PuzzleState, int] = {start_state: 0}
        f_score: Dict[PuzzleState, int] = {
            start_state: PuzzleSolver.manhattan_distance(start_state, rows, cols)
        }
        open_set_hash: Set[PuzzleState] = {start_state}

        while open_set:
            _, current = heapq.heappop(open_set)
            open_set_hash.remove(current)

            if current == goal_state:
                return PuzzleSolver._reconstruct_path(current)

            for neighbor in PuzzleSolver.get_neighbors(current, rows, cols):
                tentative_g_score = g_score[current] + 1

                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = (
                        tentative_g_score +
                        PuzzleSolver.manhattan_distance(neighbor, rows, cols)
                    )
                    if neighbor not in open_set_hash:
                        heapq.heappush(open_set, (f_score[neighbor], neighbor))
                        open_set_hash.add(neighbor)

        return None  # No solution found / Решение не найдено

    @staticmethod
    def _reconstruct_path(goal_state: PuzzleState) -> List[str]:
        """
        Reconstruct the solution path from goal to start.

        Восстанавливает путь решения от цели к началу.

        Args:
            goal_state: The solved puzzle state / Решенное состояние головоломки

        Returns:
            List of moves in correct order / Список ходов в правильном порядке
        """
        path = []
        current = goal_state
        while current.parent:
            path.append(current.move)
            current = current.parent
        return path[::-1]  # Reverse to get moves from start to goal / Переворачиваем чтобы получить ходы от начала к цели
