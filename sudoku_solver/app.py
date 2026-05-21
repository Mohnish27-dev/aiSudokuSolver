"""
Flask Web Application
=====================
Provides a beautiful web-based interface for the Sudoku solver.
"""

import json
from flask import Flask, render_template, request, jsonify

from .puzzle import SudokuPuzzle
from .solver import SudokuSolver
from .constraints import (
    AVAILABLE_CONSTRAINTS,
    ThermometerConstraint,
    get_constraint_info,
)
from .examples import ALL_EXAMPLES


def create_app():
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/api/examples", methods=["GET"])
    def get_examples():
        """Return all available example puzzles."""
        result = {}
        for key, example in ALL_EXAMPLES.items():
            result[key] = {
                "name": example["name"],
                "constraints": example["constraints"],
                "grid": example["grid"],
                "thermometers": example.get("thermometers", None),
            }
        return jsonify(result)

    @app.route("/api/constraints", methods=["GET"])
    def get_constraints():
        """Return available constraint types."""
        return jsonify(get_constraint_info())

    @app.route("/api/solve", methods=["POST"])
    def solve():
        """Solve a puzzle and return the result."""
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        grid = data.get("grid")
        constraint_names = data.get("constraints", ["standard"])
        thermometers = data.get("thermometers", None)
        
        if not grid or len(grid) != 9:
            return jsonify({"error": "Invalid grid"}), 400
        
        # Build constraints
        constraints = []
        for name in constraint_names:
            if name in AVAILABLE_CONSTRAINTS:
                constraints.append(AVAILABLE_CONSTRAINTS[name]())
            else:
                return jsonify({"error": f"Unknown constraint: {name}"}), 400
        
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
        
        return jsonify(response)

    return app
