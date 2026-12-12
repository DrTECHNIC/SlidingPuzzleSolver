"""Solve larger puzzles by fixing rows and columns in sequence."""

import heapq
from itertools import count
from math import isfinite
from time import monotonic
from typing import List, Optional

from .board_validator import BoardValidator
from .puzzle_solver import SearchLimitExceeded
from utils.constants import DIRECTIONS, SEARCH_TIMEOUT_SECONDS, MAX_EXPANDED_STATES, MAX_ENQUEUED_STATES


class ConstructiveSolver:
    """Find a valid, not necessarily shortest, sequence of moves."""

    @staticmethod
    def solve(board: List[List[int]], rows: int, cols: int, *,
              timeout: float = SEARCH_TIMEOUT_SECONDS,
              max_expanded: int = MAX_EXPANDED_STATES,
              max_enqueued: int = MAX_ENQUEUED_STATES) -> Optional[List[str]]:
        """Limits on states apply separately to each tile-placement search."""
        if (type(timeout) not in (int, float) or timeout <= 0 or not isfinite(timeout) or
                type(max_expanded) is not int or max_expanded < 1 or
                type(max_enqueued) is not int or max_enqueued < 1):
            raise ValueError("Invalid search limits")
        deadline = monotonic() + timeout
        if not BoardValidator.is_solvable(board, rows, cols):
            return None
        tiles = [tile for row in board for tile in row]
        goal = list(range(1, rows * cols)) + [0]
        positions = [0] * len(tiles)
        for i, tile in enumerate(tiles):
            positions[tile] = i
        neighbors = []
        for i in range(len(tiles)):
            r, c = divmod(i, cols)
            neighbors.append([(move, (r + dr) * cols + c + dc)
                              for move, (dr, dc) in DIRECTIONS.items()
                              if 0 <= r + dr < rows and 0 <= c + dc < cols])
        distances = [[abs(i // cols - j // cols) + abs(i % cols - j % cols)
                      for j in range(len(tiles))] for i in range(len(tiles))]
        locked = set()
        moves = []

        def place(targets):
            # Track only the blank and the tiles being placed. Other unlocked
            # tiles are interchangeable during this local search.
            start = (positions[0],) + tuple(positions[goal[i]] for i in targets)
            path = ConstructiveSolver._place(start, tuple(targets), neighbors, distances,
                                             locked, deadline, max_expanded, max_enqueued)
            for move, destination in path:
                blank = positions[0]
                tile = tiles[destination]
                tiles[blank], tiles[destination] = tile, 0
                positions[tile], positions[0] = blank, destination
                moves.append(move)
            locked.update(targets)

        # The final pair in a row/column must be placed together; locking one
        # prematurely can make the other unreachable.
        for r in range(rows - 2):
            for c in range(cols - 2):
                place([r * cols + c])
            place([r * cols + cols - 2, r * cols + cols - 1])
        for c in range(cols - 2):
            place([(rows - 2) * cols + c, (rows - 1) * cols + c])
        place([(rows - 2) * cols + cols - 2, (rows - 2) * cols + cols - 1,
               (rows - 1) * cols + cols - 2])
        if tiles != goal:
            raise RuntimeError("Constructive search produced an invalid solution")
        return moves

    @staticmethod
    def _place(start, targets, neighbors, distances, locked, deadline,
               max_expanded, max_enqueued):
        def heuristic(state):
            remaining = [(position, target) for position, target in zip(state[1:], targets)
                         if position != target]
            if not remaining:
                return 0
            return (5 * sum(distances[position][target] for position, target in remaining)
                    + min(distances[state[0]][position] - 1 for position, _ in remaining))

        sequence = count()
        h = heuristic(start)
        queue = [(h, h, next(sequence), 0, start)]
        costs = {start: 0}
        predecessors = {}
        expanded = 0
        enqueued = 1
        while queue:
            if monotonic() >= deadline:
                raise SearchLimitExceeded("Time limit reached.")
            _, _, _, cost, state = heapq.heappop(queue)
            if cost != costs[state]:
                continue
            if state[1:] == targets:
                path = []
                while state in predecessors:
                    previous, move = predecessors[state]
                    path.append((move, state[0]))
                    state = previous
                return path[::-1]
            if expanded >= max_expanded:
                raise SearchLimitExceeded("Tile placement expansion limit reached.")
            expanded += 1
            blank = state[0]
            for move, destination in neighbors[blank]:
                if destination in locked:
                    continue
                successor = (destination,) + tuple(blank if p == destination else p
                                                   for p in state[1:])
                next_cost = cost + 1
                if next_cost >= costs.get(successor, float('inf')):
                    continue
                if enqueued >= max_enqueued:
                    raise SearchLimitExceeded("Tile placement queue limit reached.")
                enqueued += 1
                costs[successor] = next_cost
                predecessors[successor] = state, move
                h = heuristic(successor)
                heapq.heappush(queue, (next_cost + h, h, next(sequence), next_cost, successor))
        raise RuntimeError("No path for tile placement")
