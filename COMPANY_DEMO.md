# Company Demonstration & Technical Interview Guide

**Project:** AI-Based Tic-Tac-Toe Game Using Minimax Algorithm  
**Audience:** Engineering Managers, Technical Interviewers, Internship Reviewers

---

## 1. 30-Second Project Introduction

> "I built a desktop **AI-Based Tic-Tac-Toe Game** in Python to demonstrate classical adversarial search, clean object-oriented architecture, and automated software testing. On Hard difficulty, the AI uses the **Minimax algorithm with Alpha-Beta Pruning** and depth-aware scoring, making it mathematically unbeatable—it evaluates over 95% fewer nodes than standard Minimax while producing identical optimal decisions. The application separates game rules, AI search, JSON persistence, and a modern dark-themed Tkinter GUI into independent modules, backed by **73 automated pytest tests with 95% code coverage**."

---

## 2. Project Architecture

The codebase follows a clean **Separation of Concerns** pattern so no UI logic bleeds into the AI or game rules:

| File | Responsibility |
| --- | --- |
| `main.py` | Application entry point. Creates the Tkinter root window, computes layout-aware dimensions, centers the window on screen, and starts `mainloop()`. |
| `gui.py` | Presentation layer (`TicTacToeGUI`). Renders the dark-themed 3×3 grid, difficulty selector, status banner, scoreboard, winning-line highlights, and confirmation dialogs. Schedules AI turns asynchronously with `root.after()`. |
| `game_logic.py` | Domain rules (`TicTacToeGame`). Manages the 3×3 board state, coordinate/turn validation, move execution, all 8 winning lines, draw detection, and post-game locking. |
| `minimax.py` | AI decision engine (`MinimaxAI`). Implements recursive depth-aware Minimax with Alpha-Beta Pruning plus `Easy`, `Medium`, and `Hard` difficulty modes. |
| `score_manager.py` | Persistence layer (`ScoreManager`). Reads, validates, updates, and writes statistics (`total_games`, `player_wins`, `ai_wins`, `draws`) to `data/scores.json`, recovering gracefully from missing or corrupted files. |

---

## 3. AI Working Explanation (Simple Walkthrough)

Suppose it is the AI's (`O`) turn with two empty cells remaining:
1. The AI creates a safe copy of the board and simulates placing `O` in cell A, then simulates the human's (`X`) best counter-move, continuing recursively until a win, loss, or draw is reached.
2. Leaf nodes return:
   - **`+10 - depth`** if AI (`O`) wins (prefers winning immediately rather than 2 moves later).
   - **`-10 + depth`** if Player (`X`) wins (delays unavoidable losses as long as possible).
   - **`0`** for a draw.
3. **Alpha-Beta Pruning Example**:
   - Suppose Move A already guarantees the AI at least a draw (`alpha = 0`).
   - While evaluating Move B, the AI discovers one human counter-response that lets the human win immediately (`score = -9`, so `beta = -9`).
   - Because `beta (-9) <= alpha (0)`, the human would never allow Move B to score better than Move A—so Alpha-Beta immediately stops searching Move B's remaining branches.
   - On an empty 3×3 board, this cuts evaluated nodes from **294,778** (unpruned Minimax) down to **12,413** with the exact same optimal outcome.

---

## 4. Live Demonstration Steps

Follow this exact sequence during a live screen share or in-person demo:

1. **Launch the Application**:
   ```powershell
   python main.py
   ```
2. **Show the Game Board & UI**: Point out the dark-themed layout, `X` (`#00D9FF`) vs. `O` (`#FF4B6E`) color contrast, difficulty bar, status banner, and persistent scoreboard.
3. **Demonstrate `Easy` Difficulty**: Switch to **Easy**, play a round, and show that the AI picks random legal moves so the player can win easily.
4. **Demonstrate `Medium` Difficulty**: Switch to **Medium**, play a few turns, and explain how it blends random moves with Minimax decisions.
5. **Demonstrate `Hard` Difficulty**: Switch to **Hard** and click `New Game`.
6. **Show Blocking & Optimal Play**: Place `X` in two cells threatening a row/diagonal and show the AI immediately blocking the winning square while displaying `AI Thinking...` cleanly.
7. **Show Winning Highlight**: Complete a round where the AI wins (or play `Easy` for a player win) to show the highlighted winning line (`#184E44`) and result popup.
8. **Demonstrate Persistent Scoreboard**: Point out `Total Games`, `Player Wins`, `AI Wins`, `Draws`, and live win percentages, then close and reopen the app to show `data/scores.json` preserved the stats.
9. **Demonstrate Resetting**: Click `New Game` (clears only the board) and `Reset Scores` (shows confirmation dialog before resetting stats).
10. **Show Automated `pytest` Results**: Open the terminal and run:
    ```powershell
    python -m pytest -v
    ```
    Highlight **73 passed, 0 failed, 0 skipped**.

---

## 5. Technical Interview Questions & Answers

