"""
Puzzle Module
=============
Represents the Sudoku grid and manages cell domains for CSP solving.
Handles parsing, display, and state management of the puzzle.
"""

import copy
from typing import Optional


class SudokuPuzzle:
    """
    Represents a 9x9 Sudoku puzzle with domain tracking for each cell.
    
    Each cell maintains a set of possible values (its domain).
    A cell is 'solved' when its domain has exactly one value.
    """

    SIZE = 9
    BOX_SIZE = 3
    ALL_VALUES = set(range(1, 10))

    def __init__(self, grid: Optional[list[list[int]]] = None):
        """
        Initialize puzzle from a 9x9 grid.
        0 represents an empty cell.
        
        Args:
            grid: 9x9 list of integers (0 for empty cells)
        """
        # domains[r][c] = set of possible values for cell (r, c)
        self.domains: list[list[set[int]]] = [
            [set(self.ALL_VALUES) for _ in range(self.SIZE)]
            for _ in range(self.SIZE)
        ]
        
        # Track the original given cells
        self.given: list[list[bool]] = [
            [False] * self.SIZE for _ in range(self.SIZE)
        ]
        
        # Solving statistics
        self.stats = {
            "backtracks": 0,
            "propagations": 0,
            "inferences": 0,
            "arc_revisions": 0,
        }
        
        if grid:
            self._initialize_from_grid(grid)

    def _initialize_from_grid(self, grid: list[list[int]]):
        """Set initial values from the provided grid."""
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                val = grid[r][c]
                if val != 0:
                    self.domains[r][c] = {val}
                    self.given[r][c] = True

    def get_value(self, row: int, col: int) -> Optional[int]:
        """Return the assigned value of a cell, or None if unassigned."""
        if len(self.domains[row][col]) == 1:
            return next(iter(self.domains[row][col]))
        return None

    def is_solved(self) -> bool:
        """Check if every cell has exactly one value in its domain."""
        return all(
            len(self.domains[r][c]) == 1
            for r in range(self.SIZE)
            for c in range(self.SIZE)
        )

    def is_valid(self) -> bool:
        """Check if no cell has an empty domain (unsolvable state)."""
        return all(
            len(self.domains[r][c]) > 0
            for r in range(self.SIZE)
            for c in range(self.SIZE)
        )

    def get_unassigned_cells(self) -> list[tuple[int, int]]:
        """Return list of (row, col) for cells with more than one possible value."""
        return [
            (r, c)
            for r in range(self.SIZE)
            for c in range(self.SIZE)
            if len(self.domains[r][c]) > 1
        ]

    def get_mrv_cell(self) -> Optional[tuple[int, int]]:
        """
        Minimum Remaining Values (MRV) heuristic.
        Returns the unassigned cell with the smallest domain.
        This reduces the branching factor in backtracking search.
        """
        unassigned = self.get_unassigned_cells()
        if not unassigned:
            return None
        return min(unassigned, key=lambda cell: len(self.domains[cell[0]][cell[1]]))

    def clone(self) -> "SudokuPuzzle":
        """Create a deep copy of the puzzle state for backtracking."""
        new_puzzle = SudokuPuzzle()
        new_puzzle.domains = copy.deepcopy(self.domains)
        new_puzzle.given = [row[:] for row in self.given]
        new_puzzle.stats = dict(self.stats)
        return new_puzzle

    def to_grid(self) -> list[list[int]]:
        """Convert current state to a 9x9 grid (0 for unsolved cells)."""
        grid = []
        for r in range(self.SIZE):
            row = []
            for c in range(self.SIZE):
                val = self.get_value(r, c)
                row.append(val if val else 0)
            grid.append(row)
        return grid

    def to_string(self) -> str:
        """Pretty-print the puzzle grid."""
        grid = self.to_grid()
        lines = []
        lines.append("╔═══════╤═══════╤═══════╗")
        for r in range(self.SIZE):
            if r > 0 and r % 3 == 0:
                lines.append("╟───────┼───────┼───────╢")
            row_str = "║"
            for c in range(self.SIZE):
                if c > 0 and c % 3 == 0:
                    row_str += "│"
                val = grid[r][c]
                if val == 0:
                    row_str += " · "
                elif self.given[r][c]:
                    row_str += f" {val} "
                else:
                    row_str += f" {val} "
                if c % 3 == 2:
                    row_str += ""
            row_str += "║"
            lines.append(row_str)
        lines.append("╚═══════╧═══════╧═══════╝")
        return "\n".join(lines)

    @staticmethod
    def from_string(puzzle_str: str) -> "SudokuPuzzle":
        """
        Parse a puzzle from a string representation.
        Accepts formats:
        - 81-character string (0 or . for empty)
        - Multi-line grid with spaces
        """
        # Remove whitespace and non-digit characters (except dots)
        cleaned = ""
        for ch in puzzle_str:
            if ch.isdigit():
                cleaned += ch
            elif ch == ".":
                cleaned += "0"

        if len(cleaned) == 81:
            grid = []
            for i in range(9):
                row = [int(cleaned[i * 9 + j]) for j in range(9)]
                grid.append(row)
            return SudokuPuzzle(grid)
        
        raise ValueError(
            f"Invalid puzzle string: expected 81 digits, got {len(cleaned)}"
        )

    def __str__(self):
        return self.to_string()

    def __repr__(self):
        return f"SudokuPuzzle(solved={self.is_solved()}, empty={len(self.get_unassigned_cells())})"
