"""Puzzle state representation / Представление состояния головоломки."""

from dataclasses import dataclass, field
from typing import List, Optional

from .board import Board, flatten, to_matrix


@dataclass(frozen=True, eq=False, init=False)
class PuzzleState:
    """Immutable board with optional path metadata.

    The board property returns a copy for callers using the matrix interface.
    Equality and hashing depend only on the board and its dimensions.
    """

    tiles: Board
    rows: int
    cols: int
    parent: Optional['PuzzleState'] = field(repr=False)
    move: str
    depth: int

    def __init__(self, board: List[List[int]],
                 parent: Optional['PuzzleState'] = None,
                 move: str = "") -> None:
        rows = len(board)
        cols = len(board[0]) if rows else 0
        if not rows or not cols or any(len(row) != cols for row in board):
            raise ValueError("Puzzle state must be a non-empty rectangular board")
        object.__setattr__(self, 'tiles', flatten(board))
        object.__setattr__(self, 'rows', rows)
        object.__setattr__(self, 'cols', cols)
        object.__setattr__(self, 'parent', parent)
        object.__setattr__(self, 'move', move)
        object.__setattr__(self, 'depth', parent.depth + 1 if parent is not None else 0)

    @property
    def board(self) -> List[List[int]]:
        return to_matrix(self.tiles, self.cols)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PuzzleState):
            return NotImplemented
        return (self.rows, self.cols, self.tiles) == (other.rows, other.cols, other.tiles)

    def __hash__(self) -> int:
        return hash((self.rows, self.cols, self.tiles))

    def __str__(self) -> str:
        return '\n'.join(' '.join(map(str, row)) for row in self.board)
