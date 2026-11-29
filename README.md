Bingo Blitz
A lightweight desktop BINGO game built with Python and Tkinter. Generate a random card, call numbers, and complete a line to win.
Features
Random 5x5 cards with a free center square.
Random number calling from 1 to 75 without repeats.
Recent call history and highlighted matching squares.
Only called numbers can be marked.
Automatic horizontal, vertical and diagonal win detection.
Live statistics for games played, wins and average calls to win.
Statistics automatically saved between sessions.
Requirements
Python 3.10+ with Tkinter. No additional Python packages are needed.
Run
```bash
python main.py
```
On Windows, `py main.py` also works if the Python launcher is installed.
How to Play
Click CALL A NUMBER, then mark the matching square on your card if present. Complete a row, column or diagonal to win. Click NEW CARD to start over.
Game Statistics
A game is counted when its first number is called. Wins are recorded when a line is completed, and the average is calculated using winning games only. Statistics are saved locally in `~/.bingo_blitz/stats.json`.
Feedback
Suggestions and bug reports are welcome through GitHub issues and discussions.
