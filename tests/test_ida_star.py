import random
import unittest
from collections import deque
from itertools import permutations
from unittest.mock import patch

from solver.board import manhattan_distance, neighbor_table, swap_tiles, to_matrix
from solver.heuristics import estimate, estimate_after_move, linear_conflict_penalty
from solver.ida_star_solver import IDAStarSolver
from solver.search import solve_puzzle
from solver.search_result import SearchLimitExceeded, SearchStatus


def distances(rows, cols, max_depth=None):
    """Independent breadth-first reference distances."""
    goal = tuple(range(1, rows * cols)) + (0,)
    known = {goal: 0}
    queue = deque([goal])
    while queue:
        state = queue.popleft()
        if known[state] == max_depth:
            continue
        blank = state.index(0)
        row, col = divmod(blank, cols)
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            r, c = row + dr, col + dc
            if 0 <= r < rows and 0 <= c < cols:
                tiles = list(state)
                target = r * cols + c
                tiles[blank], tiles[target] = tiles[target], tiles[blank]
                successor = tuple(tiles)
                if successor not in known:
                    known[successor] = known[state] + 1
                    queue.append(successor)
    return known


class HeuristicTests(unittest.TestCase):
    def test_overlapping_conflicts(self):
        self.assertEqual(linear_conflict_penalty((3, 2, 1, 4, 5, 6, 7, 8, 0), 3, 3), 4)
        self.assertEqual(linear_conflict_penalty((7, 2, 3, 4, 5, 6, 1, 8, 0), 3, 3), 4)
        self.assertEqual(estimate((1, 2, 3, 4, 5, 6, 7, 8, 0), 3, 3), 0)

    def test_admissible_against_all_three_by_three_states(self):
        known = distances(3, 3)
        self.assertEqual(len(known), 181440)
        for tiles, distance in known.items():
            h = estimate(tiles, 3, 3)
            self.assertLessEqual(h, distance, tiles)
            self.assertGreaterEqual(h, manhattan_distance(tiles, 3), tiles)

    def test_incremental_conflicts(self):
        rng = random.Random(42)
        for rows, cols in [(2, 5), (5, 2), (3, 3), (3, 5), (4, 4), (10, 10)]:
            tiles = list(range(rows * cols))
            for _ in range(100):
                rng.shuffle(tiles)
                state = tuple(tiles)
                h = estimate(state, rows, cols)
                blank = state.index(0)
                for _, destination in neighbor_table(rows, cols)[blank]:
                    successor = swap_tiles(state, blank, destination)
                    actual = estimate_after_move(state, successor, blank, destination, cols, h)
                    self.assertEqual(actual, estimate(successor, rows, cols))
                    self.assertLessEqual(abs(h - actual), 1)


