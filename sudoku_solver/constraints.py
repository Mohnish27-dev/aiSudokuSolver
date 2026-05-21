"""
Constraints Module
==================
Defines various constraint types for extended Sudoku puzzles.

Each constraint defines which cells are peers (cannot share the same value)
and provides methods for constraint checking and arc generation.

Supported constraints:
- Standard (row, column, 3x3 box)
- Diagonal (main diagonals)
- Knight Move (chess knight's L-shape)
- King Move (chess king's adjacent cells)
- Thermometer (values increase along thermometer path)
"""

from abc import ABC, abstractmethod
from typing import Optional


class Constraint(ABC):
    """Abstract base class for all Sudoku constraints."""

    @abstractmethod
    def get_name(self) -> str:
        """Return a human-readable name for this constraint."""
        pass

    @abstractmethod
    def get_peers(self, row: int, col: int) -> set[tuple[int, int]]:
        """
        Return the set of cells that are peers of (row, col) under this constraint.
        A peer is a cell that cannot have the same value as the given cell.
        """
        pass

    @abstractmethod
    def get_all_arcs(self) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        """
        Return all binary constraint arcs for AC-3.
        Each arc is ((r1, c1), (r2, c2)) meaning cell1 and cell2 are constrained.
        """
        pass

    def get_description(self) -> str:
        """Return a description of the constraint for documentation."""
        return self.get_name()


