/**
 * AI Sudoku Solver — Frontend Logic
 * ==================================
 * Handles grid interaction, API communication, constraint toggling,
 * and solve result visualization.
 */

// ─── State ───────────────────────────────────────────────────
const state = {
    grid: Array.from({ length: 9 }, () => Array(9).fill(0)),
    given: Array.from({ length: 9 }, () => Array(9).fill(false)),
    selectedCell: null,
    activeConstraints: new Set(["standard"]),
    solving: false,
    examples: {},
};

// ─── DOM References ──────────────────────────────────────────
const gridEl = document.getElementById("sudoku-grid");
const overlayEl = document.getElementById("grid-overlay");
const exampleSelect = document.getElementById("example-select");
const btnSolve = document.getElementById("btn-solve");
const btnClear = document.getElementById("btn-clear");
const btnReset = document.getElementById("btn-reset");
const statusCard = document.getElementById("status-card");
const solveLog = document.getElementById("solve-log");

// ─── Initialize Grid ─────────────────────────────────────────
function createGrid() {
    gridEl.innerHTML = "";
    for (let r = 0; r < 9; r++) {
        for (let c = 0; c < 9; c++) {
            const cell = document.createElement("input");
            cell.type = "text";
            cell.maxLength = 1;
            cell.className = "cell";
            cell.id = `cell-${r}-${c}`;
            cell.dataset.row = r;
            cell.dataset.col = c;
            cell.setAttribute("inputmode", "numeric");
            cell.setAttribute("autocomplete", "off");

            cell.addEventListener("focus", () => onCellFocus(r, c));
            cell.addEventListener("input", (e) => onCellInput(e, r, c));
            cell.addEventListener("keydown", (e) => onCellKeydown(e, r, c));

            gridEl.appendChild(cell);
        }
    }
}

function renderGrid() {
    for (let r = 0; r < 9; r++) {
        for (let c = 0; c < 9; c++) {
            const cell = document.getElementById(`cell-${r}-${c}`);
            const val = state.grid[r][c];

            cell.value = val === 0 ? "" : val;
            cell.className = "cell";

            if (state.given[r][c] && val !== 0) {
                cell.classList.add("given");
            }

            // Add diagonal overlays if that constraint is active
            if (state.activeConstraints.has("diagonal")) {
                if (r === c) cell.classList.add("on-main-diagonal");
                if (r + c === 8) cell.classList.add("on-anti-diagonal");
            }
        }
    }
}

// ─── Cell Interaction ────────────────────────────────────────
function onCellFocus(row, col) {
    state.selectedCell = { row, col };
    highlightRelatedCells(row, col);
}

function onCellInput(e, row, col) {
    const val = e.target.value;
    if (val === "" || val === "0") {
        state.grid[row][col] = 0;
        state.given[row][col] = false;
        e.target.value = "";
        e.target.className = "cell";
    } else if (/^[1-9]$/.test(val)) {
        state.grid[row][col] = parseInt(val);
        state.given[row][col] = true;
        e.target.className = "cell given";
    } else {
        e.target.value = state.grid[row][col] === 0 ? "" : state.grid[row][col];
    }
    highlightRelatedCells(row, col);
}

function onCellKeydown(e, row, col) {
    let nextRow = row, nextCol = col;

    switch (e.key) {
        case "ArrowUp":    nextRow = Math.max(0, row - 1); break;
        case "ArrowDown":  nextRow = Math.min(8, row + 1); break;
        case "ArrowLeft":  nextCol = Math.max(0, col - 1); break;
        case "ArrowRight": nextCol = Math.min(8, col + 1); break;
        case "Backspace":
        case "Delete":
            state.grid[row][col] = 0;
            state.given[row][col] = false;
            e.target.value = "";
            e.target.className = "cell";
            return;
        default: return;
    }

    e.preventDefault();
    document.getElementById(`cell-${nextRow}-${nextCol}`).focus();
}

