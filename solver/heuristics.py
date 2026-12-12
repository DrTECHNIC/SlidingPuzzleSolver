"""Admissible heuristics for exact sliding puzzle search."""

from bisect import bisect_left
from typing import Iterable

from .board import Board, manhattan_distance, tile_distance


def _line_penalty(targets: Iterable[int]) -> int:
    # Tiles remaining in the line must form an increasing subsequence.
    # Each other tile must leave the line and return (two additional moves).
    tails = []
    count = 0
    for target in targets:
        count += 1
        index = bisect_left(tails, target)
        if index == len(tails):
            tails.append(target)
        else:
            tails[index] = target
    return 2 * (count - len(tails))


def _row_penalty(tiles: Board, row: int, cols: int) -> int:
    return _line_penalty((tile - 1) % cols
                         for tile in tiles[row * cols:(row + 1) * cols]
                         if tile and (tile - 1) // cols == row)


def _column_penalty(tiles: Board, col: int, cols: int) -> int:
    return _line_penalty((tile - 1) // cols for tile in tiles[col::cols]
                         if tile and (tile - 1) % cols == col)


def linear_conflict_penalty(tiles: Board, rows: int, cols: int) -> int:
    """Extra moves beyond Manhattan distance, without counting overlapping pairs twice."""
    return (sum(_row_penalty(tiles, row, cols) for row in range(rows))
            + sum(_column_penalty(tiles, col, cols) for col in range(cols)))


def estimate(tiles: Board, rows: int, cols: int) -> int:
    return manhattan_distance(tiles, cols) + linear_conflict_penalty(tiles, rows, cols)


def estimate_after_move(current: Board, successor: Board, blank: int,
                        destination: int, cols: int, previous: int) -> int:
    """Update Manhattan distance and only the potentially changed conflict line."""
    tile = current[destination]
    h = previous - tile_distance(tile, destination, cols) + tile_distance(tile, blank, cols)
    old_row, old_col = divmod(destination, cols)
    new_row, new_col = divmod(blank, cols)
    goal_row, goal_col = divmod(tile - 1, cols)
    # Moving along a line does not change the relative order of numbered tiles.
    if old_row != new_row and goal_row in (old_row, new_row):
        h += _row_penalty(successor, goal_row, cols) - _row_penalty(current, goal_row, cols)
    if old_col != new_col and goal_col in (old_col, new_col):
        h += (_column_penalty(successor, goal_col, cols)
              - _column_penalty(current, goal_col, cols))
    return h
