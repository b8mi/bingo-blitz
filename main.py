import json
import random
from pathlib import Path
from tkinter import messagebox
import tkinter as tk


SETTINGS_FILE = Path.home() / ".bingo_blitz" / "settings.json"
STATS_FILE = Path.home() / ".bingo_blitz" / "stats.json"

THEMES = {
    "light": {
        "heading": "#087e66",
        "text": "#17263a",
        "accent_text": "#ffffff",
        "called_text": "#173650",
        "muted": "#52657c",
        "called": "#c0dbf5",
        "accent": "#087e66",
        "panel": "#e1e8f1",
        "bg": "#f3f6fb"
    },
    "dark": {
        "heading": "#32d6ac",
        "text": "#edf5ff",
        "accent_text": "#101827",
        "called_text": "#ffffff",
        "muted": "#9eb1c9",
        "called": "#42688a",
        "accent": "#32d6ac",
        "panel": "#1d2b40",
        "bg": "#101827"
    }
}


def make_card():
    columns = [
        random.sample(range(1 + 15 * c, 16 + 15 * c), 5)
        for c in range(5)
    ]
    return [[columns[c][r] for c in range(5)] for r in range(5)]


def has_bingo(marked):
    lines = [[(i, i) for i in range(5)], [(i, 4 - i) for i in range(5)]]
    lines += [[(r, c) for r in range(5)] for c in range(5)]
    lines += [[(r, c) for c in range(5)] for r in range(5)]
    return any(all(cell in marked for cell in line) for line in lines)


def load_theme():
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("theme") in ("dark", "light"):
            return data["theme"]
    except (OSError, ValueError):
        pass
    return "dark"


def load_stats():
    defaults = {
        "games_played": 0,
        "wins": 0,
        "total_winning_calls": 0
    }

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


def save_stats(stats):
    save_json(STATS_FILE, stats)


def save_json(path, data):
    temporary = path.with_suffix(".tmp")
    path.parent.mkdir(exist_ok=True, parents=True)
    temporary.write_text(json.dumps(data, indent=4), encoding="utf-8")
    temporary.replace(path)


