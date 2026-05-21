# 🧩 AI-Based Extended Sudoku Solver

An intelligent Sudoku solver that goes beyond traditional 9×9 puzzles by supporting **extended constraint variants** — including diagonal, knight-move, king-move, and thermometer rules. Built with a **Python CSP engine** and a **Node.js/Express web interface**, the solver combines constraint propagation, arc consistency, inference, and backtracking search to solve even the most restrictive puzzle variants.

![Web UI](screenshots/web_ui.png)

---

## ✨ Features

- **Standard Sudoku** — Classic row, column, and 3×3 box constraints
- **Diagonal Sudoku** — Both main diagonals must also contain 1–9 exactly once
- **Anti-Knight Sudoku** — No two identical digits a chess knight's L-move apart
- **Anti-King Sudoku** — No two identical digits diagonally adjacent
- **Thermometer Sudoku** — Values must strictly increase along defined paths
- **Combinable Constraints** — Mix and match any set of constraints together
- **Interactive Web UI** — Beautiful dark-themed interface with live solve animations
- **CLI Mode** — Full-featured command-line interface with colored output
- **7 Built-in Example Puzzles** — Covering all constraint types

---

## 🧠 AI Techniques Used

| Technique | Description |
|-----------|-------------|
| **Constraint Propagation** | Eliminates impossible values from cell domains when a peer is assigned |
| **Hidden Singles** | If a value can only go in one cell within a row/col/box, assign it |
| **Naked Pairs/Triples** | If N cells share exactly N candidates, remove those from other cells in the group |
| **AC-3 (Arc Consistency)** | Iteratively enforces arc consistency across all constraint pairs |
| **Backtracking Search** | Depth-first search with cloning and undo for exploring the state space |
| **MRV Heuristic** | Always branches on the cell with the fewest remaining candidates (Minimum Remaining Values) |
| **Forward Checking** | After each assignment, immediately propagates to detect dead ends early |

### Solving Pipeline

```
Input Puzzle
    │
    ▼
┌─────────────────────────┐
│  Constraint Propagation │  ◄── Elimination + Hidden Singles
│  (Reduce domains)       │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Naked Pairs/Triples    │  ◄── Advanced Inference
│  (Subset elimination)   │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  AC-3 Arc Consistency   │  ◄── Prune arcs across all constraints
│  (Global consistency)   │
└──────────┬──────────────┘
           │
           ▼
     ┌─────┴─────┐
     │  Solved?   │──── Yes ──► Output Solution
     └─────┬──────┘
           │ No
           ▼
┌─────────────────────────┐
│  Backtracking + MRV     │  ◄── Pick most constrained cell
│  (Search with pruning)  │      Try each candidate value
│                         │      Clone → Assign → Propagate → Recurse
└─────────────────────────┘
```

---

## 📁 Project Structure

```
ai/
├── server.js                       # Node.js/Express backend server
├── package.json                    # Node.js dependencies
├── requirements.txt                # Python dependencies (Flask — optional)
├── README.md
├── screenshots/
│   └── web_ui.png                  # Web UI screenshot
│
└── sudoku_solver/                  # Python CSP solver package
    ├── __init__.py                 # Package metadata
    ├── __main__.py                 # Allows `python3 -m sudoku_solver`
    ├── main.py                     # CLI entry point with colored output
    ├── solver.py                   # Core CSP engine (propagation, AC-3, backtracking)
    ├── constraints.py              # All constraint types (standard, diagonal, knight, king, thermometer)
    ├── puzzle.py                   # Puzzle state, domain tracking, MRV heuristic
    ├── examples.py                 # 7 built-in example puzzles
    ├── cli_api.py                  # JSON stdin/stdout bridge for Node.js
    ├── app.py                      # Flask backend (legacy — replaced by server.js)
    ├── templates/
    │   └── index.html              # Web UI page
    └── static/
        ├── style.css               # Premium dark theme with glassmorphism
        └── script.js               # Frontend interaction & solve animation
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.9+** — for the CSP solver engine
- **Node.js 18+** — for the web server

### Installation

```bash
# Clone / navigate to the project
cd ai

# Install Node.js dependencies
npm install
```

### Running the Web Interface

```bash
node server.js
```

Open **http://127.0.0.1:5000** in your browser.

> **Note:** If `node` is not on your PATH, use the full path:
> ```bash
> /opt/homebrew/bin/node server.js
> ```

### Running the CLI

```bash
# Run all 7 example puzzles
python3 -m sudoku_solver --all

# Solve a specific example
python3 -m sudoku_solver --example diagonal

# Solve from an 81-character string (0 or . for empty cells)
python3 -m sudoku_solver --puzzle "530070000600195000098000060800060003400803001700020006060000280000419005000080079"

# Solve with specific constraints
python3 -m sudoku_solver --puzzle "100000002000000000..." --constraints standard knight

# Interactive mode (enter row by row)
python3 -m sudoku_solver --interactive

