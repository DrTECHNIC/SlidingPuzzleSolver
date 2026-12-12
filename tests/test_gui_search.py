import multiprocessing as mp
import time
import tkinter as tk
import unittest
from unittest.mock import patch

from gui.puzzle_gui import PuzzleGUI


class GuiSearchTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        self.root.withdraw()
        self.app = PuzzleGUI(self.root)
        self.app.rows.set("2")
        self.app.cols.set("2")
        self.app._create_puzzle_board()
        self.addCleanup(self._close)

    def _close(self):
        if self.root is not None:
            self.app._close()
            self.root = None

    def _wait_for_result(self):
        deadline = time.monotonic() + 12
        # The application uses after(); update() is only the test event pump.
        while self.app._worker is not None and time.monotonic() < deadline:
            self.root.update()
            time.sleep(0.01)
        self.assertIsNone(self.app._worker, "Search did not finish")
        self.assertIsNone(self.app._poll_id)

    def test_result_and_restart(self):
        self.app._fill_board([[1, 2], [0, 3]])
        self.app._solve_puzzle()
        self.assertEqual(str(self.app.entries[0][0]["state"]), "disabled")
        self.assertEqual(str(self.app._cancel_btn["state"]), "normal")
        worker = self.app._worker
        self.app._solve_puzzle()
        self.assertIs(self.app._worker, worker)
        self._wait_for_result()
        self.assertIn("Solution found in 1 moves", self.app.solution_text.get("1.0", "end"))
        self.assertEqual(str(self.app.entries[0][0]["state"]), "normal")
        self.app._fill_board([[2, 1], [3, 0]])
        self.app._solve_puzzle()
        self._wait_for_result()
        self.assertIn("no solution", self.app.solution_text.get("1.0", "end"))

    def test_limit_and_cancel(self):
        self.app._fill_board([[1, 2], [0, 3]])
        with patch("gui.puzzle_gui.MAX_ENQUEUED_STATES", 1):
            self.app._solve_puzzle()
        self._wait_for_result()
        self.assertIn("Solution not determined", self.app.solution_text.get("1.0", "end"))
        self.app._solve_puzzle()
        self.app._cancel_btn.invoke()
        self.assertIsNone(self.app._worker)
        self.assertIsNone(self.app._poll_id)
        self.assertIn("Search cancelled", self.app.solution_text.get("1.0", "end"))
        self.app._solve_puzzle()
        self._wait_for_result()
        self.assertIn("Solution found", self.app.solution_text.get("1.0", "end"))

    def test_read_only_output(self):
        self.app._fill_board([[1, 2], [0, 3]])
        self.app._solve_puzzle()
        self._wait_for_result()
        widget = self.app.solution_text
        original = widget.get("1.0", "end")
        self.assertIn("Solution found", original)
        self.assertEqual(str(widget["state"]), "disabled")
        widget.insert("end", "unauthorized edit")
        widget.delete("1.0", "end")
        self.assertEqual(widget.get("1.0", "end"), original)
        widget.tag_add("sel", "1.0", "1.end")
        widget.event_generate("<<Copy>>")
        self.assertEqual(self.root.clipboard_get(), "Solution found in 1 moves:")
        self.app._generate_random_puzzle()
        self.assertIn("generated successfully", widget.get("1.0", "end"))
        self.assertEqual(str(widget["state"]), "disabled")

    def test_large_board_uses_constructive_search(self):
        from solver.puzzle_generator import PuzzleGenerator
        self.app.rows.set("10")
        self.app.cols.set("10")
        self.app._create_puzzle_board()
        self.app._fill_board(PuzzleGenerator.generate_solvable_puzzle(10, 10))
        self.app._solve_puzzle()
        self._wait_for_result()
        self.assertIn("optimality not guaranteed", self.app.solution_text.get("1.0", "end"))
        self.assertEqual(str(self.app.solution_text["state"]), "disabled")

    def test_medium_board_uses_exact_search(self):
        self.app.rows.set("2")
        self.app.cols.set("5")
        self.app._create_puzzle_board()
        self.app._fill_board([[1, 2, 3, 4, 5], [6, 7, 8, 0, 9]])
        self.app._solve_puzzle()
        self._wait_for_result()
        self.assertIn("IDA* solution; optimal.", self.app.solution_text.get("1.0", "end"))
        self.assertIn("Solution found in 1 moves", self.app.solution_text.get("1.0", "end"))

    def test_window_close_stops_search(self):
        before = {p.pid for p in mp.active_children()}
        self.app._fill_board([[1, 2], [0, 3]])
        self.app._solve_puzzle()
        self._close()
        self.assertIsNone(self.app._worker)
        self.assertIsNone(self.app._poll_id)
        self.assertLessEqual({p.pid for p in mp.active_children()}, before)


if __name__ == "__main__":
    unittest.main()
