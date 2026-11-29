import json
import random
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

THEMES = {
    "dark": {
        "bg": "#101827", "panel": "#1d2b40", "accent": "#32d6ac",
        "text": "#edf5ff", "muted": "#9eb1c9", "called": "#42688a",
        "called_text": "#ffffff", "accent_text": "#101827", "heading": "#32d6ac"
    },
    "light": {
        "bg": "#f3f6fb", "panel": "#e1e8f1", "accent": "#087e66",
        "text": "#17263a", "muted": "#52657c", "called": "#c0dbf5",
        "called_text": "#173650", "accent_text": "#ffffff", "heading": "#087e66"
    }
}
STATS_FILE = Path.home() / ".bingo_blitz" / "stats.json"
SETTINGS_FILE = Path.home() / ".bingo_blitz" / "settings.json"


def load_stats():
    defaults = {"games_played": 0, "wins": 0, "total_winning_calls": 0}
    try:
        data = json.loads(STATS_FILE.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return defaults
        values = {key: data.get(key, 0) for key in defaults}
        if any(type(value) is not int or value < 0 for value in values.values()):
            return defaults
        if values["wins"] > values["games_played"]:
            return defaults
        return values
    except (OSError, ValueError):
        return defaults


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=4), encoding="utf-8")
    temporary.replace(path)


def save_stats(stats):
    save_json(STATS_FILE, stats)


def load_theme():
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("theme") in ("dark", "light"):
            return data["theme"]
    except (OSError, ValueError):
        pass
    return "dark"


def has_bingo(marked):
    lines = [[(r, c) for c in range(5)] for r in range(5)]
    lines += [[(r, c) for r in range(5)] for c in range(5)]
    lines += [[(i, i) for i in range(5)], [(i, 4 - i) for i in range(5)]]
    return any(all(cell in marked for cell in line) for line in lines)


def make_card():
    columns = [random.sample(range(1 + 15 * c, 16 + 15 * c), 5) for c in range(5)]
    return [[columns[c][r] for c in range(5)] for r in range(5)]


