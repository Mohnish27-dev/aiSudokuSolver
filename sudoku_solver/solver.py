"""
Solver Module
=============
Core CSP solver implementing:
1. Constraint Propagation (Elimination, Only-Choice, Naked Pairs/Triples)
2. Arc Consistency (AC-3 algorithm)
3. Backtracking Search with MRV heuristic
4. Forward Checking & Inference

The solver combines these techniques to efficiently solve extended Sudoku puzzles.
"""

import time
from collections import deque
from itertools import combinations
from typing import Optional

from .puzzle import SudokuPuzzle
from .constraints import (
    Constraint,
    StandardConstraint,
    ThermometerConstraint,
)


class SolverResult:
    """Encapsulates the result of a solving attempt."""

    def __init__(
        self,
        success: bool,
        puzzle: Optional[SudokuPuzzle] = None,
        time_taken: float = 0.0,
        stats: Optional[dict] = None,
        steps: Optional[list[dict]] = None,
    ):
        self.success = success
        self.puzzle = puzzle
        self.time_taken = time_taken
        self.stats = stats or {}
        self.steps = steps or []

    def __repr__(self):
        status = "SOLVED" if self.success else "UNSOLVABLE"
        return f"SolverResult({status}, time={self.time_taken:.4f}s)"


class SudokuSolver:
    """
    CSP-based Sudoku solver with support for extended constraints.
    
    The solving process follows this strategy:
    1. Initialize domains from given values
    2. Apply constraint propagation (eliminate + only-choice + naked subsets)
    3. Apply AC-3 for arc consistency
    4. If not solved, use backtracking with MRV heuristic
    5. At each backtrack step, re-apply constraint propagation + AC-3
    
    This approach minimizes the search space through aggressive inference
    before resorting to guessing (backtracking).
    """

    def __init__(self, constraints: list[Constraint], verbose: bool = False):
        """
        Args:
            constraints: List of constraint objects to enforce
            verbose: If True, print solving steps to console
        """
        self.constraints = constraints
        self.verbose = verbose
        self.steps: list[dict] = []
        self._thermometer_constraints: list[ThermometerConstraint] = [
            c for c in constraints if isinstance(c, ThermometerConstraint)
        ]

    def _log(self, message: str, step_type: str = "info", details: dict = None):
        """Log a solving step."""
        step = {"type": step_type, "message": message, "details": details or {}}
        self.steps.append(step)
        if self.verbose:
            print(f"  [{step_type.upper()}] {message}")

    def get_all_peers(self, row: int, col: int) -> set[tuple[int, int]]:
        """Get the union of peers from all constraints for a given cell."""
        all_peers = set()
        for constraint in self.constraints:
            all_peers |= constraint.get_peers(row, col)
        return all_peers

    def get_all_arcs(self) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        """Get all binary constraint arcs from all constraints."""
        all_arcs = []
        seen = set()
        for constraint in self.constraints:
            for arc in constraint.get_all_arcs():
                if arc not in seen:
                    all_arcs.append(arc)
                    seen.add(arc)
                # Add reverse arc
                reverse = (arc[1], arc[0])
                if reverse not in seen:
                    all_arcs.append(reverse)
                    seen.add(reverse)
        return all_arcs

    # ─── Constraint Propagation ───────────────────────────────────────

    def eliminate(self, puzzle: SudokuPuzzle) -> bool:
        """
        Elimination strategy: if a cell is assigned a value,
        remove that value from all peers' domains.
        
        This is the most basic form of constraint propagation.
        Returns False if any domain becomes empty (contradiction detected).
        """
        changed = True
        while changed:
            changed = False
            for r in range(9):
                for c in range(9):
                    val = puzzle.get_value(r, c)
                    if val is None:
                        continue
                    
                    peers = self.get_all_peers(r, c)
                    for pr, pc in peers:
                        if val in puzzle.domains[pr][pc] and len(puzzle.domains[pr][pc]) > 1:
                            puzzle.domains[pr][pc].discard(val)
                            puzzle.stats["propagations"] += 1
                            changed = True
                            
                            if len(puzzle.domains[pr][pc]) == 0:
                                return False
                            
                            if len(puzzle.domains[pr][pc]) == 1:
                                new_val = next(iter(puzzle.domains[pr][pc]))
                                self._log(
                                    f"Elimination: ({pr},{pc}) = {new_val}",
                                    "propagation",
                                    {"row": pr, "col": pc, "value": new_val},
                                )
        return True

    def only_choice(self, puzzle: SudokuPuzzle) -> bool:
        """
        Only-Choice (Hidden Single) strategy:
        If a value can only go in one cell within a constraint group,
        assign it there.
        
        Checks rows, columns, boxes, and any additional constraint groups.
        Returns False if a contradiction is detected.
        """
        changed = True
        while changed:
            changed = False
            
            # Check rows
            for r in range(9):
                for val in range(1, 10):
                    possible_cols = [
                        c for c in range(9) if val in puzzle.domains[r][c]
                    ]
                    if len(possible_cols) == 0:
                        # Value can't be placed in this row
                        # Check if it's already placed
                        if not any(puzzle.get_value(r, c) == val for c in range(9)):
                            return False
                    elif len(possible_cols) == 1:
                        c = possible_cols[0]
                        if len(puzzle.domains[r][c]) > 1:
                            puzzle.domains[r][c] = {val}
                            puzzle.stats["inferences"] += 1
                            changed = True
                            self._log(
                                f"Hidden Single (row {r}): ({r},{c}) = {val}",
                                "inference",
                                {"row": r, "col": c, "value": val},
                            )
            
            # Check columns
            for c in range(9):
                for val in range(1, 10):
                    possible_rows = [
                        r for r in range(9) if val in puzzle.domains[r][c]
                    ]
                    if len(possible_rows) == 0:
                        if not any(puzzle.get_value(r, c) == val for r in range(9)):
                            return False
                    elif len(possible_rows) == 1:
                        r = possible_rows[0]
                        if len(puzzle.domains[r][c]) > 1:
                            puzzle.domains[r][c] = {val}
                            puzzle.stats["inferences"] += 1
                            changed = True
                            self._log(
                                f"Hidden Single (col {c}): ({r},{c}) = {val}",
                                "inference",
                                {"row": r, "col": c, "value": val},
                            )
            
            # Check 3x3 boxes
            for box_r in range(3):
                for box_c in range(3):
                    for val in range(1, 10):
                        possible_cells = []
                        for r in range(box_r * 3, box_r * 3 + 3):
                            for c in range(box_c * 3, box_c * 3 + 3):
                                if val in puzzle.domains[r][c]:
                                    possible_cells.append((r, c))
                        
                        if len(possible_cells) == 0:
                            box_cells = [
                                (r, c)
                                for r in range(box_r * 3, box_r * 3 + 3)
                                for c in range(box_c * 3, box_c * 3 + 3)
                            ]
                            if not any(puzzle.get_value(r, c) == val for r, c in box_cells):
                                return False
                        elif len(possible_cells) == 1:
                            r, c = possible_cells[0]
                            if len(puzzle.domains[r][c]) > 1:
                                puzzle.domains[r][c] = {val}
                                puzzle.stats["inferences"] += 1
                                changed = True
                                self._log(
                                    f"Hidden Single (box {box_r},{box_c}): ({r},{c}) = {val}",
                                    "inference",
                                    {"row": r, "col": c, "value": val},
                                )
        return True

    def naked_subsets(self, puzzle: SudokuPuzzle) -> bool:
        """
        Naked Pairs/Triples inference:
        If N cells in a group share the exact same N candidates,
        remove those candidates from all other cells in the group.
        
        This is a more advanced inference technique that can break
        deadlocks where simple elimination fails.
        
        Returns False if any domain becomes empty.
        """
        changed = True
        any_changed = False
        
        while changed:
            changed = False
            groups = self._get_constraint_groups()
            
            for group in groups:
                # Get cells with 2 or 3 candidates
                candidate_cells = [
                    (r, c) for r, c in group if 2 <= len(puzzle.domains[r][c]) <= 3
                ]
                
                # Check naked pairs (N=2)
                for combo in combinations(candidate_cells, 2):
                    domains_union = set()
                    for r, c in combo:
                        domains_union |= puzzle.domains[r][c]
                    
                    if len(domains_union) == 2:
                        # Found a naked pair
                        for r, c in group:
                            if (r, c) not in combo:
                                before = len(puzzle.domains[r][c])
                                puzzle.domains[r][c] -= domains_union
                                if len(puzzle.domains[r][c]) == 0:
                                    return False
                                if len(puzzle.domains[r][c]) < before:
                                    changed = True
                                    any_changed = True
                                    puzzle.stats["inferences"] += 1
                
                # Check naked triples (N=3)
                for combo in combinations(candidate_cells, 3):
                    domains_union = set()
                    for r, c in combo:
                        domains_union |= puzzle.domains[r][c]
                    
                    if len(domains_union) == 3:
                        for r, c in group:
                            if (r, c) not in combo:
                                before = len(puzzle.domains[r][c])
                                puzzle.domains[r][c] -= domains_union
                                if len(puzzle.domains[r][c]) == 0:
                                    return False
                                if len(puzzle.domains[r][c]) < before:
                                    changed = True
                                    any_changed = True
                                    puzzle.stats["inferences"] += 1
                                    self._log(
                                        f"Naked Triple removed {domains_union} from ({r},{c})",
                                        "inference",
                                    )
        
        return True

    def _get_constraint_groups(self) -> list[list[tuple[int, int]]]:
        """
        Get all constraint groups (rows, columns, boxes, diagonals, etc.)
        for use in group-based inference techniques.
        """
        groups = []
        
        # Rows
        for r in range(9):
            groups.append([(r, c) for c in range(9)])
        
        # Columns
        for c in range(9):
            groups.append([(r, c) for r in range(9)])
        
        # 3x3 Boxes
        for box_r in range(3):
            for box_c in range(3):
                group = []
                for r in range(box_r * 3, box_r * 3 + 3):
                    for c in range(box_c * 3, box_c * 3 + 3):
                        group.append((r, c))
                groups.append(group)
        
        # Add diagonal groups if diagonal constraint is active
        from .constraints import DiagonalConstraint
        for constraint in self.constraints:
            if isinstance(constraint, DiagonalConstraint):
                groups.append([(i, i) for i in range(9)])         # Main diagonal
                groups.append([(i, 8 - i) for i in range(9)])     # Anti-diagonal
                break
        
        return groups

    # ─── Arc Consistency (AC-3) ───────────────────────────────────────

    def ac3(self, puzzle: SudokuPuzzle) -> bool:
        """
        AC-3 (Arc Consistency 3) algorithm.
        
        Maintains arc consistency by iteratively checking and enforcing
        that for every value in a cell's domain, there exists at least
        one consistent value in each peer's domain.
        
        This is a key technique in CSP solving that prunes the search
        space significantly before backtracking.
        
        Returns False if any domain becomes empty (inconsistency detected).
        """
        # Initialize the queue with all arcs
        queue = deque(self.get_all_arcs())
        
        while queue:
            (r1, c1), (r2, c2) = queue.popleft()
            puzzle.stats["arc_revisions"] += 1
            
            if self._revise(puzzle, r1, c1, r2, c2):
                if len(puzzle.domains[r1][c1]) == 0:
                    return False
                
                # Add all arcs to neighbors (except the one we just revised)
                for peer in self.get_all_peers(r1, c1):
                    if peer != (r2, c2):
                        queue.append((peer, (r1, c1)))
        
        return True

    def _revise(
        self, puzzle: SudokuPuzzle, r1: int, c1: int, r2: int, c2: int
    ) -> bool:
        """
        Revise the domain of cell (r1,c1) with respect to cell (r2,c2).
        
        Remove any value from domain(r1,c1) for which there is no
        consistent value in domain(r2,c2).
        
        For standard not-equal constraints: remove value x from domain(r1,c1)
        if domain(r2,c2) == {x} (the only possibility for r2,c2 is x).
        
        Returns True if the domain was revised (reduced).
        """
        revised = False
        
        # For the not-equal constraint between peers:
        # A value x in domain(r1,c1) is inconsistent if
        # the only possible value for (r2,c2) is x
        if len(puzzle.domains[r2][c2]) == 1:
            val = next(iter(puzzle.domains[r2][c2]))
            if val in puzzle.domains[r1][c1] and len(puzzle.domains[r1][c1]) > 1:
                puzzle.domains[r1][c1].discard(val)
                revised = True
        
        return revised

    # ─── Full Constraint Propagation Pipeline ─────────────────────────

    def propagate(self, puzzle: SudokuPuzzle) -> bool:
        """
        Run the full constraint propagation pipeline:
        1. Elimination
        2. Only-Choice (Hidden Singles)
        3. Naked Pairs/Triples
        4. AC-3
        5. Thermometer propagation (if applicable)
        
        Repeats until no more changes are made or a contradiction is found.
        Returns False if the puzzle reaches an inconsistent state.
        """
        prev_state = None
        
        while True:
            # Capture current state
            current_state = str([
                [frozenset(puzzle.domains[r][c]) for c in range(9)]
                for r in range(9)
            ])
            
            if current_state == prev_state:
                break
            prev_state = current_state
            
            # Step 1: Basic elimination
            if not self.eliminate(puzzle):
                return False
            
            # Step 2: Hidden singles
            if not self.only_choice(puzzle):
                return False
            
            # Step 3: Naked subsets
            if not self.naked_subsets(puzzle):
                return False
            
            # Step 4: Arc consistency
            if not self.ac3(puzzle):
                return False
            
            # Step 5: Thermometer constraints
            for thermo in self._thermometer_constraints:
                if not thermo.propagate_thermometers(puzzle.domains):
                    return False
        
        return True

    # ─── Backtracking Search ──────────────────────────────────────────

    def _is_consistent(self, puzzle: SudokuPuzzle, row: int, col: int, val: int) -> bool:
        """
        Check if assigning val to (row, col) is consistent with all constraints.
        """
        for peer_r, peer_c in self.get_all_peers(row, col):
            if puzzle.get_value(peer_r, peer_c) == val:
                return False
        return True

    def backtrack(self, puzzle: SudokuPuzzle, depth: int = 0) -> Optional[SudokuPuzzle]:
        """
        Backtracking search with constraint propagation.
        
        Strategy:
        1. Apply constraint propagation first (pruning)
        2. If solved, return solution
        3. If inconsistent, return None (backtrack)
        4. Select unassigned cell using MRV heuristic
        5. Try each value in the cell's domain
        6. For each value, clone state, assign, propagate, and recurse
        
        The MRV heuristic selects the cell with the fewest remaining
        candidates, which minimizes the branching factor and leads
        to earlier detection of dead ends.
        
        Returns the solved puzzle or None if no solution exists.
        """
        # Apply constraint propagation
        if not self.propagate(puzzle):
            return None
        
        # Check if solved
        if puzzle.is_solved():
            return puzzle
        
        # Check validity
        if not puzzle.is_valid():
            return None
        
        # Select cell with MRV heuristic
        cell = puzzle.get_mrv_cell()
        if cell is None:
            return None
        
        row, col = cell
        values = sorted(puzzle.domains[row][col])
        
        self._log(
            f"Branching at ({row},{col}) with candidates {values} (depth={depth})",
            "backtrack",
            {"row": row, "col": col, "candidates": values, "depth": depth},
        )
        
        # Try each candidate value
        for val in values:
            if not self._is_consistent(puzzle, row, col, val):
                continue
            
            # Clone the puzzle state for this branch
            branch = puzzle.clone()
            branch.domains[row][col] = {val}
            
            self._log(
                f"Trying ({row},{col}) = {val} (depth={depth})",
                "guess",
                {"row": row, "col": col, "value": val, "depth": depth},
            )
            
            # Recurse
            result = self.backtrack(branch, depth + 1)
            
            if result is not None:
                # Copy stats back
                puzzle.stats = result.stats
                return result
            
            # Backtrack
            puzzle.stats["backtracks"] += 1
            self._log(
                f"Backtracking from ({row},{col}) = {val}",
                "backtrack",
                {"row": row, "col": col, "value": val, "depth": depth},
            )
        
        return None

    # ─── Main Solve Method ────────────────────────────────────────────

    def solve(self, puzzle: SudokuPuzzle) -> SolverResult:
        """
        Main entry point for solving a Sudoku puzzle.
        
        Combines constraint propagation and backtracking search
        to find a valid solution satisfying all constraints.
        
        Args:
            puzzle: The puzzle to solve
            
        Returns:
            SolverResult containing the solution (if found) and solving statistics
        """
        self.steps = []
        start_time = time.time()
        
        # Log active constraints
        self._log("Starting solver with constraints:", "info")
        for constraint in self.constraints:
            self._log(f"  • {constraint.get_description()}", "info")
        
        # Log initial state
        empty_count = len(puzzle.get_unassigned_cells())
        self._log(f"Puzzle has {empty_count} empty cells", "info")
        
        # Solve
        working = puzzle.clone()
        result = self.backtrack(working)
        
        elapsed = time.time() - start_time
        
        if result:
            self._log(
                f"Solved in {elapsed:.4f}s | "
                f"Backtracks: {result.stats['backtracks']} | "
                f"Propagations: {result.stats['propagations']} | "
                f"Inferences: {result.stats['inferences']} | "
                f"Arc Revisions: {result.stats['arc_revisions']}",
                "success",
            )
            return SolverResult(
                success=True,
                puzzle=result,
                time_taken=elapsed,
                stats=result.stats,
                steps=self.steps,
            )
        else:
            self._log("No solution exists for this puzzle.", "error")
            return SolverResult(
                success=False,
                time_taken=elapsed,
                stats=working.stats,
                steps=self.steps,
            )


def solve_puzzle(
    grid: list[list[int]],
    constraint_names: list[str] = None,
    thermometers: list[list[tuple[int, int]]] = None,
    verbose: bool = False,
) -> SolverResult:
    """
    Convenience function to solve a puzzle with specified constraints.
    
    Args:
        grid: 9x9 list of integers (0 for empty)
        constraint_names: List of constraint names to apply 
                         (e.g., ["standard", "diagonal", "knight"])
        thermometers: Optional list of thermometer paths
        verbose: If True, print solving steps
        
    Returns:
        SolverResult with the solution and statistics
    """
    from .constraints import AVAILABLE_CONSTRAINTS
    
    if constraint_names is None:
        constraint_names = ["standard"]
    
    constraints = []
    for name in constraint_names:
        if name in AVAILABLE_CONSTRAINTS:
            constraints.append(AVAILABLE_CONSTRAINTS[name]())
        else:
            raise ValueError(f"Unknown constraint: {name}")
    
    if thermometers:
        constraints.append(ThermometerConstraint(thermometers))
    
    puzzle = SudokuPuzzle(grid)
    solver = SudokuSolver(constraints, verbose=verbose)
    return solver.solve(puzzle)
