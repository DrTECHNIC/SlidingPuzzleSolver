"""
Puzzle State representation for sliding puzzle.

Представление состояния головоломки "Пятнашки".
"""

from typing import List, Optional


class PuzzleState:
    """
    Represents a state in the sliding puzzle game.

    Представляет состояние в игре "Пятнашки".

    Attributes:
        board (List[List[int]]): Current configuration of the puzzle
                                 Текущая конфигурация головоломки
        parent (PuzzleState): Previous state in the solution path
                              Предыдущее состояние в пути решения
        move (str): Move that led to this state from parent
                    Ход, который привел к этому состоянию из родительского
        depth (int): Number of moves from initial state
                     Количество ходов от начального состояния
    """

    def __init__(self, board: List[List[int]],
                 parent: Optional['PuzzleState'] = None,
                 move: str = "") -> None:
        """
        Initialize puzzle state.

        Инициализирует состояние головоломки.

        Args:
            board: 2D list representing puzzle configuration
                   Двумерный список, представляющий конфигурацию головоломки
            parent: Parent state (None for initial state)
                    Родительское состояние (None для начального состояния)
            move: Move that created this state
                  Ход, который создал это состояние
        """
        self.board = board
        self.parent = parent
        self.move = move
        self.depth = parent.depth + 1 if parent else 0

    def __eq__(self, other: object) -> bool:
        """
        Check equality with another state.

        Проверяет равенство с другим состоянием.

        Args:
            other: Other object to compare with
                   Другой объект для сравнения

        Returns:
            True if boards are equal, False otherwise
            True если доски равны, иначе False
        """
        if not isinstance(other, PuzzleState):
            return NotImplemented
        return self.board == other.board

    def __lt__(self, other: 'PuzzleState') -> bool:
        """
        Less than comparison (required for heapq).

        Сравнение "меньше чем" (требуется для heapq).

        Args:
            other: Other state to compare with
                   Другое состояние для сравнения

        Returns:
            Always returns False since we don't need actual comparison
            Всегда возвращает False, так как нам не нужно реальное сравнение
        """
        return False

    def __hash__(self) -> int:
        """
        Generate hash for the state.

        Генерирует хэш для состояния.

        Returns:
            Hash value based on board string representation
            Хэш-значение на основе строкового представления доски
        """
        return hash(str(self.board))

    def __str__(self) -> str:
        """
        String representation of the puzzle state.

        Строковое представление состояния головоломки.

        Returns:
            Formatted string of the board
            Форматированная строка доски
        """
        return '\n'.join([' '.join(map(str, row)) for row in self.board])
