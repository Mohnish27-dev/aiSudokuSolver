/**
 * AI Sudoku Solver — Node.js/Express Backend
 * ============================================
 * Serves the web UI and proxies solve requests to the Python CSP solver
 * via subprocess (child_process). The core solver logic remains in Python;
 * this server orchestrates the HTTP layer.
 */

const express = require("express");
const path = require("path");
const { spawn } = require("child_process");

const app = express();
const PORT = process.env.PORT || 5000;

// ─── Middleware ───────────────────────────────────────────────
app.use(express.json());

// Serve static assets (CSS, JS) at /static — matches the HTML's <link> and <script> paths
app.use("/static", express.static(path.join(__dirname, "sudoku_solver", "static")));

// ─── Helper: call Python solver via subprocess ───────────────
function callPythonSolver(command) {
  return new Promise((resolve, reject) => {
    const py = spawn("python3", ["-m", "sudoku_solver.cli_api"], {
      cwd: __dirname,
    });

    let stdout = "";
    let stderr = "";

    py.stdout.on("data", (data) => {
      stdout += data.toString();
    });

    py.stderr.on("data", (data) => {
      stderr += data.toString();
    });

    py.on("close", (code) => {
      if (code !== 0) {
        reject(new Error(`Python process exited with code ${code}: ${stderr}`));
        return;
      }
      try {
        const result = JSON.parse(stdout);
        resolve(result);
      } catch (err) {
        reject(new Error(`Failed to parse Python output: ${stdout}`));
      }
    });

    py.on("error", (err) => {
      reject(new Error(`Failed to start Python process: ${err.message}`));
    });

    // Send the JSON command to stdin
    py.stdin.write(JSON.stringify(command));
    py.stdin.end();
  });
}

// ─── Routes ──────────────────────────────────────────────────

// Serve the main page
app.get("/", (req, res) => {
  res.sendFile(
    path.join(__dirname, "sudoku_solver", "templates", "index.html")
  );
});

// API: Get all example puzzles
app.get("/api/examples", async (req, res) => {
  try {
    const result = await callPythonSolver({ action: "examples" });
    res.json(result);
  } catch (err) {
    console.error("Error fetching examples:", err.message);
    res.status(500).json({ error: "Failed to fetch examples" });
  }
});

// API: Get available constraint types
app.get("/api/constraints", async (req, res) => {
  try {
    const result = await callPythonSolver({ action: "constraints" });
    res.json(result);
  } catch (err) {
    console.error("Error fetching constraints:", err.message);
    res.status(500).json({ error: "Failed to fetch constraints" });
  }
});

// API: Solve a puzzle
app.post("/api/solve", async (req, res) => {
  const { grid, constraints, thermometers } = req.body;

  if (!grid || !Array.isArray(grid) || grid.length !== 9) {
    return res.status(400).json({ error: "Invalid grid" });
  }

  try {
    const command = {
      action: "solve",
      grid,
      constraints: constraints || ["standard"],
      thermometers: thermometers || null,
    };

    const result = await callPythonSolver(command);

    if (result.error) {
      return res.status(400).json(result);
    }

    res.json(result);
  } catch (err) {
    console.error("Error solving puzzle:", err.message);
    res.status(500).json({ error: "Solver failed: " + err.message });
  }
});

// ─── Start Server ────────────────────────────────────────────
app.listen(PORT, "127.0.0.1", () => {
  console.log("");
  console.log("╔══════════════════════════════════════════════════════╗");
  console.log("║  🧩  AI-Based Extended Sudoku Solver              ║");
  console.log("║  Node.js/Express + Python CSP Engine              ║");
  console.log("╚══════════════════════════════════════════════════════╝");
  console.log("");
  console.log(`  🌐  Server running at http://127.0.0.1:${PORT}`);
  console.log("  🐍  Python solver connected via subprocess");
  console.log("  Press Ctrl+C to stop.\n");
});