function highlightRelatedCells(row, col) {
    // Remove all highlights first
    document.querySelectorAll(".cell").forEach(c => {
        c.classList.remove("highlight-row", "highlight-col", "highlight-box");
    });

    // Highlight row & column
    for (let i = 0; i < 9; i++) {
        document.getElementById(`cell-${row}-${i}`).classList.add("highlight-row");
        document.getElementById(`cell-${i}-${col}`).classList.add("highlight-col");
    }

    // Highlight box
    const boxR = Math.floor(row / 3) * 3;
    const boxC = Math.floor(col / 3) * 3;
    for (let r = boxR; r < boxR + 3; r++) {
        for (let c = boxC; c < boxC + 3; c++) {
            document.getElementById(`cell-${r}-${c}`).classList.add("highlight-box");
        }
    }
}

// ─── Digit Pad ───────────────────────────────────────────────
document.querySelectorAll(".digit-btn").forEach(btn => {
    btn.addEventListener("click", () => {
        if (!state.selectedCell) return;
        const { row, col } = state.selectedCell;
        const digit = parseInt(btn.dataset.digit);

        state.grid[row][col] = digit;
        state.given[row][col] = digit !== 0;

        const cell = document.getElementById(`cell-${row}-${col}`);
        cell.value = digit === 0 ? "" : digit;
        cell.className = "cell";
        if (digit !== 0) cell.classList.add("given");

        // Move to next cell
        const nextCol = col < 8 ? col + 1 : (row < 8 ? 0 : col);
        const nextRow = col < 8 ? row : (row < 8 ? row + 1 : row);
        document.getElementById(`cell-${nextRow}-${nextCol}`).focus();
    });
});

// ─── Constraint Toggles ─────────────────────────────────────
document.querySelectorAll(".toggle-item").forEach(item => {
    item.addEventListener("click", () => {
        const constraint = item.dataset.constraint;

        // Standard is always on
        if (constraint === "standard") return;

        const toggle = item.querySelector(".toggle-switch");

        if (state.activeConstraints.has(constraint)) {
            state.activeConstraints.delete(constraint);
            item.classList.remove("active");
            toggle.classList.remove("on");
        } else {
            state.activeConstraints.add(constraint);
            item.classList.add("active");
            toggle.classList.add("on");
        }

        renderGrid(); // Update diagonal overlays etc.
    });
});

// ─── Example Loading ─────────────────────────────────────────
async function loadExamples() {
    try {
        const res = await fetch("/api/examples");
        state.examples = await res.json();

        exampleSelect.innerHTML = '<option value="">— Select a puzzle —</option>';

        for (const [key, example] of Object.entries(state.examples)) {
            const opt = document.createElement("option");
            opt.value = key;
            opt.textContent = example.name;
            exampleSelect.appendChild(opt);
        }
    } catch (err) {
        console.error("Failed to load examples:", err);
    }
}

exampleSelect.addEventListener("change", () => {
    const key = exampleSelect.value;
    if (!key || !state.examples[key]) return;

    const example = state.examples[key];

    // Set grid
    state.grid = example.grid.map(row => [...row]);
    state.given = example.grid.map(row => row.map(v => v !== 0));

    // Set active constraints
    state.activeConstraints = new Set(example.constraints);

    // Update toggle UI
    document.querySelectorAll(".toggle-item").forEach(item => {
        const constraint = item.dataset.constraint;
        const toggle = item.querySelector(".toggle-switch");

        if (state.activeConstraints.has(constraint)) {
            item.classList.add("active");
            toggle.classList.add("on");
        } else {
            item.classList.remove("active");
            toggle.classList.remove("on");
        }
    });

    renderGrid();
    setStatus("idle", "⏳", `Loaded: ${example.name}`);
    clearStats();
});

