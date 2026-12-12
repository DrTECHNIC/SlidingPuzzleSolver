"""
Application constants and configuration.

Константы и конфигурация приложения.
"""

# Application settings / Настройки приложения
APP_TITLE = "Sliding Puzzle Solver"
MIN_WINDOW_WIDTH = 600
MIN_WINDOW_HEIGHT = 400

# Puzzle directions / Направления головоломки
DIRECTIONS = {
    'up': (-1, 0),
    'down': (1, 0),
    'left': (0, -1),
    'right': (0, 1)
}

# Validation settings / Настройки валидации
MIN_PUZZLE_SIZE = 2
MAX_PUZZLE_SIZE = 10

# Heuristic settings / Настройки эвристики
EMPTY_TILE = 0  # Value representing empty tile / Значение, представляющее пустую плитку

# Generator settings / Настройки генератора
DEFAULT_RANDOM_MOVES = 100  # Number of random moves for puzzle generation / Количество случайных ходов для генерации головоломки

# Search limits / Ограничения поиска
SEARCH_TIMEOUT_SECONDS = 30.0
MAX_EXPANDED_STATES = 75000
MAX_ENQUEUED_STATES = 100000
SEARCH_POLL_INTERVAL_MS = 50

# Use exact search on small boards / Точный поиск на малых полях
MAX_OPTIMAL_TILES = 9

# Medium boards: try IDA* before constructive search / Точный поиск на средних полях
MAX_IDA_TILES = 16
IDA_TIME_FRACTION = 1 / 3
IDA_MAX_SECONDS = 5.0
