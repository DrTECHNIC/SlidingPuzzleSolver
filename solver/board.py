"""Shared operations on flat puzzle boards / Общие операции над полем."""

from functools import lru_cache
from typing import List, Sequence, Tuple

from utils.constants import DIRECTIONS, EMPTY_TILE

Board = Tuple[int, ...]
NeighborTable = Tuple[Tuple[Tuple[str, int], ...], ...]


def flatten(board: Sequence[Sequence[int]]) -> Board:
    return tuple(tile for row in board for tile in row)


def to_matrix(tiles: Sequence[int], cols: int) -> List[List[int]]:
    return [list(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]


def goal_tiles(rows: int, cols: int) -> Board:
    return tuple(range(1, rows * cols)) + (EMPTY_TILE,)


@lru_cache(maxsize=81)
def neighbor_table(rows: int, cols: int) -> NeighborTable:
    """Precompute legal blank moves for each position of a rectangular board."""
    table = []
    for index in range(rows * cols):
        r, c = divmod(index, cols)
        table.append(tuple((move, (r + dr) * cols + c + dc)
                           for move, (dr, dc) in DIRECTIONS.items()
                           if 0 <= r + dr < rows and 0 <= c + dc < cols))
    return tuple(table)


def swap_tiles(tiles: Board, first: int, second: int) -> Board:
    updated = list(tiles)
    updated[first], updated[second] = updated[second], updated[first]
    return tuple(updated)


def apply_move(tiles: Board, blank: int, move: str,
               neighbors: NeighborTable) -> Tuple[Board, int]:
    for direction, destination in neighbors[blank]:
        if direction == move:
            return swap_tiles(tiles, blank, destination), destination
    raise ValueError(f"Illegal blank move: {move}")


def tile_distance(tile: int, index: int, cols: int) -> int:
    row, col = divmod(index, cols)
    target_row, target_col = divmod(tile - 1, cols)
    return abs(row - target_row) + abs(col - target_col)


def manhattan_distance(tiles: Board, cols: int) -> int:
    return sum(tile_distance(tile, index, cols) for index, tile in enumerate(tiles)
               if tile != EMPTY_TILE)