class BingoApp:
    def __init__(self, root):
        self.root = root
        self.stats = load_stats()
        self.theme = load_theme()
        root.title("Bingo Blitz")
        root.resizable(False, False)
        self.title_label = tk.Label(root, text="BINGO BLITZ", font=("Segoe UI", 23, "bold"))
        self.title_label.pack(pady=(16, 2))
        self.stats_label = tk.Label(root, font=("Segoe UI", 10), padx=10, pady=8)
        self.stats_label.pack(fill="x", padx=18, pady=(6, 8))
        self.status = tk.Label(root, font=("Segoe UI", 12))
        self.status.pack(pady=5)
        self.grid_frame = tk.Frame(root)
        self.grid_frame.pack(padx=18, pady=8)
        self.controls = tk.Frame(root)
        self.controls.pack(pady=(8, 8))
        self.call_button = tk.Button(self.controls, text="CALL A NUMBER", command=self.call, font=("Segoe UI", 11, "bold"), relief="flat", padx=12, pady=6)
        self.call_button.pack(side="left", padx=5)
        self.new_button = tk.Button(self.controls, text="NEW CARD", command=self.new_game, relief="flat", padx=12, pady=6)
        self.new_button.pack(side="left", padx=5)
        self.theme_button = tk.Button(root, command=self.toggle_theme, relief="flat", padx=12, pady=5, width=16)
        self.theme_button.pack(pady=(0, 10))
        self.history = tk.Label(root, text="", wraplength=360)
        self.history.pack(pady=(0, 12))
        root.bind("<KeyPress-t>", self.toggle_theme)
        root.bind("<KeyPress-T>", self.toggle_theme)
        self.update_stats()
        self.new_game()

    def style_button(self, button, bg, fg):
        button.config(bg=bg, fg=fg, activebackground=bg, activeforeground=fg,
                      highlightbackground=THEMES[self.theme]["bg"],
                      highlightcolor=THEMES[self.theme]["heading"])

    def apply_theme(self):
        colors = THEMES[self.theme]
        self.root.config(bg=colors["bg"])
        self.grid_frame.config(bg=colors["bg"])
        self.controls.config(bg=colors["bg"])
        self.title_label.config(bg=colors["bg"], fg=colors["heading"])
        self.stats_label.config(bg=colors["panel"], fg=colors["text"])
        self.status.config(bg=colors["bg"], fg=colors["text"])
        self.history.config(bg=colors["bg"], fg=colors["muted"])
        self.style_button(self.call_button, colors["accent"], colors["accent_text"])
        self.style_button(self.new_button, colors["panel"], colors["text"])
        self.style_button(self.theme_button, colors["panel"], colors["text"])
        self.theme_button.config(text="LIGHT MODE (T)" if self.theme == "dark" else "DARK MODE (T)")
        for label in self.headers:
            label.config(bg=colors["bg"], fg=colors["heading"])
        for r, c in self.buttons:
            self.update_square(r, c)

    def toggle_theme(self, event=None):
        self.theme = "light" if self.theme == "dark" else "dark"
        self.apply_theme()
        try:
            save_json(SETTINGS_FILE, {"theme": self.theme})
        except OSError as error:
            messagebox.showwarning("Theme", f"Could not save theme preference: {error}")
        return "break"

    def update_square(self, r, c):
        colors = THEMES[self.theme]
        if (r, c) in self.marked:
            bg, fg = colors["accent"], colors["accent_text"]
        elif self.card[r][c] in self.called:
            bg, fg = colors["called"], colors["called_text"]
        else:
            bg, fg = colors["panel"], colors["text"]
        self.style_button(self.buttons[r, c], bg, fg)

    def update_stats(self):
        games = self.stats["games_played"]
        wins = self.stats["wins"]
        average = f'{self.stats["total_winning_calls"] / wins:.1f}' if wins else "--"
        self.stats_label.config(text=f"Games played: {games}   |   Wins: {wins}\nAverage calls to win: {average}")

    def record_stats(self):
        self.update_stats()
        try:
            save_stats(self.stats)
        except OSError as error:
            messagebox.showwarning("Statistics", f"Could not save statistics: {error}")

    def new_game(self):
        self.card = make_card()
        self.called = set()
        self.call_history = []
        self.marked = {(2, 2)}
        self.pool = list(range(1, 76))
        random.shuffle(self.pool)
        self.done = False
        self.started = False
        for child in self.grid_frame.winfo_children():
            child.destroy()
        self.buttons = {}
        self.headers = []
        for col, letter in enumerate("BINGO"):
            label = tk.Label(self.grid_frame, text=letter, width=5, font=("Segoe UI", 15, "bold"))
            label.grid(row=0, column=col, pady=4)
            self.headers.append(label)
        for r in range(5):
            for c in range(5):
                number = "FREE" if (r, c) == (2, 2) else str(self.card[r][c])
                btn = tk.Button(self.grid_frame, text=number, width=5, height=2,
                                font=("Segoe UI", 11, "bold"), relief="flat",
                                command=lambda row=r, col=c: self.mark(row, col))
                btn.grid(row=r + 1, column=c, padx=3, pady=3)
                self.buttons[r, c] = btn
        self.status.config(text="Press CALL A NUMBER to begin")
        self.history.config(text="Mark a square only after its number is called.")
        self.apply_theme()

    def call(self):
        if self.done or not self.pool:
            return
        if not self.started:
            self.started = True
            self.stats["games_played"] += 1
            self.record_stats()
        number = self.pool.pop()
        self.called.add(number)
        self.call_history.append(number)
        letter = "BINGO"[(number - 1) // 15]
        self.status.config(text=f"Called: {letter}-{number}  |  {len(self.called)} / 75")
        self.history.config(text="Recent calls: " + ", ".join(str(n) for n in self.call_history[-12:]))
        for r, c in self.buttons:
            if self.card[r][c] == number:
                self.update_square(r, c)
        if not self.pool:
            messagebox.showinfo("All called", "All numbers have been called. Check your card!")

    def mark(self, r, c):
        if self.done or (r, c) in self.marked or self.card[r][c] not in self.called:
            return
        self.marked.add((r, c))
        self.update_square(r, c)
        if has_bingo(self.marked):
            self.done = True
            calls = len(self.called)
            self.stats["wins"] += 1
            self.stats["total_winning_calls"] += calls
            self.record_stats()
            self.status.config(text="BINGO! YOU WON!")
            messagebox.showinfo("BINGO!", f"Five in a row. You win in {calls} calls!")


if __name__ == "__main__":
    window = tk.Tk()
    BingoApp(window)
    window.mainloop()