// ─── Solve ───────────────────────────────────────────────────
async function solvePuzzle() {
    if (state.solving) return;
    state.solving = true;

    btnSolve.classList.add("solving");
    overlayEl.classList.remove("hidden");
    setStatus("solving", "🔄", "Solving...");

    try {
        const payload = {
            grid: state.grid,
            constraints: Array.from(state.activeConstraints),
        };

        const res = await fetch("/api/solve", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        const data = await res.json();

        if (data.success) {
            await animateSolution(data.solution, data.given);
            updateStats(data.stats, data.time_taken);
            updateLog(data.steps);
            setStatus("success", "✅", `Solved in ${data.time_taken}s`);
        } else {
            setStatus("error", "❌", "No solution exists for this puzzle");
            updateStats(data.stats, data.time_taken);
            updateLog(data.steps);
        }
    } catch (err) {
        console.error("Solve error:", err);
        setStatus("error", "❌", "Error connecting to solver");
    } finally {
        state.solving = false;
        btnSolve.classList.remove("solving");
        overlayEl.classList.add("hidden");
    }
}

async function animateSolution(solution, given) {
    const cellsToAnimate = [];

    for (let r = 0; r < 9; r++) {
        for (let c = 0; c < 9; c++) {
            state.grid[r][c] = solution[r][c];
            const cell = document.getElementById(`cell-${r}-${c}`);
            cell.value = solution[r][c];

            if (given[r][c]) {
                cell.className = "cell given";
                state.given[r][c] = true;
            } else {
                cell.className = "cell solved";
                state.given[r][c] = false;
                cellsToAnimate.push(cell);
            }
        }
    }

    // Staggered animation for solved cells
    for (let i = 0; i < cellsToAnimate.length; i++) {
        setTimeout(() => {
            cellsToAnimate[i].classList.add("solving-animation");
        }, i * 25);
    }
}

// ─── Clear & Reset ───────────────────────────────────────────
btnClear.addEventListener("click", () => {
    state.grid = Array.from({ length: 9 }, () => Array(9).fill(0));
    state.given = Array.from({ length: 9 }, () => Array(9).fill(false));
    exampleSelect.value = "";
    renderGrid();
    setStatus("idle", "⏳", "Grid cleared");
    clearStats();
});

btnReset.addEventListener("click", () => {
    // Reset to given cells only
    for (let r = 0; r < 9; r++) {
        for (let c = 0; c < 9; c++) {
            if (!state.given[r][c]) {
                state.grid[r][c] = 0;
            }
        }
    }
    renderGrid();
    setStatus("idle", "⏳", "Reset to input");
});

btnSolve.addEventListener("click", solvePuzzle);

// ─── Status & Stats ──────────────────────────────────────────
function setStatus(type, icon, text) {
    statusCard.className = `status-card status-${type}`;
    statusCard.querySelector(".status-icon").textContent = icon;
    statusCard.querySelector(".status-text").textContent = text;
}

function updateStats(stats, time) {
    document.getElementById("stat-time").textContent = `${time}s`;
    document.getElementById("stat-propagations").textContent =
        stats.propagations?.toLocaleString() || "0";
    document.getElementById("stat-inferences").textContent =
        stats.inferences?.toLocaleString() || "0";
    document.getElementById("stat-arcs").textContent =
        stats.arc_revisions?.toLocaleString() || "0";
    document.getElementById("stat-backtracks").textContent =
        stats.backtracks?.toLocaleString() || "0";

    const filled = state.grid.flat().filter(v => v !== 0).length;
    document.getElementById("stat-filled").textContent = `${filled}/81`;
}

function clearStats() {
    ["stat-time", "stat-propagations", "stat-inferences", "stat-arcs", "stat-backtracks", "stat-filled"]
        .forEach(id => { document.getElementById(id).textContent = "—"; });
    solveLog.innerHTML = '<div class="log-empty">Solve a puzzle to see the log</div>';
}

function updateLog(steps) {
    if (!steps || steps.length === 0) {
        solveLog.innerHTML = '<div class="log-empty">No steps recorded</div>';
        return;
    }

    solveLog.innerHTML = "";
    const maxDisplay = 150;
    const displaySteps = steps.slice(0, maxDisplay);

    displaySteps.forEach(step => {
        const entry = document.createElement("div");
        entry.className = `log-entry log-${step.type}`;
        entry.textContent = step.message;
        solveLog.appendChild(entry);
    });

    if (steps.length > maxDisplay) {
        const more = document.createElement("div");
        more.className = "log-entry log-info";
        more.textContent = `... and ${steps.length - maxDisplay} more steps`;
        solveLog.appendChild(more);
    }

    solveLog.scrollTop = solveLog.scrollHeight;
}

// ─── Keyboard Shortcuts ──────────────────────────────────────
document.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        solvePuzzle();
    }
});

// ─── Init ────────────────────────────────────────────────────
createGrid();
loadExamples();
setStatus("idle", "⏳", "Ready — enter a puzzle or load an example");
