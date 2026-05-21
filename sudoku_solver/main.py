"""
Main Entry Point
=================
Command-line interface for the AI-based Extended Sudoku Solver.
Supports solving puzzles from examples, files, or interactive input.
"""

import sys
import json
import argparse
from typing import Optional

from .puzzle import SudokuPuzzle
from .solver import SudokuSolver, solve_puzzle
from .constraints import (
    AVAILABLE_CONSTRAINTS,
    ThermometerConstraint,
    get_constraint_info,
)
from .examples import ALL_EXAMPLES


# ─── ANSI Color Codes ────────────────────────────────────────────────

class Colors:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RESET = "\033[0m"


def colored(text: str, color: str) -> str:
    return f"{color}{text}{Colors.RESET}"


# ─── Display Functions ───────────────────────────────────────────────

def print_banner():
    """Print the application banner."""
    banner = f"""
{colored('╔══════════════════════════════════════════════════════╗', Colors.CYAN)}
{colored('║', Colors.CYAN)}  {colored('🧩  AI-Based Extended Sudoku Solver', Colors.BOLD + Colors.GREEN)}              {colored('║', Colors.CYAN)}
{colored('║', Colors.CYAN)}  {colored('Constraint Satisfaction | Search | Inference', Colors.DIM)}      {colored('║', Colors.CYAN)}
{colored('╚══════════════════════════════════════════════════════╝', Colors.CYAN)}
"""
    print(banner)


def print_puzzle_colored(puzzle: SudokuPuzzle, original: Optional[SudokuPuzzle] = None):
    """Print the puzzle with colored output for given vs solved cells."""
    grid = puzzle.to_grid()
    
    print(colored("  ╔═══════╤═══════╤═══════╗", Colors.BLUE))
    for r in range(9):
        if r > 0 and r % 3 == 0:
            print(colored("  ╟───────┼───────┼───────╢", Colors.BLUE))
        
        row_str = colored("  ║", Colors.BLUE)
        for c in range(9):
            if c > 0 and c % 3 == 0:
                row_str += colored("│", Colors.BLUE)
            
            val = grid[r][c]
            if val == 0:
                row_str += colored(" · ", Colors.DIM)
            elif puzzle.given[r][c]:
                row_str += colored(f" {val} ", Colors.BOLD + Colors.YELLOW)
            else:
                row_str += colored(f" {val} ", Colors.GREEN)
        
        row_str += colored("║", Colors.BLUE)
        print(row_str)
    
    print(colored("  ╚═══════╧═══════╧═══════╝", Colors.BLUE))


def print_stats(stats: dict, time_taken: float):
    """Display solving statistics."""
    print(f"\n{colored('📊 Solving Statistics:', Colors.BOLD + Colors.CYAN)}")
    print(colored("  ┌──────────────────────────────────┐", Colors.DIM))
    print(f"  │ {'Time Taken:':<22} {colored(f'{time_taken:.4f}s', Colors.GREEN):>18} │")
    print(f"  │ {'Constraint Propagations:':<22} {colored(str(stats.get('propagations', 0)), Colors.YELLOW):>18} │")
    print(f"  │ {'Inferences Made:':<22} {colored(str(stats.get('inferences', 0)), Colors.YELLOW):>18} │")
    print(f"  │ {'Arc Revisions (AC-3):':<22} {colored(str(stats.get('arc_revisions', 0)), Colors.YELLOW):>18} │")
    print(f"  │ {'Backtracks:':<22} {colored(str(stats.get('backtracks', 0)), Colors.RED if stats.get('backtracks', 0) > 0 else Colors.GREEN):>18} │")
    print(colored("  └──────────────────────────────────┘", Colors.DIM))


def print_constraints_info():
    """Display information about available constraints."""
    print(f"\n{colored('Available Constraint Types:', Colors.BOLD + Colors.CYAN)}")
    print()
    info = get_constraint_info()
    for key, desc in info.items():
        print(f"  {colored(key, Colors.YELLOW):>20}  {desc}")
    print()


