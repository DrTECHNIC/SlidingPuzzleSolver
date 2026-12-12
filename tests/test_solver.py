from collections import deque
from itertools import permutations
import unittest
from unittest.mock import patch

from solver.board_validator import BoardValidator
from solver.puzzle_solver import PuzzleSolver


class SolverTests(unittest.TestCase):
    @staticmethod
    def _distances(rows, cols):
        goal = tuple(range(1, rows * cols)) + (0,)
        distances = {goal: 0}
        queue = deque([goal])
        while queue:
            board = queue.popleft()
            blank = board.index(0)
            row, col = divmod(blank, cols)
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = row + dr, col + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    neighbor = list(board)
                    target = nr * cols + nc
                    neighbor[blank], neighbor[target] = neighbor[target], neighbor[blank]
                    neighbor = tuple(neighbor)
                    if neighbor not in distances:
                        distances[neighbor] = distances[board] + 1
                        queue.append(neighbor)
        return distances

    @staticmethod
    def _matrix(board, cols):
        return [list(board[i:i + cols]) for i in range(0, len(board), cols)]

    def _assert_solution(self, board, rows, cols, distance):
        matrix = self._matrix(board, cols)
        moves = PuzzleSolver.solve(matrix, rows, cols)
        self.assertIsNotNone(moves)
        self.assertEqual(len(moves), distance)
        self.assertEqual(matrix, self._matrix(board, cols))
        tiles = list(board)
        for move in moves:
            dr, dc = {"up": (-1, 0), "down": (1, 0),
                      "left": (0, -1), "right": (0, 1)}[move]
            blank = tiles.index(0)
            row, col = divmod(blank, cols)
            nr, nc = row + dr, col + dc
            self.assertTrue(0 <= nr < rows and 0 <= nc < cols)
            target = nr * cols + nc
            tiles[blank], tiles[target] = tiles[target], tiles[blank]
        self.assertEqual(tuple(tiles), tuple(range(1, rows * cols)) + (0,))

    def test_all_small_boards(self):
        for rows, cols in ((2, 2), (2, 3), (3, 2)):
            distances = self._distances(rows, cols)
            for board in permutations(range(rows * cols)):
                with self.subTest(rows=rows, cols=cols, board=board):
                    matrix = self._matrix(board, cols)
                    self.assertEqual(BoardValidator.is_solvable(matrix, rows, cols),
                                     board in distances)
                    if board in distances:
                        self._assert_solution(board, rows, cols, distances[board])
                    else:
                        self.assertIsNone(PuzzleSolver.solve(matrix, rows, cols))

    def test_astar_regression(self):
        board = (1, 4, 6, 8, 7, 3, 5, 2, 0)
        self._assert_solution(board, 3, 3, 24)

    def test_three_by_three_distances(self):
        distances = self._distances(3, 3)
        self.assertEqual(len(distances), 181440)
        samples = {}
        for board, distance in distances.items():
            samples.setdefault(distance, board)
        for distance, board in samples.items():
            with self.subTest(distance=distance):
                self._assert_solution(board, 3, 3, distance)

    def test_four_by_four(self):
        goal = tuple(range(1, 16)) + (0,)
        self._assert_solution(goal, 4, 4, 0)
        self._assert_solution(goal[:-2] + (0, 15), 4, 4, 1)
        self._assert_solution(goal[:11] + (0,) + goal[12:15] + (12,), 4, 4, 1)

    def test_unsolvable_skips_search(self):
        boards = [([[1, 2, 3], [4, 5, 6], [8, 7, 0]], 3, 3),
                  ([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12],
                    [13, 15, 14, 0]], 4, 4)]
        with patch.object(PuzzleSolver, "get_neighbors", side_effect=AssertionError):
            for board, rows, cols in boards:
                self.assertIsNone(PuzzleSolver.solve(board, rows, cols))

    def test_invalid_dimensions(self):
        for rows, cols in ((0, 2), (2, -1), (11, 2), (2, 11), (2.0, 2), (True, 2)):
            with self.subTest(rows=rows, cols=cols):
                with self.assertRaises(ValueError):
                    PuzzleSolver.solve([[1, 2], [3, 0]], rows, cols)

    def test_invalid_boards(self):
        for board in ([], None, [[1, 2], [3]], [[1, 1], [3, 0]],
                      [[1, 2], [0, 0]], [[1, 2], [3, 4]], [[True, 2], [3, 0]],
                      [[1.0, 2], [3, 0]], [["1", 2], [3, 0]], [1, 2]):
            with self.subTest(board=board):
                with self.assertRaises(ValueError):
                    PuzzleSolver.solve(board, 2, 2)


if __name__ == "__main__":
    unittest.main()
