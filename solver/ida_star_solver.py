"""Memory-bounded optimal search using iterative deepening A*."""

from math import inf
from time import monotonic
from typing import List, Optional

from .board import Board, flatten, goal_tiles, neighbor_table, swap_tiles
from .board_validator import BoardValidator
from .heuristics import estimate, estimate_after_move
from .search_result import SearchLimitExceeded, validate_limits
from utils.constants import (MAX_IDA_TILES, SEARCH_TIMEOUT_SECONDS,
                             MAX_EXPANDED_STATES, MAX_ENQUEUED_STATES)


class IDAStarSolver:
    """Find a shortest path without storing the full search frontier."""

    @staticmethod
    def solve(board: List[List[int]], rows: int, cols: int, *,
              timeout: float = SEARCH_TIMEOUT_SECONDS,
              max_expanded: int = MAX_EXPANDED_STATES,
              max_enqueued: int = MAX_ENQUEUED_STATES) -> Optional[List[str]]:
        """Return optimal moves or None for an unsolvable board.

        The limits count expanded and visited nodes across all iterations;
        visited nodes include roots and nodes rejected by the cost threshold.
        """
        validate_limits(timeout, max_expanded, max_enqueued)
        deadline = monotonic() + timeout
        if not BoardValidator.is_solvable(board, rows, cols):
            return None
        if rows * cols > MAX_IDA_TILES:
            raise ValueError(f"IDA* supports at most {MAX_IDA_TILES} tiles")
        start = flatten(board)
        goal = goal_tiles(rows, cols)
        neighbors = neighbor_table(rows, cols)
        start_blank = start.index(0)
        start_h = estimate(start, rows, cols)
        path = []
        on_path = {start}
        expanded = 0
        visited = 0

        def visit(tiles: Board, blank: int, h: int, bound: int) -> Optional[float]:
            nonlocal expanded, visited
            if monotonic() >= deadline:
                raise SearchLimitExceeded("IDA* time limit reached.")
            if visited >= max_enqueued:
                raise SearchLimitExceeded("IDA* node visit limit reached.")
            visited += 1
            cost = len(path) + h
            if cost > bound:
                return cost
            if tiles == goal:
                return None
            if expanded >= max_expanded:
                raise SearchLimitExceeded("IDA* expansion limit reached.")
            expanded += 1
            next_bound = inf
            candidates = []
            for move, destination in neighbors[blank]:
                successor = swap_tiles(tiles, blank, destination)
                if successor not in on_path:
                    successor_h = estimate_after_move(tiles, successor, blank,
                                                      destination, cols, h)
                    candidates.append((successor_h, move, destination, successor))
            candidates.sort(key=lambda candidate: candidate[0])
            for successor_h, move, destination, successor in candidates:
                path.append(move)
                on_path.add(successor)
                exceeded = visit(successor, destination, successor_h, bound)
                if exceeded is None:
                    return None
                on_path.remove(successor)
                path.pop()
                next_bound = min(next_bound, exceeded)
            return next_bound

        bound = start_h
        while True:
            exceeded = visit(start, start_blank, start_h, bound)
            if exceeded is None:
                return path
            if exceeded == inf:
                return None
            bound = int(exceeded)
