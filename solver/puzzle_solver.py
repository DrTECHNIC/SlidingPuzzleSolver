"""A* algorithm implementation / Реализация алгоритма A*."""

import heapq
from itertools import count
from time import monotonic
from typing import List, Tuple, Optional, Dict

from .board import (Board, flatten, goal_tiles, manhattan_distance, neighbor_table,
                    swap_tiles, tile_distance, to_matrix)
from .puzzle_state import PuzzleState
from .board_validator import BoardValidator
from .search_result import SearchLimitExceeded, validate_limits
from utils.constants import (EMPTY_TILE, SEARCH_TIMEOUT_SECONDS,
                             MAX_EXPANDED_STATES, MAX_ENQUEUED_STATES)


class PuzzleSolver:
    """Find an optimal solution using A* with the Manhattan heuristic."""

    @staticmethod
    def manhattan_distance(state: PuzzleState, rows: int, cols: int) -> int:
        return manhattan_distance(state.tiles, cols)

    @staticmethod
    def get_neighbors(state: PuzzleState, rows: int, cols: int) -> List[PuzzleState]:
        """Return adjacent states through the matrix-compatible public interface."""
        try:
            blank = state.tiles.index(EMPTY_TILE)
        except ValueError:
            return []
        return [PuzzleState(to_matrix(swap_tiles(state.tiles, blank, destination), cols),
                            state, move)
                for move, destination in neighbor_table(rows, cols)[blank]]

    @staticmethod
    def create_goal_board(rows: int, cols: int) -> List[List[int]]:
        BoardValidator.validate_dimensions(rows, cols)
        return to_matrix(goal_tiles(rows, cols), cols)

    @staticmethod
    def solve(initial_board: List[List[int]], rows: int, cols: int, *,
              timeout: float = SEARCH_TIMEOUT_SECONDS,
              max_expanded: int = MAX_EXPANDED_STATES,
              max_enqueued: int = MAX_ENQUEUED_STATES) -> Optional[List[str]]:
        """Return shortest moves, None for an unsolvable board, or raise on a limit.

        max_enqueued counts every queue insertion, including superseded entries.
        Invalid boards and search limits raise ValueError.
        """
        validate_limits(timeout, max_expanded, max_enqueued)
        deadline = monotonic() + timeout
        if not BoardValidator.is_solvable(initial_board, rows, cols):
            return None

        start = flatten(initial_board)
        goal = goal_tiles(rows, cols)
        neighbors = neighbor_table(rows, cols)
        sequence = count()
        open_set = [(manhattan_distance(start, cols), next(sequence), 0,
                     start, start.index(EMPTY_TILE))]
        g_score: Dict[Board, int] = {start: 0}
        came_from: Dict[Board, Tuple[Board, str]] = {}
        expanded = 0
        enqueued = 1

        while open_set:
            if monotonic() >= deadline:
                raise SearchLimitExceeded("Time limit reached.")
            priority, _, cost, current, blank = heapq.heappop(open_set)
            if cost != g_score[current]:
                continue
            if current == goal:
                return PuzzleSolver._reconstruct_path(current, came_from)
            if expanded >= max_expanded:
                raise SearchLimitExceeded("Expansion limit reached.")
            expanded += 1
            for move, destination in neighbors[blank]:
                neighbor = swap_tiles(current, blank, destination)
                tentative_cost = cost + 1
                if neighbor in g_score and tentative_cost >= g_score[neighbor]:
                    continue
                if enqueued >= max_enqueued:
                    raise SearchLimitExceeded("Queue insertion limit reached.")
                enqueued += 1
                g_score[neighbor] = tentative_cost
                came_from[neighbor] = (current, move)
                # Only the tile swapped with the blank changes its Manhattan distance.
                tile = current[destination]
                heuristic = (priority - cost - tile_distance(tile, destination, cols)
                             + tile_distance(tile, blank, cols))
                heapq.heappush(open_set, (tentative_cost + heuristic, next(sequence),
                                         tentative_cost, neighbor, destination))
        return None

    @staticmethod
    def _reconstruct_path(goal: Board, came_from: Dict[Board, Tuple[Board, str]]) -> List[str]:
        path = []
        current = goal
        while current in came_from:
            current, move = came_from[current]
            path.append(move)
        return path[::-1]
