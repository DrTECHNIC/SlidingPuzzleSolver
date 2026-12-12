"""
A* algorithm implementation for solving sliding puzzles.

Реализация алгоритма A* для решения головоломки "Пятнашки".
"""

import heapq
from itertools import count
from math import isfinite
from time import monotonic
from typing import List, Tuple, Optional, Dict
from .puzzle_state import PuzzleState
from .board_validator import BoardValidator
from utils.constants import (DIRECTIONS, EMPTY_TILE, SEARCH_TIMEOUT_SECONDS,
                             MAX_EXPANDED_STATES, MAX_ENQUEUED_STATES)


_BoardKey = Tuple[Tuple[int, ...], ...]


class SearchLimitExceeded(RuntimeError):
    """The search stopped before proving or finding a solution."""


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
        BoardValidator.validate_dimensions(rows, cols)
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
    def solve(initial_board: List[List[int]], rows: int, cols: int, *,
              timeout: float = SEARCH_TIMEOUT_SECONDS,
              max_expanded: int = MAX_EXPANDED_STATES,
              max_enqueued: int = MAX_ENQUEUED_STATES) -> Optional[List[str]]:
        """
        Solve the sliding puzzle using A* search algorithm.

        Решает головоломку "Пятнашки" с использованием алгоритма поиска A*.

        Args:
            initial_board: Starting configuration / Начальная конфигурация
            rows: Number of rows / Количество строк
            cols: Number of columns / Количество столбцов

        Returns:
            List of moves to solve the puzzle, or None if no solution exists
            Список ходов для решения головоломки или None, если решения нет.

        Search limits:
            timeout: Maximum search time in seconds.
            max_expanded: Maximum number of expanded states.
            max_enqueued: Maximum total number of inserted queue entries, including stale entries.

        Raises:
            ValueError: If the board or limits are invalid.
            SearchLimitExceeded: If a search limit is reached before a result is found.
        """
        if (type(timeout) not in (int, float) or not 0 < timeout or
                not isfinite(timeout)):
            raise ValueError("Search timeout must be positive and finite")
        if (type(max_expanded) is not int or max_expanded < 1 or
                type(max_enqueued) is not int or max_enqueued < 1):
            raise ValueError("Search state limits must be positive integers")
        deadline = monotonic() + timeout
        if not BoardValidator.is_solvable(initial_board, rows, cols):
            return None

        start_state = PuzzleState([list(row) for row in initial_board])
        goal_key = tuple(tuple(row) for row in PuzzleSolver.create_goal_board(rows, cols))
        start_key = tuple(tuple(row) for row in start_state.board)
        sequence = count()
        open_set = [(PuzzleSolver.manhattan_distance(start_state, rows, cols),
                     next(sequence), 0, start_state)]
        g_score: Dict[_BoardKey, int] = {start_key: 0}
        came_from: Dict[_BoardKey, Tuple[_BoardKey, str]] = {}

        expanded = 0
        enqueued = 1
        while open_set:
            if monotonic() >= deadline:
                raise SearchLimitExceeded("Time limit reached.")
            _, _, cost, current = heapq.heappop(open_set)
            current_key = tuple(tuple(row) for row in current.board)
            # Ignore superseded queue entries / Пропускаем устаревшие записи очереди.
            if cost != g_score[current_key]:
                continue

            if current_key == goal_key:
                return PuzzleSolver._reconstruct_path(current_key, came_from)

            if expanded >= max_expanded:
                raise SearchLimitExceeded("Expansion limit reached.")
            expanded += 1
            for neighbor in PuzzleSolver.get_neighbors(current, rows, cols):
                neighbor_key = tuple(tuple(row) for row in neighbor.board)
                tentative_cost = cost + 1
                if neighbor_key in g_score and tentative_cost >= g_score[neighbor_key]:
                    continue

                # Count every insertion, including entries later superseded by a shorter path.
                if enqueued >= max_enqueued:
                    raise SearchLimitExceeded("Queue insertion limit reached.")
                enqueued += 1
                g_score[neighbor_key] = tentative_cost
                came_from[neighbor_key] = (current_key, neighbor.move)
                priority = tentative_cost + PuzzleSolver.manhattan_distance(neighbor, rows, cols)
                heapq.heappush(open_set, (priority, next(sequence), tentative_cost, neighbor))

        return None

    @staticmethod
    def _reconstruct_path(goal_key: _BoardKey,
                          came_from: Dict[_BoardKey, Tuple[_BoardKey, str]]) -> List[str]:
        """Reconstruct the path using the latest predecessor of each state."""
        path = []
        current_key = goal_key
        while current_key in came_from:
            current_key, move = came_from[current_key]
            path.append(move)
        return path[::-1]
