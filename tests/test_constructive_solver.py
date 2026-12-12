import random
import unittest

from solver.board_validator import BoardValidator
from solver.constructive_solver import ConstructiveSolver
from solver.puzzle_generator import PuzzleGenerator
from solver.puzzle_solver import PuzzleSolver, SearchLimitExceeded


class ConstructiveSolverTests(unittest.TestCase):
    def _assert_solution(self, board, rows, cols):
        original = [row[:] for row in board]
        moves = ConstructiveSolver.solve(board, rows, cols)
        self.assertIsNotNone(moves)
        self.assertEqual(board, original)
        tiles = [tile for row in board for tile in row]
        directions = {'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1)}
        for move in moves:
            blank = tiles.index(0)
            r, c = divmod(blank, cols)
            dr, dc = directions[move]
            nr, nc = r + dr, c + dc
            self.assertTrue(0 <= nr < rows and 0 <= nc < cols)
            destination = nr * cols + nc
            tiles[blank], tiles[destination] = tiles[destination], tiles[blank]
        self.assertEqual(tiles, list(range(1, rows * cols)) + [0])

    def test_random_boards_all_dimensions(self):
        old_state = random.getstate()
        self.addCleanup(random.setstate, old_state)
        random.seed(42)
        for rows in range(2, 11):
            for cols in range(2, 11):
                for sample in range(6):
                    with self.subTest(rows=rows, cols=cols, sample=sample):
                        if sample < 3:
                            board = PuzzleGenerator.generate_solvable_puzzle(rows, cols)
                        else:
                            tiles = list(range(rows * cols))
                            random.shuffle(tiles)
                            board = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
                            if not BoardValidator.is_solvable(board, rows, cols):
                                a, b = tiles.index(1), tiles.index(2)
                                tiles[a], tiles[b] = tiles[b], tiles[a]
                                board = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
                        self._assert_solution(board, rows, cols)

    def test_goal(self):
        self.assertEqual(ConstructiveSolver.solve(PuzzleSolver.create_goal_board(10, 10), 10, 10), [])

    def test_unsolvable(self):
        board = PuzzleSolver.create_goal_board(3, 5)
        board[0][0], board[0][1] = board[0][1], board[0][0]
        self.assertIsNone(ConstructiveSolver.solve(board, 3, 5))

    def test_invalid_board(self):
        with self.assertRaises(ValueError):
            ConstructiveSolver.solve([[1, 1], [2, 0]], 2, 2)

    def test_limits(self):
        board = [[0, 1], [3, 2]]
        for limits in ({'max_expanded': 1}, {'max_enqueued': 1}, {'timeout': 1e-12}):
            with self.subTest(limits=limits), self.assertRaises(SearchLimitExceeded):
                ConstructiveSolver.solve(board, 2, 2, **limits)

    def test_invalid_limits(self):
        for limits in ({'max_expanded': 0}, {'max_enqueued': True}, {'timeout': float('nan')}):
            with self.subTest(limits=limits), self.assertRaises(ValueError):
                ConstructiveSolver.solve([[1, 2], [3, 0]], 2, 2, **limits)
