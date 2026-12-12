"""Select the solving algorithm independently of the graphical interface."""

from time import monotonic
from typing import List

from .board_validator import BoardValidator
from .constructive_solver import ConstructiveSolver
from .ida_star_solver import IDAStarSolver
from .puzzle_solver import PuzzleSolver
from .search_result import SearchLimitExceeded, SearchResponse, SearchStatus, validate_limits
from utils.constants import (MAX_OPTIMAL_TILES, MAX_IDA_TILES, IDA_TIME_FRACTION,
                             IDA_MAX_SECONDS, SEARCH_TIMEOUT_SECONDS,
                             MAX_EXPANDED_STATES, MAX_ENQUEUED_STATES)


def solve_puzzle(board: List[List[int]], rows: int, cols: int, *,
                 timeout: float = SEARCH_TIMEOUT_SECONDS,
                 max_expanded: int = MAX_EXPANDED_STATES,
                 max_enqueued: int = MAX_ENQUEUED_STATES) -> SearchResponse:
    """Return a structured outcome; invalid input raises ValueError."""
    validate_limits(timeout, max_expanded, max_enqueued)
    BoardValidator.validate_dimensions(rows, cols)
    deadline = monotonic() + timeout
    size = rows * cols
    limits = dict(max_expanded=max_expanded, max_enqueued=max_enqueued)
    detail = ""
    try:
        if size <= MAX_OPTIMAL_TILES:
            moves = PuzzleSolver.solve(board, rows, cols, timeout=timeout, **limits)
        else:
            if size <= MAX_IDA_TILES:
                try:
                    moves = IDAStarSolver.solve(board, rows, cols,
                                                timeout=min(timeout * IDA_TIME_FRACTION,
                                                            IDA_MAX_SECONDS), **limits)
                except SearchLimitExceeded as exc:
                    detail = f" IDA* stopped: {exc}"
                else:
                    if moves is None:
                        return SearchResponse(SearchStatus.UNSOLVABLE)
                    return SearchResponse(SearchStatus.SOLVED, moves, "IDA* solution; optimal.")
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise SearchLimitExceeded("Time limit reached.")
            moves = ConstructiveSolver.solve(board, rows, cols, timeout=remaining, **limits)
            detail = "Constructive solution; optimality not guaranteed." + detail
    except SearchLimitExceeded as exc:
        return SearchResponse(SearchStatus.LIMIT, detail=str(exc))
    if moves is None:
        return SearchResponse(SearchStatus.UNSOLVABLE)
    return SearchResponse(SearchStatus.SOLVED, moves, detail)