class IDAStarTests(unittest.TestCase):
    def assert_solution(self, tiles, rows, cols, moves, distance=None):
        self.assertIsNotNone(moves)
        if distance is not None:
            self.assertEqual(len(moves), distance)
        board = list(tiles)
        for move in moves:
            blank = board.index(0)
            r, c = divmod(blank, cols)
            dr, dc = {'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1)}[move]
            r, c = r + dr, c + dc
            self.assertTrue(0 <= r < rows and 0 <= c < cols)
            target = r * cols + c
            board[blank], board[target] = board[target], board[blank]
        self.assertEqual(board, list(range(1, rows * cols)) + [0])

    def test_exhaustive_small_rectangles(self):
        for rows, cols in ((2, 2), (2, 3), (3, 2)):
            known = distances(rows, cols)
            for tiles in permutations(range(rows * cols)):
                board = to_matrix(tiles, cols)
                moves = IDAStarSolver.solve(board, rows, cols)
                if tiles in known:
                    self.assert_solution(tiles, rows, cols, moves, known[tiles])
                else:
                    self.assertIsNone(moves)
                self.assertEqual(board, to_matrix(tiles, cols))

    def test_three_by_three_optimal_depths(self):
        samples = {}
        for tiles, depth in distances(3, 3).items():
            samples.setdefault(depth, tiles)
        for depth, tiles in samples.items():
            moves = IDAStarSolver.solve(to_matrix(tiles, 3), 3, 3)
            self.assert_solution(tiles, 3, 3, moves, depth)

    def test_medium_boards_against_bfs(self):
        for rows, cols in [(2, 5), (5, 2), (3, 4), (4, 3), (3, 5), (5, 3), (4, 4)]:
            samples = {}
            for tiles, depth in distances(rows, cols, 10).items():
                samples.setdefault(depth, tiles)
            for depth, tiles in samples.items():
                board = to_matrix(tiles, cols)
                moves = IDAStarSolver.solve(board, rows, cols)
                self.assert_solution(tiles, rows, cols, moves, depth)
                result = solve_puzzle(board, rows, cols)
                self.assertIs(result.status, SearchStatus.SOLVED)
                self.assertEqual(result.detail, 'IDA* solution; optimal.')
                self.assert_solution(tiles, rows, cols, result.moves, depth)

    def test_limits(self):
        board = [[0, 1], [3, 2]]
        for limits, message in [({'max_expanded': 1}, 'expansion'),
                                ({'max_enqueued': 1}, 'node visit'),
                                ({'timeout': 1e-12}, 'time')]:
            with self.subTest(limits=limits), self.assertRaisesRegex(SearchLimitExceeded, message):
                IDAStarSolver.solve(board, 2, 2, **limits)
        self.assertEqual(IDAStarSolver.solve([[1, 2], [3, 0]], 2, 2,
                                            max_expanded=1, max_enqueued=1), [])

    def test_invalid_input_and_limits(self):
        with self.assertRaises(ValueError):
            IDAStarSolver.solve([[1, 1], [2, 0]], 2, 2)
        with self.assertRaises(ValueError):
            IDAStarSolver.solve([[1, 2], [3, 0]], 2, 2, timeout=float('nan'))
        with self.assertRaises(ValueError):
            IDAStarSolver.solve(to_matrix(tuple(range(1, 21)) + (0,), 7), 3, 7)

    def test_unsolvable_medium(self):
        board = [[2, 1, 3, 4, 5], [6, 7, 8, 9, 0]]
        with patch('solver.search.ConstructiveSolver.solve', side_effect=AssertionError):
            self.assertIs(solve_puzzle(board, 2, 5).status, SearchStatus.UNSOLVABLE)

    def test_fallback_and_budget(self):
        tiles = (1, 2, 3, 4, 5, 6, 7, 8, 0, 9)
        board = to_matrix(tiles, 5)
        with patch('solver.search.IDAStarSolver.solve',
                   side_effect=SearchLimitExceeded('IDA* expansion limit reached.')) as exact:
            result = solve_puzzle(board, 2, 5, timeout=15)
        self.assertEqual(exact.call_args.kwargs['timeout'], 5.0)
        self.assertIs(result.status, SearchStatus.SOLVED)
        self.assertIn('optimality not guaranteed', result.detail)
        self.assertIn('IDA* stopped', result.detail)
        self.assert_solution(tiles, 2, 5, result.moves)

    def test_real_fallback_on_medium_board(self):
        board = [[1, 7, 2, 9, 13], [12, 10, 6, 0, 8], [11, 4, 3, 5, 14]]
        tiles = tuple(tile for row in board for tile in row)
        result = solve_puzzle(board, 3, 5)
        self.assertIs(result.status, SearchStatus.SOLVED)
        self.assertIn('IDA* stopped', result.detail)
        self.assertIn('optimality not guaranteed', result.detail)
        self.assert_solution(tiles, 3, 5, result.moves)

    def test_large_board_bypasses_exact_search(self):
        board = to_matrix(tuple(range(1, 20)) + (0,), 5)
        with patch('solver.search.IDAStarSolver.solve', side_effect=AssertionError):
            result = solve_puzzle(board, 4, 5)
        self.assertIs(result.status, SearchStatus.SOLVED)
        self.assertIn('optimality not guaranteed', result.detail)
