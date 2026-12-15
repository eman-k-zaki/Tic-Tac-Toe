import math
import tkinter as tk

# Make Windows render the window sharply instead of stretching a low-res bitmap
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

# ---------------- Game logic (same algorithm as the terminal version) ----------------
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
         (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
         (0, 4, 8), (2, 4, 6)]              # diagonals

nodes = 0  # counts how many states alpha_beta visited


def find_winner(board):
    """Returns (symbol, line) or (None, None)."""
    for a, b, c in LINES:
        if board[a] == board[b] == board[c] and board[a] != ' ':
            return board[a], (a, b, c)
    return None, None


def check_winner(board):
    return find_winner(board)[0]


def alpha_beta(board, depth, maxPlayer, alpha, beta, ai, human):
    global nodes
    nodes += 1
    winner = check_winner(board)
    if winner == ai:
        return 10 - depth
    if winner == human:
        return depth - 10
    if ' ' not in board:
        return 0

    if maxPlayer:
        best = -math.inf
        for i in range(9):
            if board[i] == ' ':
                board[i] = ai
                val = alpha_beta(board, depth + 1, False, alpha, beta, ai, human)
                board[i] = ' '
                best = max(best, val)
                alpha = max(alpha, best)
                if alpha >= beta:
                    break
        return best
    else:
        best = math.inf
        for i in range(9):
            if board[i] == ' ':
                board[i] = human
                val = alpha_beta(board, depth + 1, True, alpha, beta, ai, human)
                board[i] = ' '
                best = min(best, val)
                beta = min(beta, best)
                if alpha >= beta:
                    break
        return best


def best_move(board, ai, human):
    global nodes
    nodes = 0
    best = -math.inf
    move = None
    for i in range(9):
        if board[i] == ' ':
            board[i] = ai
            val = alpha_beta(board, 1, False, -math.inf, math.inf, ai, human)
            board[i] = ' '
            if val > best:
                best = val
                move = i
    return move


# ---------------- GUI ----------------
BG = "#0e1630"
PANEL = "#16213f"
INK = "#eef2fb"
MUTED = "#9fb0d0"
GRID = "#8ea2cc"
X_COLOR = "#f2c14e"
O_COLOR = "#5ad1c4"
WIN_BG = "#1d3a4a"
FONT = "Segoe UI"

ZOOM = 0.8              # <<< change this to resize everything (0.7 = smaller, 1.0 = bigger)
S = 1.0                 # screen scale, set at startup
SIZE = CELL = 0         # set at startup


def px(n):
    return int(round(n * S * ZOOM))


def fs(n):
    return max(8, int(round(n * ZOOM)))


