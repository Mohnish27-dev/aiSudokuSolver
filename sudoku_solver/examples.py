"""
Examples Module
===============
Collection of sample Sudoku puzzles with various constraint combinations
for testing and demonstration purposes.
"""


# ─── Standard Sudoku Puzzles ─────────────────────────────────────────

EASY_STANDARD = {
    "name": "Easy Standard Sudoku",
    "constraints": ["standard"],
    "grid": [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ],
}

HARD_STANDARD = {
    "name": "Hard Standard Sudoku",
    "constraints": ["standard"],
    "grid": [
        [0, 0, 0, 0, 0, 0, 0, 1, 2],
        [0, 0, 0, 0, 3, 5, 0, 0, 0],
        [0, 0, 0, 6, 0, 0, 0, 7, 0],
        [7, 0, 0, 0, 0, 0, 3, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 1, 0, 0, 0, 0, 0, 8],
        [0, 4, 0, 0, 0, 1, 0, 0, 0],
        [0, 0, 0, 2, 0, 0, 0, 0, 0],
        [5, 6, 0, 0, 0, 0, 0, 0, 0],
    ],
}

# ─── Diagonal Sudoku ─────────────────────────────────────────────────

DIAGONAL_SUDOKU = {
    "name": "Diagonal Sudoku",
    "constraints": ["standard", "diagonal"],
    "grid": [
        [0, 0, 0, 0, 0, 0, 0, 0, 3],
        [0, 0, 0, 0, 0, 1, 0, 7, 0],
        [0, 0, 6, 0, 3, 0, 5, 0, 0],
        [0, 4, 0, 0, 0, 6, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 8, 0, 0, 0, 1, 0],
        [0, 0, 9, 0, 4, 0, 3, 0, 0],
        [0, 5, 0, 6, 0, 0, 0, 0, 0],
        [2, 0, 0, 0, 0, 0, 0, 0, 0],
    ],
}

# ─── Knight Move (Anti-Knight) Sudoku ─────────────────────────────────
# In Anti-Knight Sudoku, no two identical digits can be a chess knight's
# L-shaped move apart. This dramatically constrains the solution space.

KNIGHT_SUDOKU = {
    "name": "Anti-Knight Sudoku",
    "constraints": ["standard", "knight"],
    "grid": [
        [1, 0, 0, 0, 0, 0, 0, 0, 2],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
    ],
}

# ─── Combined Diagonal + Knight Move ──────────────────────────────────
# The combined constraint creates one of the most restrictive Sudoku
# variants, where very few givens can produce a unique solution.

DIAGONAL_KNIGHT_SUDOKU = {
    "name": "Diagonal + Anti-Knight Sudoku",
    "constraints": ["standard", "diagonal", "knight"],
    "grid": [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 1, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
    ],
}

# ─── King Move (Anti-King) Sudoku ─────────────────────────────────────
# In Anti-King Sudoku, no two identical digits can be diagonally adjacent.

KING_SUDOKU = {
    "name": "Anti-King Sudoku",
    "constraints": ["standard", "king"],
    "grid": [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 3, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 5, 0, 0, 0, 7, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 9, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
    ],
}

# ─── Thermometer Sudoku ───────────────────────────────────────────────

THERMOMETER_SUDOKU = {
    "name": "Thermometer Sudoku",
    "constraints": ["standard"],
    "thermometers": [
        # Thermometer: values must increase along this path
        # Path in row 0, columns 2→3→4  (solution will be 4, 6, 7)
        [(0, 2), (0, 3), (0, 4)],
    ],
    "grid": [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ],
}


# ─── All examples in a dictionary ────────────────────────────────────

ALL_EXAMPLES = {
    "easy_standard": EASY_STANDARD,
    "hard_standard": HARD_STANDARD,
    "diagonal": DIAGONAL_SUDOKU,
    "knight": KNIGHT_SUDOKU,
    "diagonal_knight": DIAGONAL_KNIGHT_SUDOKU,
    "king": KING_SUDOKU,
    "thermometer": THERMOMETER_SUDOKU,
}