class StandardConstraint(Constraint):
    """
    Standard Sudoku constraints:
    - Each row must contain digits 1-9 exactly once
    - Each column must contain digits 1-9 exactly once
    - Each 3x3 box must contain digits 1-9 exactly once
    """

    def __init__(self):
        self._peer_cache: dict[tuple[int, int], set[tuple[int, int]]] = {}
        self._arcs: Optional[list[tuple[tuple[int, int], tuple[int, int]]]] = None

    def get_name(self) -> str:
        return "Standard (Row/Column/Box)"

    def get_peers(self, row: int, col: int) -> set[tuple[int, int]]:
        if (row, col) in self._peer_cache:
            return self._peer_cache[(row, col)]

        peers = set()

        # Row peers
        for c in range(9):
            if c != col:
                peers.add((row, c))

        # Column peers
        for r in range(9):
            if r != row:
                peers.add((r, col))

        # Box peers
        box_r, box_c = 3 * (row // 3), 3 * (col // 3)
        for r in range(box_r, box_r + 3):
            for c in range(box_c, box_c + 3):
                if (r, c) != (row, col):
                    peers.add((r, c))

        self._peer_cache[(row, col)] = peers
        return peers

    def get_all_arcs(self) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        if self._arcs is not None:
            return self._arcs

        arcs = []
        seen = set()
        for r in range(9):
            for c in range(9):
                for peer in self.get_peers(r, c):
                    arc = ((r, c), peer)
                    reverse = (peer, (r, c))
                    if reverse not in seen:
                        arcs.append(arc)
                        seen.add(arc)
        self._arcs = arcs
        return arcs

    def get_description(self) -> str:
        return (
            "Standard Sudoku: each row, column, and 3×3 box "
            "must contain digits 1-9 exactly once."
        )


class DiagonalConstraint(Constraint):
    """
    Diagonal Sudoku constraint:
    Both main diagonals must also contain digits 1-9 exactly once.
    This adds 2 additional groups of 9 cells each.
    """

    def __init__(self):
        self._peer_cache: dict[tuple[int, int], set[tuple[int, int]]] = {}

    def get_name(self) -> str:
        return "Diagonal"

    def _is_on_main_diagonal(self, row: int, col: int) -> bool:
        return row == col

    def _is_on_anti_diagonal(self, row: int, col: int) -> bool:
        return row + col == 8

    def get_peers(self, row: int, col: int) -> set[tuple[int, int]]:
        if (row, col) in self._peer_cache:
            return self._peer_cache[(row, col)]

        peers = set()

        # Main diagonal peers (top-left to bottom-right)
        if self._is_on_main_diagonal(row, col):
            for i in range(9):
                if i != row:
                    peers.add((i, i))

        # Anti-diagonal peers (top-right to bottom-left)
        if self._is_on_anti_diagonal(row, col):
            for i in range(9):
                if i != row:
                    peers.add((i, 8 - i))

        self._peer_cache[(row, col)] = peers
        return peers

    def get_all_arcs(self) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        arcs = []
        seen = set()

        # Main diagonal arcs
        for i in range(9):
            for j in range(i + 1, 9):
                arcs.append(((i, i), (j, j)))
                seen.add(((i, i), (j, j)))

        # Anti-diagonal arcs
        for i in range(9):
            for j in range(i + 1, 9):
                arc = ((i, 8 - i), (j, 8 - j))
                if arc not in seen:
                    arcs.append(arc)
                    seen.add(arc)

        return arcs

    def get_description(self) -> str:
        return (
            "Diagonal Sudoku: both main diagonals (↘ and ↙) "
            "must also contain digits 1-9 exactly once."
        )


class KnightMoveConstraint(Constraint):
    """
    Knight Move constraint (Anti-Knight Sudoku):
    No two cells that are a chess knight's move apart can contain the same digit.
    A knight moves in an L-shape: 2 squares in one direction + 1 square perpendicular.
    
    This dramatically reduces the solution space and creates intricate logical chains.
    """

    KNIGHT_OFFSETS = [
        (-2, -1), (-2, 1), (-1, -2), (-1, 2),
        (1, -2), (1, 2), (2, -1), (2, 1),
    ]

    def __init__(self):
        self._peer_cache: dict[tuple[int, int], set[tuple[int, int]]] = {}

    def get_name(self) -> str:
        return "Knight Move (Anti-Knight)"

    def get_peers(self, row: int, col: int) -> set[tuple[int, int]]:
        if (row, col) in self._peer_cache:
            return self._peer_cache[(row, col)]

        peers = set()
        for dr, dc in self.KNIGHT_OFFSETS:
            nr, nc = row + dr, col + dc
            if 0 <= nr < 9 and 0 <= nc < 9:
                peers.add((nr, nc))

        self._peer_cache[(row, col)] = peers
        return peers

    def get_all_arcs(self) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        arcs = []
        seen = set()
        for r in range(9):
            for c in range(9):
                for peer in self.get_peers(r, c):
                    arc = ((r, c), peer)
                    reverse = (peer, (r, c))
                    if reverse not in seen:
                        arcs.append(arc)
                        seen.add(arc)
        return arcs

    def get_description(self) -> str:
        return (
            "Anti-Knight: no two cells a chess knight's move apart "
            "(L-shape: 2+1 squares) can contain the same digit."
        )


class KingMoveConstraint(Constraint):
    """
    King Move constraint (Anti-King Sudoku):
    No two diagonally adjacent cells can contain the same digit.
    This is in addition to row/column adjacency (handled by standard constraints).
    
    The king in chess can move one square in any direction, including diagonals.
    """

    KING_DIAGONAL_OFFSETS = [
        (-1, -1), (-1, 1), (1, -1), (1, 1),
    ]

    def __init__(self):
        self._peer_cache: dict[tuple[int, int], set[tuple[int, int]]] = {}

    def get_name(self) -> str:
        return "King Move (Anti-King)"

    def get_peers(self, row: int, col: int) -> set[tuple[int, int]]:
        if (row, col) in self._peer_cache:
            return self._peer_cache[(row, col)]

        peers = set()
        # Only diagonal adjacency (orthogonal is covered by standard)
        for dr, dc in self.KING_DIAGONAL_OFFSETS:
            nr, nc = row + dr, col + dc
            if 0 <= nr < 9 and 0 <= nc < 9:
                peers.add((nr, nc))

        self._peer_cache[(row, col)] = peers
        return peers

    def get_all_arcs(self) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        arcs = []
        seen = set()
        for r in range(9):
            for c in range(9):
                for peer in self.get_peers(r, c):
                    arc = ((r, c), peer)
                    reverse = (peer, (r, c))
                    if reverse not in seen:
                        arcs.append(arc)
                        seen.add(arc)
        return arcs

    def get_description(self) -> str:
        return (
            "Anti-King: no two diagonally adjacent cells "
            "can contain the same digit."
        )


class ThermometerConstraint(Constraint):
    """
    Thermometer constraint:
    Values along a thermometer path must strictly increase from bulb to tip.
    Each thermometer is defined as an ordered list of cells.
    
    This is a more complex constraint that goes beyond simple peer relationships,
    as it enforces ordering rather than inequality.
    """

    def __init__(self, thermometers: list[list[tuple[int, int]]]):
        """
        Args:
            thermometers: List of thermometer paths, each a list of (row, col) tuples
                         ordered from bulb (lowest value) to tip (highest value).
        """
        self.thermometers = thermometers
        self._peer_cache: dict[tuple[int, int], set[tuple[int, int]]] = {}

    def get_name(self) -> str:
        return "Thermometer"

    def get_peers(self, row: int, col: int) -> set[tuple[int, int]]:
        """
        For thermometers, peers are other cells on the same thermometer.
        Note: The actual constraint is ordering, not just inequality,
        but peer relationships help with basic propagation.
        """
        if (row, col) in self._peer_cache:
            return self._peer_cache[(row, col)]

        peers = set()
        for thermo in self.thermometers:
            if (row, col) in thermo:
                for cell in thermo:
                    if cell != (row, col):
                        peers.add(cell)

        self._peer_cache[(row, col)] = peers
        return peers

    def get_all_arcs(self) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        arcs = []
        for thermo in self.thermometers:
            for i in range(len(thermo)):
                for j in range(i + 1, len(thermo)):
                    arcs.append((thermo[i], thermo[j]))
        return arcs

    def propagate_thermometers(self, domains: list[list[set[int]]]) -> bool:
        """
        Special propagation for thermometer constraints.
        
        For a thermometer of length n starting from position i:
        - Cell at position i must be at least (1 + i) from the bulb
        - Cell at position i must be at most (9 - (n - 1 - i)) from the tip
        
        Returns False if any domain becomes empty.
        """
        changed = True
        while changed:
            changed = False
            for thermo in self.thermometers:
                n = len(thermo)
                
                # Forward pass: enforce minimum values
                for i in range(n):
                    r, c = thermo[i]
                    if i == 0:
                        min_val = 1
                    else:
                        prev_r, prev_c = thermo[i - 1]
                        prev_min = min(domains[prev_r][prev_c])
                        min_val = prev_min + 1
                    
                    new_domain = {v for v in domains[r][c] if v >= min_val}
                    if new_domain != domains[r][c]:
                        if not new_domain:
                            return False
                        domains[r][c] = new_domain
                        changed = True
                
                # Backward pass: enforce maximum values
                for i in range(n - 1, -1, -1):
                    r, c = thermo[i]
                    if i == n - 1:
                        max_val = 9
                    else:
                        next_r, next_c = thermo[i + 1]
                        next_max = max(domains[next_r][next_c])
                        max_val = next_max - 1
                    
                    new_domain = {v for v in domains[r][c] if v <= max_val}
                    if new_domain != domains[r][c]:
                        if not new_domain:
                            return False
                        domains[r][c] = new_domain
                        changed = True

        return True

    def get_description(self) -> str:
        return (
            f"Thermometer: values must strictly increase along "
            f"{len(self.thermometers)} thermometer path(s) from bulb to tip."
        )


# ─── Constraint Registry ─────────────────────────────────────────────

AVAILABLE_CONSTRAINTS = {
    "standard": StandardConstraint,
    "diagonal": DiagonalConstraint,
    "knight": KnightMoveConstraint,
    "king": KingMoveConstraint,
}


def get_constraint_info() -> dict[str, str]:
    """Return descriptions of all available constraints."""
    info = {}
    for key, cls in AVAILABLE_CONSTRAINTS.items():
        instance = cls()
        info[key] = instance.get_description()
    info["thermometer"] = (
        "Thermometer: values must strictly increase "
        "along defined thermometer paths from bulb to tip."
    )
    return info
