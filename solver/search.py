"""Select the solving algorithm independently of the graphical interface."""

from typing import List

from .board_validator import BoardValidator
from .constructive_solver import ConstructiveSolver
from .puzzle_solver import PuzzleSolver
from .search_result import SearchLimitExceeded, SearchResponse, SearchStatus
from utils.constants import (MAX_OPTIMAL_TILES, SEARCH_TIMEOUT_SECONDS,
                             MAX_EXPANDED_STATES, MAX_ENQUEUED_STATES)


def solve_puzzle(board: List[List[int]], rows: int, cols: int, *,
                 timeout: float = SEARCH_TIMEOUT_SECONDS,
                 max_expanded: int = MAX_EXPANDED_STATES,
                 max_enqueued: int = MAX_ENQUEUED_STATES) -> SearchResponse:
    """Return a structured outcome; invalid input raises ValueError."""
    BoardValidator.validate_dimensions(rows, cols)
    constructive = rows * cols > MAX_OPTIMAL_TILES
    solver = ConstructiveSolver if constructive else PuzzleSolver
    try:
        moves = solver.solve(board, rows, cols, timeout=timeout,
                             max_expanded=max_expanded, max_enqueued=max_enqueued)
    except SearchLimitExceeded as exc:
        return SearchResponse(SearchStatus.LIMIT, detail=str(exc))
    if moves is None:
        return SearchResponse(SearchStatus.UNSOLVABLE)
    detail = "Constructive solution; optimality not guaranteed." if constructive else ""
    return SearchResponse(SearchStatus.SOLVED, moves, detail)