def print_examples_list():
    """Display available example puzzles."""
    print(f"\n{colored('Available Example Puzzles:', Colors.BOLD + Colors.CYAN)}")
    print()
    for key, example in ALL_EXAMPLES.items():
        constraints = ", ".join(example["constraints"])
        has_thermo = " + thermometer" if "thermometers" in example else ""
        grid = example["grid"]
        given_count = sum(1 for r in grid for v in r if v != 0)
        print(
            f"  {colored(key, Colors.YELLOW):>20}  "
            f"{example['name']} "
            f"({colored(f'{given_count} givens', Colors.DIM)}, "
            f"constraints: {colored(constraints + has_thermo, Colors.GREEN)})"
        )
    print()


# ─── Solve Functions ──────────────────────────────────────────────────

def solve_example(name: str, verbose: bool = False):
    """Solve a named example puzzle."""
    if name not in ALL_EXAMPLES:
        print(colored(f"  ✗ Unknown example: '{name}'", Colors.RED))
        print_examples_list()
        return
    
    example = ALL_EXAMPLES[name]
    
    print(f"\n{colored('═' * 54, Colors.CYAN)}")
    print(f"  {colored(example['name'], Colors.BOLD + Colors.GREEN)}")
    print(f"  Constraints: {colored(', '.join(example['constraints']), Colors.YELLOW)}")
    if "thermometers" in example:
        print(f"  Thermometers: {colored(str(len(example['thermometers'])), Colors.YELLOW)} defined")
    print(colored('═' * 54, Colors.CYAN))
    
    puzzle = SudokuPuzzle(example["grid"])
    
    print(f"\n{colored('  Input Puzzle:', Colors.BOLD)}")
    print_puzzle_colored(puzzle)
    
    # Set up constraints
    constraints = []
    for cname in example["constraints"]:
        if cname in AVAILABLE_CONSTRAINTS:
            constraints.append(AVAILABLE_CONSTRAINTS[cname]())
    
    thermometers = example.get("thermometers", None)
    if thermometers:
        constraints.append(ThermometerConstraint(thermometers))
    
    # Solve
    solver = SudokuSolver(constraints, verbose=verbose)
    result = solver.solve(puzzle)
    
    if result.success:
        print(f"\n{colored('  ✓ Solution Found!', Colors.BOLD + Colors.GREEN)}")
        print_puzzle_colored(result.puzzle, puzzle)
        print_stats(result.stats, result.time_taken)
    else:
        print(f"\n{colored('  ✗ No solution exists.', Colors.BOLD + Colors.RED)}")
        print_stats(result.stats, result.time_taken)


def solve_from_string(
    puzzle_str: str, constraint_names: list[str], verbose: bool = False
):
    """Solve a puzzle from a string representation."""
    try:
        puzzle = SudokuPuzzle.from_string(puzzle_str)
    except ValueError as e:
        print(colored(f"  ✗ Error parsing puzzle: {e}", Colors.RED))
        return
    
    print(f"\n{colored('  Input Puzzle:', Colors.BOLD)}")
    print_puzzle_colored(puzzle)
    
    result = solve_puzzle(
        puzzle.to_grid(), constraint_names, verbose=verbose
    )
    
    if result.success:
        print(f"\n{colored('  ✓ Solution Found!', Colors.BOLD + Colors.GREEN)}")
        print_puzzle_colored(result.puzzle, puzzle)
        print_stats(result.stats, result.time_taken)
    else:
        print(f"\n{colored('  ✗ No solution exists.', Colors.BOLD + Colors.RED)}")


