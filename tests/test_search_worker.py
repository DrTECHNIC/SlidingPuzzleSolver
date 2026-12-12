import multiprocessing as mp
import time
import unittest

from gui.search_worker import SearchWorker
from solver.puzzle_solver import PuzzleSolver, SearchLimitExceeded


class SearchLimitsTests(unittest.TestCase):
    def test_expansion_limit(self):
        with self.assertRaisesRegex(SearchLimitExceeded, "Expansion"):
            PuzzleSolver.solve([[0, 1], [3, 2]], 2, 2, max_expanded=1)

    def test_enqueue_limit(self):
        with self.assertRaisesRegex(SearchLimitExceeded, "Queue"):
            PuzzleSolver.solve([[1, 2], [0, 3]], 2, 2, max_enqueued=1)

    def test_timeout(self):
        with self.assertRaisesRegex(SearchLimitExceeded, "Time"):
            PuzzleSolver.solve([[1, 2], [0, 3]], 2, 2, timeout=1e-12)

    def test_goal_before_expansion_limit(self):
        self.assertEqual(PuzzleSolver.solve([[1, 2], [0, 3]], 2, 2,
                                            max_expanded=1), ["right"])

    def test_invalid_limits(self):
        for limits in ({"timeout": float("nan")}, {"timeout": float("inf")},
                       {"timeout": -1}, {"timeout": True}, {"timeout": "30"},
                       {"max_expanded": 0}, {"max_enqueued": True}):
            with self.subTest(limits=limits), self.assertRaises(ValueError):
                PuzzleSolver.solve([[1, 2], [3, 0]], 2, 2, **limits)


class SearchWorkerTests(unittest.TestCase):
    def _start(self, board, rows=2, cols=2, **limits):
        options = {"timeout": 10, "max_expanded": 10000, "max_enqueued": 20000}
        options.update(limits)
        worker = SearchWorker(board, rows, cols, **options)
        self.addCleanup(worker.close)
        return worker

    def _result(self, worker):
        deadline = time.monotonic() + 12
        while time.monotonic() < deadline:
            response = worker.poll()
            if response is not None:
                return response
            time.sleep(0.01)
        self.fail("Worker did not return a result")

    def test_solved(self):
        worker = self._start([[1, 2], [0, 3]])
        self.assertEqual(self._result(worker), ("solved", ["right"], ""))

    def test_unsolvable(self):
        worker = self._start([[2, 1], [3, 0]])
        self.assertEqual(self._result(worker), ("unsolvable", None, ""))

    def test_limit(self):
        worker = self._start([[1, 2], [0, 3]], max_enqueued=1)
        self.assertEqual(self._result(worker)[0], "limit")

    def test_invalid_input(self):
        worker = self._start([[1, 1], [3, 0]])
        self.assertEqual(self._result(worker)[0], "error")

    def test_parent_timeout(self):
        worker = self._start([[1, 2], [0, 3]], timeout=1e-12)
        self.assertEqual(self._result(worker)[0], "limit")

    def test_cancel_and_cleanup(self):
        before = {p.pid for p in mp.active_children()}
        worker = self._start([[8, 6, 7], [2, 5, 4], [3, 0, 1]], 3, 3)
        worker.close()
        worker.close()
        self.assertLessEqual({p.pid for p in mp.active_children()}, before)
        with self.assertRaises(RuntimeError):
            worker.poll()


if __name__ == "__main__":
    unittest.main()
