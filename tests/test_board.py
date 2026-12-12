import random
import unittest
from dataclasses import FrozenInstanceError
from unittest.mock import patch

from solver.board import (apply_move, flatten, goal_tiles, manhattan_distance,
                          neighbor_table, swap_tiles, tile_distance, to_matrix)
from solver.board_validator import BoardValidator
from solver.puzzle_generator import PuzzleGenerator
from solver.puzzle_solver import PuzzleSolver
from solver.puzzle_state import PuzzleState
from solver.search import solve_puzzle
from solver.search_result import SearchResponse, SearchStatus


class BoardTests(unittest.TestCase):
    def test_matrix_roundtrip(self):
        board = [[1, 2, 3], [4, 0, 5]]
        tiles = flatten(board)
        self.assertEqual(tiles, (1, 2, 3, 4, 0, 5))
        self.assertEqual(to_matrix(tiles, 3), board)
        board[0][0] = 99
        self.assertEqual(tiles[0], 1)

    def test_state_is_immutable(self):
        board = [[1, 2], [0, 3]]
        state = PuzzleState(board)
        states = {state}
        board[0][0] = 99
        state.board[1][0] = 99
        self.assertEqual(state.board, [[1, 2], [0, 3]])
        with self.assertRaises(FrozenInstanceError):
            state.tiles = (1, 2, 3, 0)
        self.assertIn(PuzzleState([[1, 2], [0, 3]]), states)
        self.assertEqual(hash(state), hash(PuzzleState([[True, 2], [0, 3]])))

    def test_state_identity_includes_dimensions(self):
        state = PuzzleState([[1, 2, 3], [4, 5, 0]])
        self.assertNotEqual(state, PuzzleState([[1, 2], [3, 4], [5, 0]]))
        other = PuzzleState(state.board, state, 'left')
        self.assertEqual(state, other)
        self.assertEqual(hash(state), hash(other))
        self.assertEqual(other.depth, 1)
        self.assertIs(other.parent, state)

    def test_neighbors_on_all_supported_dimensions(self):
        for rows in range(2, 11):
            for cols in range(2, 11):
                table = neighbor_table(rows, cols)
                for blank in range(rows * cols):
                    r, c = divmod(blank, cols)
                    expected = []
                    for move, (dr, dc) in [('up', (-1, 0)), ('down', (1, 0)),
                                            ('left', (0, -1)), ('right', (0, 1))]:
                        if 0 <= r + dr < rows and 0 <= c + dc < cols:
                            expected.append((move, (r + dr) * cols + c + dc))
                    self.assertEqual(table[blank], tuple(expected))

    def test_move_does_not_mutate_board(self):
        tiles = (1, 2, 0, 3)
        table = neighbor_table(2, 2)
        moved, blank = apply_move(tiles, 2, 'right', table)
        self.assertEqual(moved, (1, 2, 3, 0))
        self.assertEqual(blank, 3)
        self.assertEqual(tiles, (1, 2, 0, 3))
        with self.assertRaises(ValueError):
            apply_move(tiles, 2, 'left', table)

    def test_incremental_manhattan_distance(self):
        rng = random.Random(42)
        for rows, cols in [(2, 3), (3, 2), (3, 3), (3, 5), (10, 10)]:
            tiles = list(range(rows * cols))
            for _ in range(20):
                rng.shuffle(tiles)
                current = tuple(tiles)
                blank = current.index(0)
                h = manhattan_distance(current, cols)
                for _, dest in neighbor_table(rows, cols)[blank]:
                    tile = current[dest]
                    updated = swap_tiles(current, blank, dest)
                    self.assertEqual(h - tile_distance(tile, dest, cols)
                                     + tile_distance(tile, blank, cols),
                                     manhattan_distance(updated, cols))

    def test_legacy_matrix_interfaces(self):
        state = PuzzleState([[1, 2, 3], [4, 0, 5]])
        self.assertEqual(PuzzleSolver.manhattan_distance(state, 2, 3), 1)
        neighbors = PuzzleSolver.get_neighbors(state, 2, 3)
        self.assertEqual([n.move for n in neighbors], ['up', 'left', 'right'])
        self.assertEqual(neighbors[-1].board, [[1, 2, 3], [4, 5, 0]])
        self.assertIs(neighbors[-1].parent, state)
        self.assertEqual(PuzzleSolver.create_goal_board(2, 3), [[1, 2, 3], [4, 5, 0]])


class GeneratorTests(unittest.TestCase):
    def test_zero_moves_and_validation(self):
        self.assertEqual(flatten(PuzzleGenerator.generate_solvable_puzzle(3, 5, 0)),
                         goal_tiles(3, 5))
        for num_moves in (-1, 1.5, True):
            with self.assertRaises(ValueError):
                PuzzleGenerator.generate_solvable_puzzle(2, 2, num_moves)

    def test_generator_walk_has_no_immediate_reversal(self):
        previous_destination = None
        blank = 14
        choice = random.Random(42).choice

        def choose(options):
            nonlocal previous_destination, blank
            self.assertNotIn(previous_destination, [dest for _, dest in options])
            edge = choice(options)
            previous_destination, blank = blank, edge[1]
            return edge

        with patch('solver.puzzle_generator.random.choice', side_effect=choose) as mocked:
            board = PuzzleGenerator.generate_solvable_puzzle(3, 5, 1000)
        self.assertEqual(mocked.call_count, 1000)
        self.assertEqual(flatten(board).index(0), blank)
        self.assertTrue(BoardValidator.is_solvable(board, 3, 5))


class SearchResponseTests(unittest.TestCase):
    def test_optimal_and_constructive_results(self):
        self.assertEqual(solve_puzzle([[1, 2], [0, 3]], 2, 2),
                         SearchResponse(SearchStatus.SOLVED, ['right']))
        board = PuzzleSolver.create_goal_board(4, 5)
        result = solve_puzzle(board, 4, 5)
        self.assertIs(result.status, SearchStatus.SOLVED)
        self.assertEqual(result.moves, [])
        self.assertIn('optimality not guaranteed', result.detail)

    def test_unsolvable_limit_and_invalid_input(self):
        self.assertIs(solve_puzzle([[2, 1], [3, 0]], 2, 2).status,
                      SearchStatus.UNSOLVABLE)
        result = solve_puzzle([[1, 2], [0, 3]], 2, 2, max_enqueued=1)
        self.assertIs(result.status, SearchStatus.LIMIT)
        self.assertIsNone(result.moves)
        self.assertIn('Queue', result.detail)
        with self.assertRaises(ValueError):
            solve_puzzle([[1, 2], [0, 3]], '2', 2)

    def test_unsolvable_does_not_enter_search(self):
        with patch('solver.puzzle_solver.neighbor_table', side_effect=AssertionError):
            self.assertIsNone(PuzzleSolver.solve([[2, 1], [3, 0]], 2, 2))