def solve_interactive():
    """Interactive mode: prompt user for puzzle input."""
    print(f"\n{colored('Interactive Mode', Colors.BOLD + Colors.CYAN)}")
    print(colored("Enter the puzzle row by row (use 0 or . for empty cells):", Colors.DIM))
    print(colored("Example: 530070000", Colors.DIM))
    print()
    
    rows = []
    for i in range(9):
        while True:
            try:
                line = input(f"  Row {i + 1}: ").strip()
                cleaned = ""
                for ch in line:
                    if ch.isdigit():
                        cleaned += ch
                    elif ch == ".":
                        cleaned += "0"
                
                if len(cleaned) != 9:
                    print(colored(f"    Expected 9 digits, got {len(cleaned)}. Try again.", Colors.RED))
                    continue
                
                row = [int(ch) for ch in cleaned]
                rows.append(row)
                break
            except EOFError:
                print(colored("\n  Cancelled.", Colors.YELLOW))
                return
    
    print(f"\n{colored('Select constraints (comma-separated):', Colors.CYAN)}")
    print_constraints_info()
    constraint_input = input("  Constraints [standard]: ").strip()
    
    if not constraint_input:
        constraint_names = ["standard"]
    else:
        constraint_names = [c.strip() for c in constraint_input.split(",")]
    
    puzzle = SudokuPuzzle(rows)
    print(f"\n{colored('  Input Puzzle:', Colors.BOLD)}")
    print_puzzle_colored(puzzle)
    
    result = solve_puzzle(rows, constraint_names, verbose=True)
    
    if result.success:
        print(f"\n{colored('  ✓ Solution Found!', Colors.BOLD + Colors.GREEN)}")
        print_puzzle_colored(result.puzzle)
        print_stats(result.stats, result.time_taken)
    else:
        print(f"\n{colored('  ✗ No solution exists.', Colors.BOLD + Colors.RED)}")


def run_all_examples(verbose: bool = False):
    """Run all example puzzles."""
    print(f"\n{colored('Running all example puzzles...', Colors.BOLD + Colors.CYAN)}\n")
    
    for name in ALL_EXAMPLES:
        solve_example(name, verbose=verbose)
        print()


# ─── Argument Parser ─────────────────────────────────────────────────

def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AI-Based Extended Sudoku Solver",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m sudoku_solver --example easy_standard
  python -m sudoku_solver --example diagonal --verbose
  python -m sudoku_solver --all
  python -m sudoku_solver --puzzle "530070000600195000098000060800060003400803001700020006060000280000419005000080079" 
  python -m sudoku_solver --interactive
  python -m sudoku_solver --list
  python -m sudoku_solver --web
        """,
    )
    
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--example", "-e",
        metavar="NAME",
        help="Solve a named example puzzle",
    )
    group.add_argument(
        "--all", "-a",
        action="store_true",
        help="Solve all example puzzles",
    )
    group.add_argument(
        "--puzzle", "-p",
        metavar="STRING",
        help="Solve a puzzle from an 81-character string (0 or . for empty)",
    )
    group.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Interactive mode: enter puzzle row by row",
    )
    group.add_argument(
        "--list", "-l",
        action="store_true",
        help="List available examples and constraints",
    )
    group.add_argument(
        "--web", "-w",
        action="store_true",
        help="Launch the web-based visual interface",
    )
    
    parser.add_argument(
        "--constraints", "-c",
        metavar="TYPE",
        nargs="+",
        default=["standard"],
        help="Constraint types to apply (default: standard)",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed solving steps",
    )
    
    return parser


# ─── Main ─────────────────────────────────────────────────────────────

def main():
    parser = create_parser()
    args = parser.parse_args()
    
    print_banner()
    
    if args.list:
        print_examples_list()
        print_constraints_info()
    elif args.example:
        solve_example(args.example, verbose=args.verbose)
    elif args.all:
        run_all_examples(verbose=args.verbose)
    elif args.puzzle:
        solve_from_string(args.puzzle, args.constraints, verbose=args.verbose)
    elif args.interactive:
        solve_interactive()
    elif args.web:
        try:
            from .app import create_app
            app = create_app()
            print(colored("  🌐 Starting web interface at http://127.0.0.1:5000", Colors.GREEN))
            print(colored("  Press Ctrl+C to stop.\n", Colors.DIM))
            app.run(debug=True, host="127.0.0.1", port=5000)
        except ImportError:
            print(colored("  ✗ Flask is required for the web interface.", Colors.RED))
            print(colored("  Install it with: pip install flask", Colors.YELLOW))
    else:
        # Default: run the easy standard example
        print(colored("  No arguments provided. Running default demo...\n", Colors.DIM))
        run_all_examples(verbose=False)


if __name__ == "__main__":
    main()