### 1. What is artificial intelligence?
Artificial Intelligence (AI) is the field of computer science focused on building systems capable of performing tasks that typically require human intelligence—such as decision-making, search, pattern recognition, and planning. In this project, AI is applied through adversarial game-tree search.

### 2. What is the Minimax algorithm?
Minimax is a recursive backtracking algorithm used in two-player, zero-sum, turn-based games with perfect information (like Tic-Tac-Toe and Chess). It evaluates future game states assuming both players play optimally: the maximizing player chooses the highest-scoring move, while the minimizing player chooses the lowest-scoring move.

### 3. What is Alpha-Beta Pruning?
Alpha-Beta Pruning is an optimization of Minimax that tracks the best guaranteed scores for both players (`alpha` for the maximizer, `beta` for the minimizer). When `beta <= alpha`, the current branch cannot influence the final decision and is pruned, reducing search work without altering the optimal move.

### 4. What are maximizing and minimizing players?
- **Maximizing player**: Our AI (`O`), which tries to maximize the evaluation score (`+10 - depth` for a win).
- **Minimizing player**: The human opponent (`X`), modeled as trying to minimize the AI's score (`-10 + depth` when the human wins).

### 5. What is recursion, and how is it used here?
Recursion is a technique where a function calls itself on smaller subproblems until reaching a base case. In `minimax.py`, `minimax()` places a hypothetical move, calls itself with `depth + 1` and the opposite turn, and stops when `evaluate_board()` detects a win, loss, or draw (the base case), then backtracks by restoring the cell to `EMPTY_CELL`.

### 6. What is the time complexity of Minimax?
Without pruning, Minimax has worst-case time complexity $O(b^d)$, where $b$ is the branching factor (at most 9 in Tic-Tac-Toe, decreasing by 1 each ply) and $d$ is the search depth (at most 9), giving an upper bound of $9! = 362,880$ leaf/state evaluations. With Alpha-Beta Pruning and optimal move ordering, the effective complexity improves toward $O(b^{d/2})$.

### 7. Why is Tic-Tac-Toe a good AI problem?
Tic-Tac-Toe is deterministic, fully observable, and small enough ($3^9 = 19,683$ total grid configurations) to search completely to terminal states without needing heuristic approximations. This makes it ideal for proving correctness, testing Alpha-Beta Pruning equivalence, and verifying unbeatability exhaustively.

### 8. What is JSON, and why use it here?
JSON (JavaScript Object Notation) is a lightweight, human-readable text format for structured key-value data. Because our scoreboard tracks four simple integer counters (`total_games`, `player_wins`, `ai_wins`, `draws`), JSON via Python's built-in `json` module is zero-dependency, portable, and easy to inspect or back up.

### 9. Why use Tkinter instead of another GUI framework?
Tkinter is Python's standard GUI toolkit—it ships directly with Python on Windows, requires no external binary installation, and keeps the project lightweight and portable for reviewers and internship evaluators.

### 10. What is `pytest`?
`pytest` is a widely used Python testing framework that supports simple `assert`-based tests, parameterized inputs (`@pytest.mark.parametrize`), reusable setup/teardown fixtures (`tmp_path`), and plugins like `pytest-cov` for measuring test coverage.

### 11. What is code coverage?
Code coverage measures the percentage of source statements executed during automated tests. Using `pytest-cov`, this project achieves **95% overall coverage** (100% on `game_logic.py`, 98% on `minimax.py` and `score_manager.py`, and 89% on `gui.py`), helping verify that edge cases like corrupted JSON and invalid moves are actually tested.

### 12. How is the AI made unbeatable?
On **Hard** difficulty, `MinimaxAI.get_best_move()` searches the complete remaining game tree with depth-adjusted scoring (`+10 - depth` for wins, `-10 + depth` for losses, `0` for draws). Because every terminal outcome is evaluated assuming an optimal human opponent, the AI never selects a losing line—verified exhaustively by `test_ai_never_loses_exhaustive_game_tree`.

### 13. How are scores persisted and protected against corruption?
`ScoreManager` saves statistics to `data/scores.json` immediately after every completed game. When loading, `_sanitize_scores()` validates JSON syntax, dictionary keys, non-negative integer types (rejecting booleans/strings/negatives), and total-game consistency, automatically repairing or resetting corrupted files without crashing the GUI.

### 14. How is GUI responsiveness maintained during AI turns?
Instead of blocking the Tkinter main thread with `time.sleep()`, `gui.py` schedules `_execute_ai_move()` using `self.root.after(350, ...)`, sets an `_ai_pending` lock flag to ignore double-clicks, and cancels pending timer IDs with `after_cancel()` if the user clicks `New Game` or exits mid-turn.

### 15. What improvements could be made in the future?
Potential extensions include sound effects, switchable light/dark themes, letting the user choose to play as `O` (going second), generalizing the board to $4 \times 4$ or $5 \times 5$ with depth-limited heuristic evaluation and transposition tables, networked multiplayer, and Matplotlib analytics charts.
