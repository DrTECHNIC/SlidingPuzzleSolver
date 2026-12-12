"""Search outcomes shared by solvers and the graphical interface."""

from enum import Enum
from math import isfinite
from typing import List, NamedTuple, Optional


class SearchStatus(str, Enum):
    SOLVED = "solved"
    UNSOLVABLE = "unsolvable"
    LIMIT = "limit"
    ERROR = "error"
    CANCELLED = "cancelled"


class SearchResponse(NamedTuple):
    status: SearchStatus
    moves: Optional[List[str]] = None
    detail: str = ""


class SearchLimitExceeded(RuntimeError):
    """The search stopped before proving or finding a solution."""


def validate_limits(timeout: float, max_expanded: int, max_enqueued: int) -> None:
    if (type(timeout) not in (int, float) or not 0 < timeout or not isfinite(timeout)):
        raise ValueError("Search timeout must be positive and finite")
    if (type(max_expanded) is not int or max_expanded < 1 or
            type(max_enqueued) is not int or max_enqueued < 1):
        raise ValueError("Search state limits must be positive integers")
