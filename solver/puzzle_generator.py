"""Puzzle generator / Генератор решаемых головоломок."""

import random
from typing import List

from .board import goal_tiles, neighbor_table, to_matrix
from .board_validator import BoardValidator
from utils.constants import DEFAULT_RANDOM_MOVES


class PuzzleGenerator:
    """Generates random solvable sliding puzzle configurations."""

    @staticmethod
    def generate_solvable_puzzle(rows: int, cols: int,
                                 num_moves: int = DEFAULT_RANDOM_MOVES) -> List[List[int]]:
        """Generate a board by legal moves from the goal, without immediate reversals."""
        BoardValidator.validate_dimensions(rows, cols)
        if type(num_moves) is not int or num_moves < 0:
            raise ValueError("Number of moves must be a non-negative integer")

        tiles = list(goal_tiles(rows, cols))
        neighbors = neighbor_table(rows, cols)
        blank = len(tiles) - 1
        previous = -1
        for _ in range(num_moves):
            _, destination = random.choice([edge for edge in neighbors[blank]
                                             if edge[1] != previous])
            tiles[blank], tiles[destination] = tiles[destination], tiles[blank]
            previous, blank = blank, destination
        return to_matrix(tiles, cols)

    @staticmethod
    def is_solvable(board: List[List[int]], rows: int, cols: int) -> bool:
        """Check whether the standard goal is reachable."""
        return BoardValidator.is_solvable(board, rows, cols)
