# AI-Based Tic-Tac-Toe Game Using Minimax Algorithm

A complete, desktop-ready **AI-Based Tic-Tac-Toe** application built with Python, Tkinter, and the **Minimax algorithm with Alpha-Beta Pruning**. Designed with clean separation between game rules, AI decision-making, persistent JSON score tracking, and a modern dark-themed graphical user interface.

---

## Project Overview

Tic-Tac-Toe is a classic zero-sum, deterministic, two-player strategy game that serves as a foundational benchmark for adversarial search in Artificial Intelligence.

In this application:
- The human player (`X`) competes against an AI opponent (`O`).
- On **Hard** difficulty, the AI explores future board states recursively using **Minimax with Alpha-Beta Pruning** and depth-adjusted scoring, guaranteeing optimal play that never loses.
- On **Easy** and **Medium** difficulties, the AI scales down its challenge level so players of all skill levels can enjoy the game.
- Match outcomes are automatically persisted to `data/scores.json` and displayed with live win percentages.

---

## Key Features

- **Modern Dark-Themed Tkinter GUI**: Symmetrical 3×3 board, hover effects, distinct player colors (`#00D9FF` for `X`, `#FF4B6E` for `O`), and responsive non-blocking turn scheduling via `root.after()`.
- **Intelligent AI Opponent**: Adversarial search powered by the **Minimax algorithm**.
- **Alpha-Beta Pruning Optimization**: Eliminates dominated search branches without changing the optimal move.
- **Three Difficulty Levels**:
  - `Easy`: Random legal moves.
  - `Medium`: Mix of random and Minimax decisions.
  - `Hard`: Unbeatable optimal Minimax decisions.
- **Persistent Scoreboard Using JSON**: Tracks Total Games, Player Wins, AI Wins, Draws, Player Win %, and AI Win % in `data/scores.json` with automatic recovery from missing or corrupted files.
- **Winning Combination Highlighting**: Visually highlights the winning 3-cell line (`#184E44`), disables occupied/completed cells, and shows a match result popup.
- **Automated Testing with `pytest`**: Comprehensive unit and integration test suite with `pytest-cov` coverage reporting.

---

## Technologies Used

- **Python 3.14.3** (Object-Oriented Programming & type annotations)
- **Tkinter** (Standard library desktop GUI framework)
- **Minimax Algorithm & Alpha-Beta Pruning** (Adversarial game-tree search)
- **JSON** (`json` & `pathlib` for persistent score storage)
- **pytest & pytest-cov** (Automated testing and code coverage)

---

## System Requirements

- **Operating System**: Windows 10 / Windows 11 (compatible with macOS/Linux with Python + Tk installed)
- **Python**: Python 3.10 or higher (tested and verified on **Python 3.14.3**)
- **Tkinter**: Included automatically with the official Windows Python installer (`tcl/tk`)

---

## Installation Instructions

> **Note:** Replace `https://github.com/ompawarrcpit/AI-Based-Tic-Tac-Toe-Game.git ` below with your actual Git repository URL once published.

Open **PowerShell** (or the VS Code Integrated Terminal) and run:

```powershell
git clone YOUR_REPOSITORY_URL
cd "AI-Based Tic-Tac-Toe Game"

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

*(If PowerShell prevents activating `.venv`, run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` once and retry. For full beginner instructions, see [WINDOWS_SETUP.md](WINDOWS_SETUP.md).)*

---

## How to Run

From the project root directory:

```powershell
python main.py
```

---

## How to Play

1. **Select Difficulty**: Choose **Easy**, **Medium**, or **Hard** from the top selector bar (defaults to **Hard**).
2. **Make Your Move**: You play as **`X`** and always move first. Click any empty square on the 3×3 grid.
3. **AI Response**: The status banner displays `AI Thinking...` briefly while the AI (`O`) computes and places its move asynchronously.
4. **Match End**: When someone gets 3 in a row (or all 9 cells fill up for a draw), the winning line is highlighted, the scoreboard updates automatically, and a result popup appears.
5. **Controls**:
   - **New Game**: Clears the board for a new round while keeping your saved scoreboard stats.
   - **Reset Scores**: Prompts for confirmation and resets all saved counters in `data/scores.json` to `0`.
   - **Exit Game**: Prompts for confirmation and closes the application cleanly.

---

## AI Algorithm Explanation

### How Minimax Works

Minimax models Tic-Tac-Toe as a turn-based search tree between two players:
- **Maximizing Player (AI `O`)**: Tries to **maximize** the board score.
- **Minimizing Player (Human `X`)**: Assumed to play optimally to **minimize** the board score.

Terminal board states are scored with **depth adjustment**:
- **AI Win**: `+10 - depth` (encourages winning in fewer moves)
- **Player Win**: `-10 + depth` (encourages delaying unavoidable defeats)
- **Draw**: `0`

### Alpha-Beta Pruning Optimization

