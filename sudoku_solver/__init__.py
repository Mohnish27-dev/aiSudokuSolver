"""
AI-Based Extended Sudoku Solver
================================
A constraint satisfaction problem (CSP) based solver for extended Sudoku puzzles
with support for diagonal, knight-move, king-move, and custom constraints.

Techniques used:
- Constraint Propagation (Elimination + Naked Pairs/Triples)
- Arc Consistency (AC-3)
- Backtracking Search with MRV (Minimum Remaining Values) heuristic
- Forward Checking & Inference
"""

__version__ = "1.0.0"
__author__ = "AI Sudoku Solver"
