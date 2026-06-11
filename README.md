# 🧩 SkillCraft Technology — SCT_WD_3
## Sudoku Puzzle Solver

A Python desktop GUI application that solves any valid Sudoku puzzle using a **backtracking algorithm**, with optional step-by-step animation to visualise how the solver works.

---

## 🚀 How to Run

```bash
python sudoku_solver.py
```

> **No external libraries needed.** Uses only Python's built-in `tkinter` library.  
> Works on Windows, macOS, and Linux with standard Python 3.x.

---

## 🎮 How to Use

| Action | How |
|---|---|
| Load a sample puzzle | Click **Easy / Medium / Hard** |
| Enter your own puzzle | Click cells and type digits 1–9; leave unknowns blank |
| Solve with animation | Click **▶ Solve** |
| Solve instantly | Click **⚡ Instant Solve** |
| Start over | Click **✕ Clear Grid** |
| Adjust animation speed | Use the **Speed** slider (1 = slow, 10 = fast) |

---

## 🧠 Algorithm — Backtracking

1. Scan the grid left-to-right, top-to-bottom for the first empty cell.
2. Try placing digits 1–9, checking **row**, **column**, and **3×3 box** constraints.
3. If a digit is valid, place it and recurse.
4. If no digit works, **backtrack** — erase and try the next option in the previous cell.
5. Repeat until the board is fully filled or proven unsolvable.

The animated mode highlights:
- 🟨 **Amber** — digit being tried right now  
- 🟪 **Violet** — confirmed correct placement  
- 🟥 **Red** — backtrack (cell being erased)

---

## 📊 Stats Panel

After solving, the app reports:
- **Steps** — total placements + backtracks
- **Time** — solver computation time in milliseconds
- **Backtracks** — how many times the algorithm had to reverse

---

## ✨ Features

- Enter any custom puzzle directly into the grid
- Conflict detection with cell highlighting before solving
- Animated step-by-step visualisation of backtracking
- Instant-solve mode for immediate results
- Three built-in sample puzzles (Easy / Medium / Hard)
- Keyboard-friendly input

---

## 🗂 Project Structure

```
SCT_WD_3/
├── sudoku_solver.py   # Full application (solver + GUI)
└── README.md          # This file
```

---

*SkillCraft Technology — SCT_WD_3*
