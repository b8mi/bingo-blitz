Bingo Blitz
A simple desktop bingo game made with Python and Tkinter. Call numbers, mark matching squares, and complete a line on your randomly generated card.
Features
Random 5x5 bingo cards with a free center square.
Number calling from 1 to 75 without repeats.
Recent call history and highlighted matching numbers.
Only numbers that have been called can be marked.
Automatic row, column and diagonal win detection.
Live statistics for games played, wins and average calls to win.
Dark and light themes with a quick toggle.
Saved statistics and theme preferences between sessions.
Requirements
Python 3.10+ with Tkinter. No external Python packages are needed.
Getting Started
```bash
python main.py
```
On Windows, `py main.py` also works if the Python launcher is installed.
How to Play
Click CALL A NUMBER and mark the matching square if it appears on your card. Complete a row, column or diagonal to win. Select NEW CARD to start another game.
Themes
Click the theme button or press T to switch between dark and light mode. Changing the theme does not reset your card, called numbers or statistics. The selected theme is remembered the next time you launch the game.
Game Statistics
A game is counted once its first number is called. Wins are recorded when a line is completed. Average calls to win are calculated from winning games only.
Statistics are saved in `~/.bingo_blitz/stats.json`, and theme preferences are stored in `~/.bingo_blitz/settings.json`.
Feedback
Feature requests and bug reports are welcome through GitHub issues and discussions.
