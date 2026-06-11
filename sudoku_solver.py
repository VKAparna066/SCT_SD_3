"""
SkillCraft Technology  —  SCT_WD_3
Sudoku Puzzle Solver
GUI built with tkinter (Python standard library)
Algorithm: Backtracking with constraint propagation
Run: python sudoku_solver.py
"""

import tkinter as tk
from tkinter import font as tkfont, messagebox
import copy, time

# ─── Palette ─────────────────────────────────────────────────────────────────
BG          = "#f8f7f2"       # warm off-white
GRID_BG     = "#ffffff"
BOX_BORDER  = "#1e1e2e"       # near-black for 3×3 borders
CELL_BORDER = "#c8c8d8"       # soft for inner lines
GIVEN_FG    = "#1e1e2e"       # original clues — dark
GIVEN_BG    = "#eef0f8"       # very light indigo tint
SOLVED_FG   = "#7c3aed"       # violet — solver-filled cells
SOLVED_BG   = "#f3eeff"
ACTIVE_BG   = "#fde68a"       # amber highlight during animation
ERROR_BG    = "#fee2e2"
HEADER_BG   = "#1e1e2e"
HEADER_FG   = "#f8f7f2"
BTN_SOLVE   = "#7c3aed"
BTN_CLEAR   = "#64748b"
BTN_SAMPLE  = "#0ea5e9"
BTN_FG      = "#ffffff"
STATUS_OK   = "#16a34a"
STATUS_ERR  = "#dc2626"
STATUS_INFO = "#7c3aed"

# ─── Sample Puzzles ───────────────────────────────────────────────────────────
SAMPLES = {
    "Easy": [
        [5,3,0, 0,7,0, 0,0,0],
        [6,0,0, 1,9,5, 0,0,0],
        [0,9,8, 0,0,0, 0,6,0],

        [8,0,0, 0,6,0, 0,0,3],
        [4,0,0, 8,0,3, 0,0,1],
        [7,0,0, 0,2,0, 0,0,6],

        [0,6,0, 0,0,0, 2,8,0],
        [0,0,0, 4,1,9, 0,0,5],
        [0,0,0, 0,8,0, 0,7,9],
    ],
    "Medium": [
        [0,0,0, 2,6,0, 7,0,1],
        [6,8,0, 0,7,0, 0,9,0],
        [1,9,0, 0,0,4, 5,0,0],

        [8,2,0, 1,0,0, 0,4,0],
        [0,0,4, 6,0,2, 9,0,0],
        [0,5,0, 0,0,3, 0,2,8],

        [0,0,9, 3,0,0, 0,7,4],
        [0,4,0, 0,5,0, 0,3,6],
        [7,0,3, 0,1,8, 0,0,0],
    ],
    "Hard": [
        [0,0,0, 0,0,0, 0,0,0],
        [0,0,0, 0,0,3, 0,8,5],
        [0,0,1, 0,2,0, 0,0,0],

        [0,0,0, 5,0,7, 0,0,0],
        [0,0,4, 0,0,0, 1,0,0],
        [0,9,0, 0,0,0, 0,0,0],

        [5,0,0, 0,0,0, 0,7,3],
        [0,0,2, 0,1,0, 0,0,0],
        [0,0,0, 0,4,0, 0,0,9],
    ],
}


