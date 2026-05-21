"""
CLI API Bridge
==============
Accepts JSON commands on stdin and returns JSON results on stdout.
This allows the Node.js server to call the Python solver as a subprocess.

Commands:
  - {"action": "examples"}              → returns all example puzzles
  - {"action": "constraints"}           → returns constraint descriptions
  - {"action": "solve", "grid": ..., "constraints": [...], ...}  → solve puzzle
"""

import sys
import json

from .puzzle import SudokuPuzzle
from .solver import SudokuSolver
from .constraints import (
    AVAILABLE_CONSTRAINTS,
    ThermometerConstraint,
    get_constraint_info,
)
from .examples import ALL_EXAMPLES


def handle_examples():
    """Return all available example puzzles."""
    result = {}
    for key, example in ALL_EXAMPLES.items():
        result[key] = {
            "name": example["name"],
            "constraints": example["constraints"],
            "grid": example["grid"],
            "thermometers": example.get("thermometers", None),
        }
    return result


def handle_constraints():
    """Return available constraint type descriptions."""
    return get_constraint_info()


def handle_solve(data):
    """Solve a puzzle and return the result."""
    grid = data.get("grid")
    constraint_names = data.get("constraints", ["standard"])
    thermometers = data.get("thermometers", None)

    if not grid or len(grid) != 9:
        return {"error": "Invalid grid"}

    # Build constraints
    constraints = []
    for name in constraint_names:
        if name in AVAILABLE_CONSTRAINTS:
            constraints.append(AVAILABLE_CONSTRAINTS[name]())
        else:
            return {"error": f"Unknown constraint: {name}"}

    if thermometers:
        thermo_paths = [
            [tuple(cell) for cell in path] for path in thermometers
        ]
        constraints.append(ThermometerConstraint(thermo_paths))

    # Solve
    puzzle = SudokuPuzzle(grid)
    solver = SudokuSolver(constraints, verbose=False)
    result = solver.solve(puzzle)

    response = {
        "success": result.success,
        "time_taken": round(result.time_taken, 4),
        "stats": result.stats,
        "steps": result.steps[:200],  # Limit steps for performance
    }

    if result.success:
        response["solution"] = result.puzzle.to_grid()
        response["given"] = [
            [puzzle.given[r][c] for c in range(9)] for r in range(9)
        ]

    return response


def main():
    """Read JSON command from stdin, process, write JSON result to stdout."""
    try:
        raw = sys.stdin.read()
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid JSON: {str(e)}"}))
        sys.exit(1)

    action = data.get("action", "")

    if action == "examples":
        result = handle_examples()
    elif action == "constraints":
        result = handle_constraints()
    elif action == "solve":
        result = handle_solve(data)
    else:
        result = {"error": f"Unknown action: {action}"}

    print(json.dumps(result))


if __name__ == "__main__":
    main()