class BingoApp:

    def __init__(self, root):
        self.root = root
        self.theme = load_theme()
        self.stats = load_stats()

        root.resizable(False, False)
        root.title("Bingo Blitz")

        self.title_label = tk.Label(
            root,
            font=("Segoe UI", 23, "bold"),
            text="BINGO BLITZ"
        )

        self.stats_label = tk.Label(
            root,
            pady=8,
            padx=10,
            font=("Segoe UI", 10)
        )

        self.status = tk.Label(root, font=("Segoe UI", 12))
        self.grid_frame = tk.Frame(root)
        self.controls = tk.Frame(root)

        self.new_button = tk.Button(
            self.controls,
            pady=6,
            padx=12,
            relief="flat",
            command=self.new_game,
            text="NEW CARD"
        )

        self.call_button = tk.Button(
            self.controls,
            pady=6,
            padx=12,
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            command=self.call,
            text="CALL A NUMBER"
        )

        self.history = tk.Label(root, wraplength=360, text="")

        self.theme_button = tk.Button(
            root,
            width=16,
            pady=5,
            padx=12,
            relief="flat",
            command=self.toggle_theme
        )

        self.title_label.pack(pady=(16, 2))
        self.stats_label.pack(pady=(6, 8), padx=18, fill="x")
        self.status.pack(pady=5)
        self.grid_frame.pack(pady=8, padx=18)
        self.controls.pack(pady=(8, 8))
        self.call_button.pack(padx=5, side="left")
        self.new_button.pack(padx=5, side="left")
        self.theme_button.pack(pady=(0, 10))
        self.history.pack(pady=(0, 12))

        root.bind("<KeyPress-T>", self.toggle_theme)
        root.bind("<KeyPress-t>", self.toggle_theme)

        self.update_stats()
        self.new_game()

    def new_game(self):
        self.card = make_card()
        self.pool = list(range(1, 76))
        random.shuffle(self.pool)

        self.started = False
        self.done = False
        self.marked = {(2, 2)}
        self.call_history = []
        self.called = set()

        for child in self.grid_frame.winfo_children():
            child.destroy()

        self.headers = []
        self.buttons = {}

        for col, letter in enumerate("BINGO"):
            label = tk.Label(
                self.grid_frame,
                font=("Segoe UI", 15, "bold"),
                width=5,
                text=letter
            )

            label.grid(column=col, row=0, pady=4)
            self.headers.append(label)

        for r in range(5):
            for c in range(5):
                number = "FREE" if (r, c) == (2, 2) else str(self.card[r][c])

                btn = tk.Button(
                    self.grid_frame,
                    command=lambda row=r, col=c: self.mark(row, col),
                    relief="flat",
                    font=("Segoe UI", 11, "bold"),
                    height=2,
                    width=5,
                    text=number
                )

                btn.grid(column=c, row=r + 1, pady=3, padx=3)
                self.buttons[r, c] = btn

        self.history.config(text="Mark a square only after its number is called.")
        self.status.config(text="Press CALL A NUMBER to begin")
        self.apply_theme()

    def call(self):
        if self.done or not self.pool:
            return

        if not self.started:
            self.started = True
            self.stats["games_played"] += 1
            self.record_stats()

        number = self.pool.pop()
        letter = "BINGO"[(number - 1) // 15]

        self.call_history.append(number)
        self.called.add(number)

        self.status.config(
            text=f"Called: {letter}-{number}  |  {len(self.called)} / 75"
        )

        self.history.config(
            text="Recent calls: " + ", ".join(str(n) for n in self.call_history[-12:])
        )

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
            calls = len(self.called)
            self.done = True

            self.stats["total_winning_calls"] += calls
            self.stats["wins"] += 1

            self.record_stats()
            self.status.config(text="BINGO! YOU WON!")
            messagebox.showinfo("BINGO!", f"Five in a row. You win in {calls} calls!")

    def update_square(self, r, c):
        colors = THEMES[self.theme]

        if (r, c) in self.marked:
            bg, fg = colors["accent"], colors["accent_text"]
        elif self.card[r][c] in self.called:
            bg, fg = colors["called"], colors["called_text"]
        else:
            bg, fg = colors["panel"], colors["text"]

        self.style_button(self.buttons[r, c], bg, fg)

    def style_button(self, button, bg, fg):
        button.config(
            highlightcolor=THEMES[self.theme]["heading"],
            highlightbackground=THEMES[self.theme]["bg"],
            activeforeground=fg,
            activebackground=bg,
            fg=fg,
            bg=bg
        )

    def apply_theme(self):
        colors = THEMES[self.theme]

        self.root.config(bg=colors["bg"])
        self.controls.config(bg=colors["bg"])
        self.grid_frame.config(bg=colors["bg"])

        self.history.config(fg=colors["muted"], bg=colors["bg"])
        self.status.config(fg=colors["text"], bg=colors["bg"])
        self.stats_label.config(fg=colors["text"], bg=colors["panel"])
        self.title_label.config(fg=colors["heading"], bg=colors["bg"])

        self.style_button(self.theme_button, colors["panel"], colors["text"])
        self.style_button(self.new_button, colors["panel"], colors["text"])
        self.style_button(self.call_button, colors["accent"], colors["accent_text"])

        self.theme_button.config(
            text="LIGHT MODE (T)" if self.theme == "dark" else "DARK MODE (T)"
        )

        for label in self.headers:
            label.config(fg=colors["heading"], bg=colors["bg"])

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

    def update_stats(self):
        wins = self.stats["wins"]
        games = self.stats["games_played"]
        average = f'{self.stats["total_winning_calls"] / wins:.1f}' if wins else "--"

        self.stats_label.config(
            text=f"Games played: {games}   |   Wins: {wins}\nAverage calls to win: {average}"
        )

    def record_stats(self):
        self.update_stats()

        try:
            save_stats(self.stats)
        except OSError as error:
            messagebox.showwarning("Statistics", f"Could not save statistics: {error}")


if __name__ == "__main__":
    window = tk.Tk()
    BingoApp(window)
    window.mainloop()
