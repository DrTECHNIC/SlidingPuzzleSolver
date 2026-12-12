"""
Graphical user interface for the sliding puzzle solver.

Графический интерфейс для решателя головоломки "Пятнашки".
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Optional, Tuple

from solver.puzzle_state import PuzzleState
from solver.puzzle_solver import PuzzleSolver
from solver.board_validator import BoardValidator
from solver.puzzle_generator import PuzzleGenerator
from utils.constants import APP_TITLE, MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT, EMPTY_TILE, DEFAULT_RANDOM_MOVES, MIN_PUZZLE_SIZE, MAX_PUZZLE_SIZE


class PuzzleGUI:
    """
    Graphical user interface for the sliding puzzle solver.

    Графический интерфейс для решателя головоломки "Пятнашки".

    Attributes:
        root: Main application window / Главное окно приложения
        rows, cols: Puzzle dimensions / Размеры головоломки
        show_intermediate: Whether to show intermediate states
                           Показывать ли промежуточные состояния
        entries: Input fields for puzzle configuration
                 Поля ввода для конфигурации головоломки
        solution_text: Widget for displaying solutions
                       Виджет для отображения решений
    """

    def __init__(self, root: tk.Tk) -> None:
        """
        Initialize the GUI application.

        Инициализирует GUI приложение.

        Args:
            root: Main tkinter window / Главное окно tkinter
        """
        self.root = root
        self.root.title(APP_TITLE)
        self.root.minsize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)

        # Application variables / Переменные приложения
        self.rows = tk.StringVar(value="3")
        self.cols = tk.StringVar(value="3")
        self.show_intermediate = tk.BooleanVar(value=True)
        self.entries: List[List[ttk.Entry]] = []
        self.solution_text: Optional[tk.Text] = None

        self._setup_styles()
        self._show_size_selection()

    def _setup_styles(self) -> None:
        """Configure custom styles for the application."""
        """Настраивает пользовательские стили для приложения."""
        style = ttk.Style()
        style.configure('Title.TLabel', font=('Arial', 12, 'bold'))
        style.configure('Solution.TFrame', relief='solid', borderwidth=1)

    def _show_size_selection(self) -> None:
        """Display the puzzle size selection screen."""
        """Отображает экран выбора размера головоломки."""
        self._clear_window()

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Title / Заголовок
        title_label = ttk.Label(main_frame, text=APP_TITLE, style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # Size selection / Выбор размера
        size_frame = ttk.LabelFrame(main_frame, text="Puzzle Dimensions", padding="10")
        size_frame.grid(row=1, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))

        ttk.Label(size_frame, text="Rows (M):").grid(row=0, column=0, padx=5, pady=5)
        rows_spinbox = ttk.Spinbox(
            size_frame, from_=MIN_PUZZLE_SIZE, to=MAX_PUZZLE_SIZE, textvariable=self.rows,
            width=5, justify='center'
        )
        rows_spinbox.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(size_frame, text="Columns (N):").grid(row=0, column=2, padx=5, pady=5)
        cols_spinbox = ttk.Spinbox(
            size_frame, from_=MIN_PUZZLE_SIZE, to=MAX_PUZZLE_SIZE, textvariable=self.cols,
            width=5, justify='center'
        )
        cols_spinbox.grid(row=0, column=3, padx=5, pady=5)

        # Action buttons / Кнопки действий
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)

        create_btn = ttk.Button(
            button_frame, text="Create Puzzle", command=self._create_puzzle_board
        )
        create_btn.grid(row=0, column=0, padx=10)

        # Configure grid weights / Настраиваем веса grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)

    def _get_dimensions(self) -> Tuple[int, int]:
        rows, cols = int(self.rows.get()), int(self.cols.get())
        BoardValidator.validate_dimensions(rows, cols)
        return rows, cols

    def _create_puzzle_board(self) -> None:
        """Create the puzzle board input interface."""
        """Создает интерфейс ввода доски головоломки."""
        try:
            self._get_dimensions()
        except (ValueError, tk.TclError) as e:
            messagebox.showerror("Input Error", f"Invalid puzzle dimensions:\n{e}")
            return

        self._clear_window()

        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Puzzle board frame / Фрейм доски головоломки
        board_frame = ttk.LabelFrame(main_frame, text="Puzzle Configuration", padding="10")
        board_frame.grid(row=0, column=0, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))

        self._create_input_grid(board_frame)

        # Controls frame / Фрейм управления
        controls_frame = ttk.Frame(main_frame)
        controls_frame.grid(row=1, column=0, pady=10, sticky=(tk.W, tk.E))

        self._create_controls(controls_frame)

        # Solution frame / Фрейм решения
        solution_frame = ttk.LabelFrame(main_frame, text="Solution", padding="10")
        solution_frame.grid(
            row=0, column=1, rowspan=2, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S)
        )

        self._create_solution_display(solution_frame)

        self._configure_grid_weights(main_frame, solution_frame)

    def _create_input_grid(self, parent: ttk.Frame) -> None:
        """Create the grid of input fields for puzzle configuration."""
        """Создает сетку полей ввода для конфигурации головоломки."""
        rows, cols = self._get_dimensions()
        self.entries = []

        for i in range(rows):
            row_entries = []
            for j in range(cols):
                entry = ttk.Entry(parent, width=4, justify='center', font=('Arial', 10))
                entry.grid(row=i, column=j, padx=2, pady=2, sticky='nsew')
                row_entries.append(entry)

                # Configure column weights for uniform sizing
                # Настраиваем веса столбцов для равномерного размера
                parent.columnconfigure(j, weight=1)
            self.entries.append(row_entries)
            parent.rowconfigure(i, weight=1)

    def _create_controls(self, parent: ttk.Frame) -> None:
        """Create control buttons and options."""
        """Создает кнопки управления и опции."""
        # Options / Опции
        ttk.Checkbutton(
            parent, text="Show intermediate states", variable=self.show_intermediate
        ).grid(row=0, column=0, columnspan=3, pady=5)

        # Buttons / Кнопки
        solve_btn = ttk.Button(parent, text="Solve Puzzle", command=self._solve_puzzle)
        solve_btn.grid(row=1, column=0, padx=5, pady=5)

        resize_btn = ttk.Button(parent, text="Change Size", command=self._show_size_selection)
        resize_btn.grid(row=1, column=1, padx=5, pady=5)

        clear_btn = ttk.Button(parent, text="Clear Board", command=self._clear_board)
        clear_btn.grid(row=1, column=2, padx=5, pady=5)

        # Add button to generate random puzzle / Добавляем кнопку для генерации случайной головоломки
        generate_btn = ttk.Button(parent, text="Generate Random", command=self._generate_random_puzzle)
        generate_btn.grid(row=2, column=0, columnspan=3, padx=5, pady=5)

    def _create_solution_display(self, parent: ttk.Frame) -> None:
        """Create the solution text display area."""
        """Создает область отображения текста решения."""
        # Text widget with scrollbar / Виджет текста с полосой прокрутки
        text_frame = ttk.Frame(parent)
        text_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.solution_text = tk.Text(
            text_frame, width=45, height=25, wrap=tk.WORD,
            font=('Consolas', 9), bg='#f8f9fa'
        )

        scrollbar = ttk.Scrollbar(
            text_frame, orient="vertical", command=self.solution_text.yview
        )
        self.solution_text.configure(yscrollcommand=scrollbar.set)

        self.solution_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)

    def _configure_grid_weights(self, main_frame: ttk.Frame, solution_frame: ttk.Frame) -> None:
        """Configure grid weights for responsive layout."""
        """Настраивает веса grid для адаптивного макета."""
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=2)  # Solution area gets more space / Область решения получает больше места
        main_frame.rowconfigure(0, weight=1)
        solution_frame.columnconfigure(0, weight=1)
        solution_frame.rowconfigure(0, weight=1)

    def _clear_window(self) -> None:
        """Remove all widgets from the main window."""
        """Удаляет все виджеты из главного окна."""
        for widget in self.root.winfo_children():
            widget.destroy()

    def _clear_board(self) -> None:
        """Clear all input fields in the puzzle board."""
        """Очищает все поля ввода на доске головоломки."""
        rows, cols = self._get_dimensions()
        for i in range(rows):
            for j in range(cols):
                self.entries[i][j].delete(0, tk.END)

    def _generate_random_puzzle(self) -> None:
        """Generate a random solvable puzzle configuration."""
        """Генерирует случайную решаемую конфигурацию головоломки."""
        try:
            rows, cols = self._get_dimensions()

            # Show generating message / Показываем сообщение о генерации
            if self.solution_text:
                self.solution_text.delete(1.0, tk.END)
                self.solution_text.insert(tk.END, "Generating random puzzle...\n")
                self.root.update()

            # Generate random puzzle / Генерируем случайную головоломку
            random_board = PuzzleGenerator.generate_solvable_puzzle(
                rows, cols, DEFAULT_RANDOM_MOVES
            )

            # Fill the board with generated values / Заполняем доску сгенерированными значениями
            self._fill_board(random_board)

            # Show success message / Показываем сообщение об успехе
            if self.solution_text:
                self.solution_text.delete(1.0, tk.END)
                self.solution_text.insert(tk.END, "Random puzzle generated successfully!\n")
                self.solution_text.insert(tk.END, "Click 'Solve Puzzle' to find the solution.\n")

        except Exception as e:
            messagebox.showerror("Generation Error", f"Failed to generate puzzle:\n{e}")

    def _fill_board(self, board: List[List[int]]) -> None:
        """Fill the input fields with the given board."""
        """Заполняет поля ввода данной доской."""
        rows, cols = self._get_dimensions()
        for i in range(rows):
            for j in range(cols):
                self.entries[i][j].delete(0, tk.END)
                self.entries[i][j].insert(0, str(board[i][j]))

    def _solve_puzzle(self) -> None:
        """Solve the puzzle and display the solution."""
        """Решает головоломку и отображает решение."""
        try:
            board = self._read_board()
            BoardValidator.validate_board(board, *self._get_dimensions())
            self._display_solution(board)

        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid puzzle configuration:\n{e}")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred:\n{e}")

    def _read_board(self) -> List[List[int]]:
        """Read the puzzle configuration from input fields."""
        """Читает конфигурацию головоломки из полей ввода."""
        rows, cols = self._get_dimensions()
        board = []
        for i in range(rows):
            row = []
            for j in range(cols):
                value = self.entries[i][j].get().strip()
                row.append(EMPTY_TILE if value == "" else int(value))
            board.append(row)
        return board

    def _display_solution(self, board: List[List[int]]) -> None:
        """Solve and display the puzzle solution."""
        """Решает и отображает решение головоломки."""
        if self.solution_text is None:
            return

        self.solution_text.delete(1.0, tk.END)
        self.solution_text.insert(tk.END, "Initial state:\n")
        self.solution_text.insert(tk.END, self._format_board(board))
        self.solution_text.insert(tk.END, "\nSolving...\n")
        self.root.update()

        # Solve the puzzle / Решаем головоломку
        solution = PuzzleSolver.solve(board, *self._get_dimensions())

        if solution is None:
            self.solution_text.insert(tk.END, "No solution found!\n")
            return

        self._display_solution_steps(board, solution)

    def _display_solution_steps(self, initial_board: List[List[int]],
                               solution: List[str]) -> None:
        """Display the solution steps with optional intermediate states."""
        """Отображает шаги решения с опциональными промежуточными состояниями."""
        self.solution_text.delete(1.0, tk.END)
        self.solution_text.insert(tk.END,
                                f"Solution found in {len(solution)} moves:\n\n")

        current_state = PuzzleState(initial_board)
        step_num = 1

        for move in solution:
            self.solution_text.insert(tk.END, f"{step_num:2d}. Move: {move}\n")

            # Apply the move / Применяем ход
            neighbors = PuzzleSolver.get_neighbors(
                current_state, *self._get_dimensions()
            )
            for neighbor in neighbors:
                if neighbor.move == move:
                    current_state = neighbor
                    break

            # Show intermediate state if requested / Показываем промежуточное состояние если запрошено
            if self.show_intermediate.get():
                self.solution_text.insert(tk.END, "State after move:\n")
                self.solution_text.insert(tk.END, self._format_board(current_state.board))
                self.solution_text.insert(tk.END, "\n")
            else:
                self.solution_text.insert(tk.END, "\n")

            step_num += 1

        # Always show final state / Всегда показываем финальное состояние
        if not self.show_intermediate.get():
            self.solution_text.insert(tk.END, "Final state:\n")
            self.solution_text.insert(tk.END, self._format_board(current_state.board))

    @staticmethod
    def _format_board(board: List[List[int]]) -> str:
        """Format the board for display in the solution text."""
        """Форматирует доску для отображения в тексте решения."""
        return '\n'.join([
            ' '.join(f'{cell:2d}' if cell != EMPTY_TILE else '  ' for cell in row)
            for row in board
        ]) + '\n'