class App:
    def __init__(self, root):
        self.root = root
        root.title("Tic-Tac-Toe vs Computer")
        root.configure(bg=BG)
        root.resizable(False, False)

        self.score = {"you": 0, "draw": 0, "computer": 0}
        self.human = self.ai = None

        tk.Label(root, text="XO vs Computer", bg=BG, fg=INK,
                 font=(FONT, fs(32), "bold")).pack(pady=(20, 4))
        tk.Label(root, text="The computer searches every possibility with Alpha-Beta.\n"
                            "You can't beat it. Try to draw.",
                 bg=BG, fg=MUTED, font=(FONT, fs(13))).pack(pady=(0, 16))

        # --- symbol picker ---
        self.pick = tk.Frame(root, bg=PANEL, padx=fs(44), pady=fs(34))
        tk.Label(self.pick, text="Choose your symbol (X plays first)",
                 bg=PANEL, fg=INK, font=(FONT, fs(16), "bold")).pack(pady=(0, 18))
        row = tk.Frame(self.pick, bg=PANEL)
        row.pack()
        self.make_button(row, "X", lambda: self.start("X"), X_COLOR, BG).pack(side="left", padx=6)
        self.make_button(row, "O", lambda: self.start("O"), O_COLOR, BG).pack(side="left", padx=6)
        self.pick.pack(padx=24, pady=(0, 24))

        # --- game frame ---
        self.game = tk.Frame(root, bg=BG)

        sb = tk.Frame(self.game, bg=BG)
        sb.pack(fill="x", padx=24)
        self.score_labels = {}
        for key, title in (("you", "You"), ("draw", "Draw"), ("computer", "Computer")):
            box = tk.Frame(sb, bg=PANEL, padx=14, pady=8)
            box.pack(side="left", expand=True, fill="x", padx=4)
            tk.Label(box, text=title, bg=PANEL, fg=MUTED, font=(FONT, fs(13))).pack()
            lbl = tk.Label(box, text="0", bg=PANEL, fg=INK, font=(FONT, fs(28), "bold"))
            lbl.pack()
            self.score_labels[key] = lbl

        self.status = tk.Label(self.game, text="", bg=BG, fg=INK, font=(FONT, fs(18), "bold"))
        self.status.pack(pady=(16, 10))

        self.canvas = tk.Canvas(self.game, width=SIZE, height=SIZE, bg=PANEL,
                                highlightthickness=0)
        self.canvas.pack(padx=24)
        self.canvas.bind("<Button-1>", self.on_click)

        self.info = tk.Label(self.game, text="", bg=BG, fg=MUTED, font=(FONT, fs(12)))
        self.info.pack(pady=10)

        btns = tk.Frame(self.game, bg=BG)
        btns.pack(pady=(0, 18))
        self.make_button(btns, "New game", self.new_game, X_COLOR, BG, small=True).pack(side="left", padx=5)
        self.make_button(btns, "Change symbol", self.change_symbol, PANEL, INK, small=True).pack(side="left", padx=5)

    def make_button(self, parent, text, cmd, bg, fg, small=False):
        return tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg,
                         activebackground=bg, activeforeground=fg, relief="flat",
                         bd=0, cursor="hand2",
                         font=(FONT, fs(15 if small else 28), "bold"),
                         padx=24 if small else 44, pady=8 if small else 10)

    # ----- flow -----
    def start(self, symbol):
        self.human = symbol
        self.ai = "O" if symbol == "X" else "X"
        self.pick.pack_forget()
        self.game.pack()
        self.new_game()

    def change_symbol(self):
        self.game.pack_forget()
        self.pick.pack(padx=24, pady=(0, 24))

    def new_game(self):
        self.board = [' '] * 9
        self.current = 'X'
        self.over = False
        self.win_line = None
        self.info.config(text="")
        self.draw()
        if self.current == self.human:
            self.status.config(text=f"Your turn ({self.human})")
        else:
            self.status.config(text="Computer starts...")
            self.root.after(450, self.computer_move)

    def on_click(self, event):
        if self.over or self.current != self.human:
            return
        i = (event.y // CELL) * 3 + (event.x // CELL)
        if not (0 <= i <= 8) or self.board[i] != ' ':
            return
        self.board[i] = self.human
        self.current = self.ai
        self.draw()
        if self.check_end():
            return
        self.status.config(text="Computer is thinking...")
        self.root.after(350, self.computer_move)

    def computer_move(self):
        move = best_move(self.board, self.ai, self.human)
        self.board[move] = self.ai
        self.current = self.human
        self.info.config(text=f"The computer searched {nodes} states before choosing.")
        self.draw()
        if self.check_end():
            return
        self.status.config(text=f"Your turn ({self.human})")

    def check_end(self):
        winner, line = find_winner(self.board)
        if winner or ' ' not in self.board:
            self.over = True
            self.win_line = line
            if winner == self.human:
                self.score["you"] += 1
                self.status.config(text="You win!")
            elif winner == self.ai:
                self.score["computer"] += 1
                self.status.config(text="Computer wins.")
            else:
                self.score["draw"] += 1
                self.status.config(text="It's a draw. Best result possible against it.")
            for k, lbl in self.score_labels.items():
                lbl.config(text=str(self.score[k]))
            self.draw()
            return True
        return False

    # ----- drawing -----
    def draw(self):
        c = self.canvas
        c.delete("all")
        if self.win_line:
            for i in self.win_line:
                r, col = divmod(i, 3)
                c.create_rectangle(col * CELL + px(6), r * CELL + px(6),
                                   (col + 1) * CELL - px(6), (r + 1) * CELL - px(6),
                                   fill=WIN_BG, outline="")
        # grid
        for k in (1, 2):
            c.create_line(k * CELL, px(18), k * CELL, SIZE - px(18), fill=GRID, width=px(5), capstyle="round")
            c.create_line(px(18), k * CELL, SIZE - px(18), k * CELL, fill=GRID, width=px(5), capstyle="round")
        # marks
        pad = px(38)
        for i, v in enumerate(self.board):
            if v == ' ':
                continue
            r, col = divmod(i, 3)
            x0, y0 = col * CELL + pad, r * CELL + pad
            x1, y1 = (col + 1) * CELL - pad, (r + 1) * CELL - pad
            if v == 'X':
                c.create_line(x0, y0, x1, y1, fill=X_COLOR, width=px(14), capstyle="round")
                c.create_line(x1, y0, x0, y1, fill=X_COLOR, width=px(14), capstyle="round")
            else:
                c.create_oval(x0, y0, x1, y1, outline=O_COLOR, width=px(14))


if __name__ == "__main__":
    root = tk.Tk()
    S = root.winfo_fpixels('1i') / 96.0      # 1.0 at 100%, 1.5 at 150% display scaling
    CELL = px(150)
    SIZE = CELL * 3
    App(root)
    root.mainloop()