# List all available examples and constraints
python3 -m sudoku_solver --list
```

---

## 🎮 How to Use the Web UI

1. **Load an Example** — Select a puzzle from the dropdown menu
2. **Toggle Constraints** — Enable/disable Diagonal, Knight Move, or King Move
3. **Edit the Grid** — Click any cell and type a digit (1–9), or use the digit pad below
4. **Solve** — Click the **Solve Puzzle** button (or press `Ctrl+Enter`)
5. **View Results** — See the solution with animated cell fills, statistics, and a detailed solve log

### Keyboard Controls

| Key | Action |
|-----|--------|
| `1`–`9` | Enter digit in selected cell |
| `Backspace` / `Delete` | Clear selected cell |
| `Arrow Keys` | Navigate between cells |
| `Ctrl+Enter` | Solve the puzzle |

---

## 🔧 Constraint Types Explained

### Standard (always active)
Each row, column, and 3×3 box must contain digits 1–9 exactly once.

### Diagonal
Both main diagonals (↘ top-left to bottom-right, ↙ top-right to bottom-left) must also contain digits 1–9 exactly once. Adds 2 extra groups of 9 cells.

### Knight Move (Anti-Knight)
No two cells that are a chess knight's **L-shaped move** apart (2 squares + 1 square) can contain the same digit. Each cell gains up to 8 additional peers.

### King Move (Anti-King)
No two **diagonally adjacent** cells can contain the same digit. This prevents identical digits from touching at corners.

### Thermometer
Values along a defined path must **strictly increase** from the bulb (start) to the tip (end). This constrains the possible range for each cell on the path.

---

## 📊 Performance Results

Tested on all 7 built-in examples:

| Puzzle | Constraints | Empty Cells | Time | Propagations | Inferences | Arc Revisions | Backtracks |
|--------|------------|------------|------|-------------|------------|---------------|------------|
| Easy Standard | Standard | 51 | 0.004s | 408 | 0 | 3,240 | **0** |
| Hard Standard | Standard | 64 | 0.065s | 419 | 33 | 94,378 | **0** |
| Diagonal | Standard + Diagonal | 60 | 0.033s | 408 | 25 | 54,404 | **0** |
| Anti-Knight | Standard + Knight | 79 | 0.138s | 463 | 44 | 118,252 | 4 |
| Diagonal + Knight | Standard + Diagonal + Knight | 80 | ~0.5s | — | — | — | varies |
| Anti-King | Standard + King | 78 | 0.084s | 489 | 30 | 132,107 | 1 |
| Thermometer | Standard + Thermometer | 51 | 0.005s | 408 | 0 | 3,240 | **0** |

> **Key insight:** Most puzzles are solved with **zero backtracks** — pure constraint propagation and inference are powerful enough to derive the solution without any guessing.

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────┐
│                    Browser (Web UI)                   │
│   HTML / CSS (dark theme) / JavaScript               │
│   Grid interaction · Constraint toggles · Animations │
└─────────────────────┬────────────────────────────────┘
                      │  HTTP (JSON API)
                      │  GET  /api/examples
                      │  GET  /api/constraints
                      │  POST /api/solve
                      ▼
┌──────────────────────────────────────────────────────┐
│              Node.js / Express (server.js)            │
│   Serves static files · Routes API requests          │
│   Spawns Python subprocess per solve request         │
└─────────────────────┬────────────────────────────────┘
                      │  subprocess (stdin/stdout JSON)
                      ▼
┌──────────────────────────────────────────────────────┐
│           Python CSP Solver (sudoku_solver/)          │
│                                                      │
│   cli_api.py ──► solver.py ──► constraints.py        │
│                      │                               │
│                  puzzle.py (state + domains + MRV)    │
└──────────────────────────────────────────────────────┘
```

The **Node.js server** handles HTTP and static file serving. For each solve request, it spawns a **Python subprocess** (`python3 -m sudoku_solver.cli_api`), sends the puzzle as JSON via stdin, and returns the JSON result from stdout. This keeps the core solver in pure Python while providing a modern web frontend.

---

## 🔌 API Reference

### `GET /api/examples`
Returns all built-in example puzzles.

**Response:**
```json
{
  "easy_standard": {
    "name": "Easy Standard Sudoku",
    "constraints": ["standard"],
    "grid": [[5,3,0,...], ...],
    "thermometers": null
  },
  ...
}
```

### `GET /api/constraints`
Returns descriptions of all available constraint types.

### `POST /api/solve`
Solves a puzzle.

**Request Body:**
```json
{
  "grid": [[5,3,0,0,7,0,0,0,0], ...],
  "constraints": ["standard", "diagonal"],
  "thermometers": null
}
```

**Response:**
```json
{
  "success": true,
  "time_taken": 0.033,
  "stats": {
    "backtracks": 0,
    "propagations": 408,
    "inferences": 25,
    "arc_revisions": 54404
  },
  "solution": [[7,9,1,2,5,8,6,4,3], ...],
  "given": [[false,false,false,...], ...],
  "steps": [...]
}
```

---

## 📚 References

- Russell, S. & Norvig, P. — *Artificial Intelligence: A Modern Approach* (Chapter 6: Constraint Satisfaction Problems)
- Mackworth, A.K. — *Consistency in Networks of Relations* (AC-3 Algorithm, 1977)
- Norvig, P. — *Solving Every Sudoku Puzzle* (constraint propagation techniques)

---

## 📄 License

This project is for educational and academic purposes.