# ─── Solver (Backtracking) ────────────────────────────────────────────────────
def is_valid(board, row, col, num):
    if num in board[row]:
        return False
    if num in [board[r][col] for r in range(9)]:
        return False
    br, bc = (row // 3) * 3, (col // 3) * 3
    for r in range(br, br + 3):
        for c in range(bc, bc + 3):
            if board[r][c] == num:
                return False
    return True


def solve(board):
    """Returns list of (row, col, num) steps for animation."""
    steps = []

    def backtrack():
        for r in range(9):
            for c in range(9):
                if board[r][c] == 0:
                    for num in range(1, 10):
                        if is_valid(board, r, c, num):
                            board[r][c] = num
                            steps.append((r, c, num))
                            if backtrack():
                                return True
                            board[r][c] = 0
                            steps.append((r, c, 0))   # 0 = backtrack
                    return False
        return True

    backtrack()
    return steps


# ─── Main App ─────────────────────────────────────────────────────────────────
class SudokuApp(tk.Tk):
    CELL = 56          # px per cell
    PAD  = 20

    def __init__(self):
        super().__init__()
        self.title("SCT_WD_3  ·  Sudoku Solver  ·  SkillCraft Technology")
        self.resizable(False, False)
        self.configure(bg=BG)

        self._board   = [[0]*9 for _ in range(9)]   # working grid
        self._given   = [[False]*9 for _ in range(9)]
        self._cells   = {}    # (r,c) -> Entry widget
        self._solving = False
        self._steps   = []
        self._step_i  = 0
        self._anim_id = None

        self._build_fonts()
        self._build_ui()
        self._load_sample("Easy")
        self._center()

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")

    def _build_fonts(self):
        self.f_title  = tkfont.Font(family="Segoe UI", size=15, weight="bold")
        self.f_sub    = tkfont.Font(family="Segoe UI", size=9)
        self.f_cell   = tkfont.Font(family="Segoe UI", size=18, weight="bold")
        self.f_btn    = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.f_status = tkfont.Font(family="Segoe UI", size=10)
        self.f_label  = tkfont.Font(family="Segoe UI", size=9)

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Header
        hdr = tk.Frame(self, bg=HEADER_BG)
        hdr.pack(fill="x")
        tk.Label(hdr, text="⬛  Sudoku Solver", font=self.f_title,
                 bg=HEADER_BG, fg=HEADER_FG, pady=12).pack(side="left", padx=20)
        tk.Label(hdr, text="SkillCraft Technology  ·  SCT_WD_3",
                 font=self.f_sub, bg=HEADER_BG, fg="#94a3b8").pack(side="right", padx=20)

        body = tk.Frame(self, bg=BG)
        body.pack(padx=self.PAD, pady=self.PAD)

        # Left: grid
        grid_wrap = tk.Frame(body, bg=BOX_BORDER,
                             padx=3, pady=3)
        grid_wrap.grid(row=0, column=0, padx=(0, 20))
        self._build_grid(grid_wrap)

        # Right: controls
        ctrl = tk.Frame(body, bg=BG)
        ctrl.grid(row=0, column=1, sticky="n")
        self._build_controls(ctrl)

        # Status bar
        self.lbl_status = tk.Label(self, text="Load a sample or type your puzzle, then click Solve.",
                                   font=self.f_status, bg=BG, fg=STATUS_INFO, pady=8)
        self.lbl_status.pack()

    def _build_grid(self, parent):
        C = self.CELL
        for r in range(9):
            for c in range(9):
                # border widths — thick on 3×3 box boundaries
                t = 3 if r % 3 == 0 else 1
                l = 3 if c % 3 == 0 else 1
                b = 3 if r == 8 else 0
                ri = 3 if c == 8 else 0

                frame = tk.Frame(parent, bg=CELL_BORDER,
                                 padx=l, pady=t)
                frame.grid(row=r, column=c,
                           padx=(0, ri if c==8 else 0),
                           pady=(0, b if r==8 else 0))

                var = tk.StringVar()
                e = tk.Entry(
                    frame, textvariable=var,
                    width=2, font=self.f_cell,
                    justify="center", relief="flat",
                    bg=GRID_BG, fg=GIVEN_FG,
                    highlightthickness=0,
                    insertbackground=GIVEN_FG,
                )
                e.pack(ipadx=0, ipady=6)
                e.config(width=2)

                # validate: only digits 1-9
                vcmd = (self.register(self._validate_cell), "%P", r, c)
                e.config(validate="key", validatecommand=vcmd)
                e.bind("<FocusOut>", lambda ev, row=r, col=c: self._on_cell_leave(row, col))

                self._cells[(r, c)] = (e, var)

    def _build_controls(self, parent):
        tk.Label(parent, text="SAMPLE PUZZLES", font=self.f_label,
                 bg=BG, fg="#64748b").pack(anchor="w")

        for name in SAMPLES:
            b = tk.Button(parent, text=name,
                          font=self.f_btn, bg=BTN_SAMPLE, fg=BTN_FG,
                          relief="flat", bd=0, padx=12, pady=6,
                          cursor="hand2", activebackground="#0284c7",
                          activeforeground=BTN_FG,
                          command=lambda n=name: self._load_sample(n))
            b.pack(fill="x", pady=(4, 0))

        tk.Frame(parent, bg="#e2e8f0", height=1).pack(fill="x", pady=14)

        tk.Label(parent, text="ACTIONS", font=self.f_label,
                 bg=BG, fg="#64748b").pack(anchor="w")

        self.btn_solve = tk.Button(parent, text="▶  Solve",
                                   font=self.f_btn, bg=BTN_SOLVE, fg=BTN_FG,
                                   relief="flat", bd=0, padx=12, pady=8,
                                   cursor="hand2", activebackground="#6d28d9",
                                   activeforeground=BTN_FG,
                                   command=self._start_solve)
        self.btn_solve.pack(fill="x", pady=(4, 0))

        self.btn_instant = tk.Button(parent, text="⚡  Instant Solve",
                                     font=self.f_btn, bg="#0f172a", fg=BTN_FG,
                                     relief="flat", bd=0, padx=12, pady=8,
                                     cursor="hand2", activebackground="#1e293b",
                                     activeforeground=BTN_FG,
                                     command=self._instant_solve)
        self.btn_instant.pack(fill="x", pady=(6, 0))

        self.btn_clear = tk.Button(parent, text="✕  Clear Grid",
                                   font=self.f_btn, bg=BTN_CLEAR, fg=BTN_FG,
                                   relief="flat", bd=0, padx=12, pady=8,
                                   cursor="hand2", activebackground="#475569",
                                   activeforeground=BTN_FG,
                                   command=self._clear_grid)
        self.btn_clear.pack(fill="x", pady=(6, 0))

        tk.Frame(parent, bg="#e2e8f0", height=1).pack(fill="x", pady=14)

        # Speed slider
        tk.Label(parent, text="ANIMATION SPEED", font=self.f_label,
                 bg=BG, fg="#64748b").pack(anchor="w")
        self.speed_var = tk.IntVar(value=5)
        tk.Scale(parent, from_=1, to=10, orient="horizontal",
                 variable=self.speed_var, bg=BG, fg=GIVEN_FG,
                 highlightthickness=0, troughcolor="#e2e8f0",
                 activebackground=BTN_SOLVE, length=160).pack(anchor="w")
        tk.Label(parent, text="1 = slow  ·  10 = fast",
                 font=self.f_label, bg=BG, fg="#94a3b8").pack(anchor="w")

        tk.Frame(parent, bg="#e2e8f0", height=1).pack(fill="x", pady=14)

        # Stats
        tk.Label(parent, text="STATS", font=self.f_label,
                 bg=BG, fg="#64748b").pack(anchor="w")
        self.lbl_steps = tk.Label(parent, text="Steps: —",
                                  font=self.f_label, bg=BG, fg=GIVEN_FG)
        self.lbl_steps.pack(anchor="w", pady=(4, 0))
        self.lbl_time = tk.Label(parent, text="Time:  —",
                                 font=self.f_label, bg=BG, fg=GIVEN_FG)
        self.lbl_time.pack(anchor="w")
        self.lbl_bt = tk.Label(parent, text="Backtracks: —",
                               font=self.f_label, bg=BG, fg=GIVEN_FG)
        self.lbl_bt.pack(anchor="w")

    # ── Grid helpers ──────────────────────────────────────────────────────────
    def _validate_cell(self, val, r, c):
        if val == "":
            return True
        if len(val) == 1 and val in "123456789":
            return True
        return False

    def _on_cell_leave(self, r, c):
        e, var = self._cells[(r, c)]
        v = var.get()
        self._board[r][c] = int(v) if v else 0

    def _set_cell(self, r, c, val, *, given=False, active=False, backtrack=False):
        e, var = self._cells[(r, c)]
        var.set(str(val) if val else "")
        if given:
            e.config(bg=GIVEN_BG, fg=GIVEN_FG, state="normal",
                     disabledforeground=GIVEN_FG)
        elif active:
            e.config(bg=ACTIVE_BG, fg=GIVEN_FG)
        elif backtrack:
            e.config(bg=ERROR_BG, fg=STATUS_ERR)
        else:
            e.config(bg=SOLVED_BG, fg=SOLVED_FG)

    def _clear_grid(self):
        if self._anim_id:
            self.after_cancel(self._anim_id)
            self._anim_id = None
        self._solving = False
        self._board   = [[0]*9 for _ in range(9)]
        self._given   = [[False]*9 for _ in range(9)]
        for r in range(9):
            for c in range(9):
                e, var = self._cells[(r, c)]
                var.set("")
                e.config(bg=GRID_BG, fg=GIVEN_FG, state="normal")
        self._set_status("Grid cleared. Enter a puzzle or load a sample.", STATUS_INFO)
        self.lbl_steps.config(text="Steps: —")
        self.lbl_time.config(text="Time:  —")
        self.lbl_bt.config(text="Backtracks: —")
        self.btn_solve.config(state="normal")
        self.btn_instant.config(state="normal")

    def _load_sample(self, name):
        self._clear_grid()
        puzzle = SAMPLES[name]
        for r in range(9):
            for c in range(9):
                v = puzzle[r][c]
                self._board[r][c] = v
                self._given[r][c] = v != 0
                if v:
                    self._set_cell(r, c, v, given=True)
                    e, _ = self._cells[(r, c)]
                    e.config(state="disabled")
        self._set_status(f"Loaded '{name}' puzzle. Click Solve to watch it being solved.", STATUS_INFO)

    def _read_grid_from_entries(self):
        """Reads current entry values into _board and sets _given."""
        self._given = [[False]*9 for _ in range(9)]
        for r in range(9):
            for c in range(9):
                e, var = self._cells[(r, c)]
                v = var.get()
                if v:
                    self._board[r][c] = int(v)
                    self._given[r][c] = True
                    e.config(bg=GIVEN_BG, fg=GIVEN_FG, state="disabled",
                             disabledforeground=GIVEN_FG)
                else:
                    self._board[r][c] = 0

    # ── Solve actions ─────────────────────────────────────────────────────────
    def _start_solve(self):
        if self._solving:
            return
        self._read_grid_from_entries()
        if not self._validate_board():
            return
        board_copy = copy.deepcopy(self._board)
        t0 = time.perf_counter()
        steps = solve(board_copy)
        elapsed = time.perf_counter() - t0

        if not steps and not self._board_solved(board_copy):
            self._set_status("❌  No solution exists for this puzzle.", STATUS_ERR)
            return

        backtracks = sum(1 for _, _, n in steps if n == 0)
        self.lbl_steps.config(text=f"Steps: {len(steps):,}")
        self.lbl_time.config(text=f"Time:  {elapsed*1000:.2f} ms")
        self.lbl_bt.config(text=f"Backtracks: {backtracks:,}")

        self._steps   = steps
        self._step_i  = 0
        self._solving = True
        self.btn_solve.config(state="disabled")
        self.btn_instant.config(state="disabled")
        self._set_status("Solving…  watch the backtracking algorithm in action!", STATUS_INFO)
        self._animate()

    def _animate(self):
        if self._step_i >= len(self._steps):
            self._solving = False
            self._set_status("✅  Solved!", STATUS_OK)
            self.btn_solve.config(state="normal")
            self.btn_instant.config(state="normal")
            return

        r, c, num = self._steps[self._step_i]
        self._step_i += 1

        if num == 0:
            self._set_cell(r, c, "", backtrack=True)
        else:
            self._set_cell(r, c, num, active=True)

        # speed 1=50ms … 10=1ms
        delay = max(1, int(55 - (self.speed_var.get() - 1) * 5.5))
        self._anim_id = self.after(delay, self._animate)

    def _instant_solve(self):
        if self._solving:
            return
        self._read_grid_from_entries()
        if not self._validate_board():
            return
        board_copy = copy.deepcopy(self._board)
        t0 = time.perf_counter()
        steps = solve(board_copy)
        elapsed = time.perf_counter() - t0

        if not self._board_solved(board_copy):
            self._set_status("❌  No solution exists for this puzzle.", STATUS_ERR)
            return

        backtracks = sum(1 for _, _, n in steps if n == 0)
        self.lbl_steps.config(text=f"Steps: {len(steps):,}")
        self.lbl_time.config(text=f"Time:  {elapsed*1000:.2f} ms")
        self.lbl_bt.config(text=f"Backtracks: {backtracks:,}")

        # Paint final state directly
        for r in range(9):
            for c in range(9):
                if not self._given[r][c]:
                    self._set_cell(r, c, board_copy[r][c])

        self._set_status("✅  Solved instantly!", STATUS_OK)

    # ── Validation ────────────────────────────────────────────────────────────
    def _validate_board(self):
        for r in range(9):
            for c in range(9):
                v = self._board[r][c]
                if v == 0:
                    continue
                # temporarily remove to check validity
                self._board[r][c] = 0
                if not is_valid(self._board, r, c, v):
                    self._board[r][c] = v
                    e, _ = self._cells[(r, c)]
                    e.config(bg=ERROR_BG)
                    self._set_status(f"❌  Conflict at row {r+1}, column {c+1}. Check highlighted cell.", STATUS_ERR)
                    return False
                self._board[r][c] = v
        return True

    def _board_solved(self, board):
        return all(board[r][c] != 0 for r in range(9) for c in range(9))

    def _set_status(self, msg, color=STATUS_INFO):
        self.lbl_status.config(text=msg, fg=color)


# ─── Entry ────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = SudokuApp()
    app.mainloop()
