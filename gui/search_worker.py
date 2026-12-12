"""Run puzzle search outside the Tkinter event loop."""

import multiprocessing as mp
from multiprocessing.connection import Connection
from time import monotonic
from typing import List, Optional, Tuple

from solver.puzzle_solver import PuzzleSolver, SearchLimitExceeded
from solver.constructive_solver import ConstructiveSolver
from utils.constants import SEARCH_TIMEOUT_SECONDS, MAX_OPTIMAL_TILES

SearchResponse = Tuple[str, Optional[List[str]], str]


def _search(sender: Connection, board: List[List[int]], rows: int, cols: int,
            timeout: float, max_expanded: int, max_enqueued: int) -> None:
    try:
        try:
            constructive = rows * cols > MAX_OPTIMAL_TILES
            solver = ConstructiveSolver if constructive else PuzzleSolver
            moves = solver.solve(board, rows, cols, timeout=timeout,
                                 max_expanded=max_expanded, max_enqueued=max_enqueued)
            detail = "Constructive solution; optimality not guaranteed." if constructive else ""
            response = ("unsolvable", None, "") if moves is None else ("solved", moves, detail)
        except SearchLimitExceeded as exc:
            response = ("limit", None, str(exc))
        except Exception as exc:
            response = ("error", None, f"{type(exc).__name__}: {exc}")
        sender.send(response)
    finally:
        sender.close()


class SearchWorker:
    """Own one spawned search process and its result pipe."""

    def __init__(self, board: List[List[int]], rows: int, cols: int, *,
                 timeout: float = SEARCH_TIMEOUT_SECONDS,
                 max_expanded: int, max_enqueued: int) -> None:
        context = mp.get_context("spawn")
        self._receiver, sender = context.Pipe(duplex=False)
        self._process = context.Process(target=_search,
                                        args=(sender, board, rows, cols, timeout,
                                              max_expanded, max_enqueued), daemon=True)
        self._started_at = monotonic()
        self._timeout = timeout
        self._closed = False
        try:
            self._process.start()
        except (OSError, RuntimeError, ValueError):
            self._receiver.close()
            self._process.close()
            raise
        finally:
            sender.close()

    @property
    def elapsed(self) -> float:
        return monotonic() - self._started_at

    def poll(self) -> Optional[SearchResponse]:
        """Return a terminal response, or None while the process is running."""
        if self._closed:
            raise RuntimeError("Search worker is closed")
        try:
            if self._receiver.poll():
                return self._receiver.recv()
        except (EOFError, OSError):
            return ("error", None, "Search process ended without a result.")
        if self.elapsed >= self._timeout:
            return ("limit", None, "Search time limit reached.")
        if not self._process.is_alive():
            # Recheck the pipe after exit: a response may have arrived since poll().
            try:
                if self._receiver.poll():
                    return self._receiver.recv()
            except (EOFError, OSError):
                pass
            return ("error", None, "Search process ended without a result.")
        return None

    def close(self) -> None:
        """Stop and reap the process, releasing both process and pipe handles."""
        if self._closed:
            return
        if self._process.is_alive():
            self._process.terminate()
        self._process.join(timeout=0.25)
        if self._process.is_alive():
            self._process.kill()
            self._process.join()
        self._receiver.close()
        self._process.close()
        self._closed = True