Standard Minimax explores every branch of the 3×3 game tree. **Alpha-Beta Pruning** tracks two bounds during recursion:
- **`alpha`**: Best guaranteed score found so far for the maximizing player (AI).
- **`beta`**: Best guaranteed score found so far for the minimizing player (Human).

Whenever `beta <= alpha`, the remaining sibling moves in that branch cannot affect the final decision and are pruned immediately. On an empty 3×3 board, Alpha-Beta Pruning returns the exact same optimal score (`0`) while evaluating **12,413 nodes** instead of **294,778 nodes** (~95.8% reduction).

### Why Hard Difficulty Is Unbeatable

Because 3×3 Tic-Tac-Toe has a finite state space, depth-aware Minimax searches all the way to terminal outcomes. Against any sequence of legal moves—verified exhaustively across all game-tree paths—the AI either wins or forces a draw and **never loses**.

```mermaid
flowchart TD
    A["Current Board State"] --> B{"Terminal State?<br/>(Win / Loss / Draw)"}
    B -- "Yes" --> C["Return Score:<br/>AI Win (+10 - depth)<br/>Player Win (-10 + depth)<br/>Draw (0)"]
    B -- "No" --> D{"Is Maximizing Turn<br/>(AI 'O')?"}
    D -- "Yes" --> E["Try Each Empty Cell<br/>Maximize Score & Update alpha"]
    D -- "No" --> F["Try Each Empty Cell<br/>Minimize Score & Update beta"]
    E --> G{"beta <= alpha?"}
    F --> G
    G -- "Yes" --> H["Prune Remaining Branches"]
    G -- "No" --> I["Continue Evaluating Siblings"]
    H --> J["Return Best Score / Move"]
    I --> J
```

---

## Screenshots

### Mid-Game Interface
![AI-Based Tic-Tac-Toe Mid-Game](screenshots/gui_midgame.png)

### Winning Line Highlight & Live Scoreboard
![AI-Based Tic-Tac-Toe Win Highlight](screenshots/gui_win_highlight.png)

For instructions on capturing additional views, see [screenshots/SCREENSHOT_GUIDE.md](screenshots/SCREENSHOT_GUIDE.md).

---

## Project Structure

```text
AI-Based Tic-Tac-Toe Game/
├── main.py                     # Application entry point and window centering
├── gui.py                      # Dark-themed Tkinter GUI (TicTacToeGUI)
├── game_logic.py               # Board state, validation, win/draw rules (TicTacToeGame)
├── minimax.py                  # Minimax + Alpha-Beta Pruning AI (MinimaxAI)
├── score_manager.py            # Persistent JSON score tracking (ScoreManager)
├── requirements.txt            # Testing and coverage dependencies
├── pytest.ini                  # Pytest discovery and path configuration
├── .gitignore                  # Git ignore rules
├── README.md                   # Project documentation
├── COMPANY_DEMO.md             # Presentation script & technical interview Q&A
├── WINDOWS_SETUP.md            # Beginner-friendly Windows & VS Code setup guide
├── data/
│   └── scores.json             # Persistent JSON scoreboard storage
├── screenshots/
│   ├── gui_midgame.png         # Verified mid-game screenshot
│   ├── gui_win_highlight.png   # Verified winning-line highlight screenshot
│   └── SCREENSHOT_GUIDE.md     # Guide for capturing presentation screenshots
└── tests/
    ├── test_game_logic.py      # Unit tests for TicTacToeGame
    ├── test_minimax.py         # Unit & exhaustive tree tests for MinimaxAI
    ├── test_score_manager.py   # Persistence & corruption-recovery tests
    └── test_gui.py             # Safe Tkinter GUI interaction tests
```

---

## Testing

Run the full automated test suite:

```powershell
python -m pytest -v
```

Run with line-by-line coverage reporting:

```powershell
python -m pytest --cov=. --cov-report=term-missing
```

### Verified Test Results (Python 3.14.3)
- **Total Tests**: **73 passed**, **0 failed**, **0 skipped**
- **Overall Code Coverage**: **95%** (`game_logic.py`: 100%, `minimax.py`: 98%, `score_manager.py`: 98%, `gui.py`: 89%)

---

## Future Improvements

- **Sound Effects**: Subtle audio feedback for moves, victories, and draws.
- **Additional Board Themes**: Light mode and customizable color palettes.
- **Configurable Starting Player & Board Size**: Option to let AI move first or scale to 4×4 with depth-limited heuristic evaluation.
- **Online Multiplayer**: Networked head-to-head play via sockets or WebSockets.
- **Game Statistics Visualization**: Match history charts (win/loss/draw trends over time) using Matplotlib.

---

## Author

- **Name**: `[om patil]`
- **Role**: `[AI/ML Intern /]`
- **Email**: `[omdipakpatil02@gmail.com.com]`
- **GitHub / LinkedIn**: `[https://github.com/L]`
