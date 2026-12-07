"""Modern dark-themed Tkinter GUI for the AI-Based Tic-Tac-Toe Game.

Connects the core game logic (game_logic.py), AI engine (minimax.py), and
persistent JSON scoreboard (score_manager.py) in a responsive desktop interface.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from typing import Optional

from game_logic import (
    AI_SYMBOL,
    BOARD_SIZE,
    EMPTY_CELL,
    PLAYER_SYMBOL,
    TicTacToeGame,
)
from minimax import (
    DIFFICULTY_EASY,
    DIFFICULTY_HARD,
    DIFFICULTY_MEDIUM,
    VALID_DIFFICULTIES,
    MinimaxAI,
)
from score_manager import ScoreManager

# Modern dark-theme color palette
BG_PRIMARY: str = "#101820"
BG_SECONDARY: str = "#1B2838"
BG_CELL: str = "#16222F"
BG_CELL_HOVER: str = "#223447"
BG_WIN_CELL: str = "#184E44"
BG_BUTTON: str = "#243447"
BG_BUTTON_HOVER: str = "#31465F"

COLOR_PLAYER_X: str = "#00D9FF"
COLOR_AI_O: str = "#FF4B6E"
COLOR_ACCENT: str = "#7C5CFF"
COLOR_ACCENT_HOVER: str = "#9175FF"
COLOR_DANGER: str = "#D9435E"
COLOR_DANGER_HOVER: str = "#E85B74"
COLOR_TEXT: str = "#FFFFFF"
COLOR_TEXT_SECONDARY: str = "#AAB7C4"
COLOR_DRAW: str = "#F5B749"
COLOR_BORDER: str = "#2B3E52"

AI_THINKING_DELAY_MS: int = 350


class TicTacToeGUI:
    """Graphical desktop interface for playing Tic-Tac-Toe against Minimax AI."""

    def __init__(
        self,
        root: tk.Tk,
        game: Optional[TicTacToeGame] = None,
        ai: Optional[MinimaxAI] = None,
        score_manager: Optional[ScoreManager] = None,
        show_result_popup: bool = True,
    ) -> None:
        """Initialize the GUI components, state bindings, and scoreboard.

        Args:
            root: The parent Tkinter root window.
            game: Optional TicTacToeGame instance.
            ai: Optional MinimaxAI instance.
            score_manager: Optional ScoreManager instance.
            show_result_popup: Whether to display a modal popup when a game ends.
        """
        self.root: tk.Tk = root
        self.game: TicTacToeGame = game if game is not None else TicTacToeGame()
        self.ai: MinimaxAI = ai if ai is not None else MinimaxAI()
        self.score_manager: ScoreManager = (
            score_manager if score_manager is not None else ScoreManager()
        )
        self.show_result_popup: bool = show_result_popup

        self.difficulty_var: tk.StringVar = tk.StringVar(value=DIFFICULTY_HARD)
        self.status_var: tk.StringVar = tk.StringVar(
            value="Select a difficulty and start playing."
        )
        self.win_rate_var: tk.StringVar = tk.StringVar(value="")

        self.board_buttons: list[list[tk.Button]] = []
        self.difficulty_buttons: dict[str, tk.Radiobutton] = {}
        self.score_value_labels: dict[str, tk.Label] = {}

        self._ai_pending: bool = False
        self._ai_after_id: Optional[str] = None
        self._popup_after_id: Optional[str] = None

        self._configure_root()
        self._build_ui()
        self._update_difficulty_styles()
        self.update_scoreboard()
        self.refresh_board()

    def _configure_root(self) -> None:
        """Apply base dark theme styling and close protocol to the root window."""
        self.root.configure(bg=BG_PRIMARY)
        self.root.protocol("WM_DELETE_WINDOW", self.on_exit_game)

    def _build_ui(self) -> None:
        """Construct all UI sections with clean spacing and responsive alignment."""
        container = tk.Frame(self.root, bg=BG_PRIMARY, padx=20, pady=14)
        container.pack(fill=tk.BOTH, expand=True)

        self._build_header(container)
        self._build_difficulty_selector(container)
        self._build_status_banner(container)
        self._build_board(container)
        self._build_scoreboard(container)
        self._build_controls(container)

    def _build_header(self, parent: tk.Frame) -> None:
        """Create the application title and subtitle header."""
        header_frame = tk.Frame(parent, bg=BG_PRIMARY)
        header_frame.pack(fill=tk.X, pady=(0, 10))

        title_label = tk.Label(
            header_frame,
            text="AI-Based Tic-Tac-Toe",
            font=("Segoe UI", 20, "bold"),
            fg=COLOR_TEXT,
            bg=BG_PRIMARY,
        )
        title_label.pack()

        subtitle_label = tk.Label(
            header_frame,
            text="Challenge the Intelligent AI",
            font=("Segoe UI", 10),
            fg=COLOR_TEXT_SECONDARY,
            bg=BG_PRIMARY,
        )
        subtitle_label.pack(pady=(2, 0))

    def _build_difficulty_selector(self, parent: tk.Frame) -> None:
        """Create the Easy / Medium / Hard difficulty selector bar."""
        diff_card = tk.Frame(
            parent,
            bg=BG_SECONDARY,
            padx=12,
            pady=8,
            highlightbackground=COLOR_BORDER,
            highlightthickness=1,
        )
        diff_card.pack(fill=tk.X, pady=(0, 10))

        label = tk.Label(
            diff_card,
            text="AI Difficulty:",
            font=("Segoe UI", 10, "bold"),
            fg=COLOR_TEXT_SECONDARY,
            bg=BG_SECONDARY,
        )
        label.pack(side=tk.LEFT, padx=(0, 10))

        options_frame = tk.Frame(diff_card, bg=BG_SECONDARY)
        options_frame.pack(side=tk.RIGHT, expand=True, fill=tk.X)

        for level in VALID_DIFFICULTIES:
            btn = tk.Radiobutton(
                options_frame,
                text=level,
                variable=self.difficulty_var,
                value=level,
                indicatoron=False,
                command=self.on_difficulty_change,
                font=("Segoe UI", 10, "bold"),
                fg=COLOR_TEXT,
                bg=BG_BUTTON,
                activebackground=COLOR_ACCENT,
                activeforeground=COLOR_TEXT,
                selectcolor=COLOR_ACCENT,
                bd=0,
                relief=tk.FLAT,
                padx=10,
                pady=4,
                cursor="hand2",
            )
            btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=3)
            self.difficulty_buttons[level] = btn

    def _build_status_banner(self, parent: tk.Frame) -> None:
        """Create the live turn and game result indicator banner."""
        status_frame = tk.Frame(
            parent,
            bg=BG_SECONDARY,
            padx=12,
            pady=8,
            highlightbackground=COLOR_BORDER,
            highlightthickness=1,
        )
        status_frame.pack(fill=tk.X, pady=(0, 10))

        self.status_label = tk.Label(
            status_frame,
            textvariable=self.status_var,
            font=("Segoe UI", 11, "bold"),
            fg=COLOR_PLAYER_X,
            bg=BG_SECONDARY,
        )
        self.status_label.pack()

    def _build_board(self, parent: tk.Frame) -> None:
        """Create the centered 3x3 interactive Tic-Tac-Toe grid."""
        board_wrapper = tk.Frame(parent, bg=BG_PRIMARY)
        board_wrapper.pack(pady=(0, 10))

        board_frame = tk.Frame(
            board_wrapper,
            bg=COLOR_BORDER,
            padx=6,
            pady=6,
        )
        board_frame.pack()

        self.board_buttons = []
        for row in range(BOARD_SIZE):
            button_row: list[tk.Button] = []
            for col in range(BOARD_SIZE):
                # Fixed square cell wrapper ensures symmetrical 1:1 grid tiles.
                cell_holder = tk.Frame(
                    board_frame,
                    width=104,
                    height=104,
                    bg=COLOR_BORDER,
                )
                cell_holder.grid(row=row, column=col, padx=4, pady=4)
                cell_holder.pack_propagate(False)

                btn = tk.Button(
                    cell_holder,
                    text=EMPTY_CELL,
                    font=("Segoe UI", 28, "bold"),
                    bg=BG_CELL,
                    fg=COLOR_TEXT,
                    activebackground=BG_CELL_HOVER,
                    activeforeground=COLOR_TEXT,
                    disabledforeground=COLOR_TEXT,
                    bd=0,
                    relief=tk.FLAT,
                    cursor="hand2",
                    command=lambda r=row, c=col: self.on_cell_click(r, c),
                )
                btn.pack(fill=tk.BOTH, expand=True)
                btn.bind(
                    "<Enter>",
                    lambda _event, r=row, c=col: self._on_cell_hover(r, c, True),
                )
                btn.bind(
                    "<Leave>",
                    lambda _event, r=row, c=col: self._on_cell_hover(r, c, False),
                )
                button_row.append(btn)
            self.board_buttons.append(button_row)

    def _build_scoreboard(self, parent: tk.Frame) -> None:
        """Create the persistent statistics scoreboard panel."""
        score_card = tk.Frame(
            parent,
            bg=BG_SECONDARY,
            padx=12,
            pady=10,
            highlightbackground=COLOR_BORDER,
            highlightthickness=1,
        )
        score_card.pack(fill=tk.X, pady=(0, 10))

        header_row = tk.Frame(score_card, bg=BG_SECONDARY)
        header_row.pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            header_row,
            text="Scoreboard",
            font=("Segoe UI", 11, "bold"),
            fg=COLOR_TEXT,
            bg=BG_SECONDARY,
        ).pack(side=tk.LEFT)

        tk.Label(
            header_row,
            textvariable=self.win_rate_var,
            font=("Segoe UI", 9),
            fg=COLOR_TEXT_SECONDARY,
            bg=BG_SECONDARY,
        ).pack(side=tk.RIGHT)

        metrics_frame = tk.Frame(score_card, bg=BG_SECONDARY)
        metrics_frame.pack(fill=tk.X)

        metric_specs = (
            ("total_games", "Total Games", COLOR_TEXT),
            ("player_wins", "Player Wins (X)", COLOR_PLAYER_X),
            ("ai_wins", "AI Wins (O)", COLOR_AI_O),
            ("draws", "Draws", COLOR_DRAW),
        )

        for index, (key, title, color) in enumerate(metric_specs):
            metrics_frame.columnconfigure(index, weight=1)
            cell = tk.Frame(metrics_frame, bg=BG_CELL, padx=8, pady=8)
            cell.grid(row=0, column=index, padx=4, sticky="nsew")

            value_label = tk.Label(
                cell,
                text="0",
                font=("Segoe UI", 16, "bold"),
                fg=color,
                bg=BG_CELL,
            )
            value_label.pack()

            caption_label = tk.Label(
                cell,
                text=title,
                font=("Segoe UI", 8, "bold"),
                fg=COLOR_TEXT_SECONDARY,
                bg=BG_CELL,
            )
            caption_label.pack(pady=(2, 0))
            self.score_value_labels[key] = value_label

    def _build_controls(self, parent: tk.Frame) -> None:
        """Create New Game, Reset Scores, and Exit Game action buttons."""
        controls_frame = tk.Frame(parent, bg=BG_PRIMARY)
        controls_frame.pack(fill=tk.X)

        new_game_btn = tk.Button(
            controls_frame,
            text="New Game",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_ACCENT,
            fg=COLOR_TEXT,
            activebackground=COLOR_ACCENT_HOVER,
            activeforeground=COLOR_TEXT,
            bd=0,
            relief=tk.FLAT,
            padx=14,
            pady=10,
            cursor="hand2",
            command=self.on_new_game,
        )
        new_game_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6))
        self._bind_button_hover(new_game_btn, COLOR_ACCENT, COLOR_ACCENT_HOVER)

        reset_scores_btn = tk.Button(
            controls_frame,
            text="Reset Scores",
            font=("Segoe UI", 10, "bold"),
            bg=BG_BUTTON,
            fg=COLOR_TEXT,
            activebackground=BG_BUTTON_HOVER,
            activeforeground=COLOR_TEXT,
            bd=0,
            relief=tk.FLAT,
            padx=14,
            pady=10,
            cursor="hand2",
            command=self.on_reset_scores,
        )
        reset_scores_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=6)
        self._bind_button_hover(reset_scores_btn, BG_BUTTON, BG_BUTTON_HOVER)

        exit_btn = tk.Button(
            controls_frame,
            text="Exit Game",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_DANGER,
            fg=COLOR_TEXT,
            activebackground=COLOR_DANGER_HOVER,
            activeforeground=COLOR_TEXT,
            bd=0,
            relief=tk.FLAT,
            padx=14,
            pady=10,
            cursor="hand2",
            command=self.on_exit_game,
        )
        exit_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(6, 0))
        self._bind_button_hover(exit_btn, COLOR_DANGER, COLOR_DANGER_HOVER)

    @staticmethod
    def _bind_button_hover(
        button: tk.Button,
        normal_bg: str,
        hover_bg: str,
    ) -> None:
        """Attach reliable background hover feedback to a standard action button."""
        button.bind("<Enter>", lambda _event: button.configure(bg=hover_bg))
        button.bind("<Leave>", lambda _event: button.configure(bg=normal_bg))

    def _on_cell_hover(self, row: int, col: int, entering: bool) -> None:
        """Highlight empty cells on hover when it is the human player's turn."""
        if self._ai_pending or self.game.is_game_over():
            return
        if self.game.current_turn != PLAYER_SYMBOL:
            return
        if not self.game.is_valid_move(row, col):
            return

        button = self.board_buttons[row][col]
        button.configure(bg=BG_CELL_HOVER if entering else BG_CELL)

    def _update_difficulty_styles(self) -> None:
        """Update visual selection state on difficulty selector buttons."""
        selected = self.difficulty_var.get()
        for level, btn in self.difficulty_buttons.items():
            if level == selected:
                btn.configure(bg=COLOR_ACCENT, fg=COLOR_TEXT)
            else:
                btn.configure(bg=BG_BUTTON, fg=COLOR_TEXT_SECONDARY)

    def on_difficulty_change(self) -> None:
        """Handle difficulty radio selection changes cleanly."""
        self._update_difficulty_styles()
        selected = self.difficulty_var.get()
        if not self.game.is_game_over() and not self._ai_pending:
            has_moves = any(
                cell != EMPTY_CELL
                for row in self.game.board
                for cell in row
            )
            if not has_moves:
                self.status_var.set(
                    f"Difficulty: {selected}. Your Turn ({PLAYER_SYMBOL})."
                )
                self.status_label.configure(fg=COLOR_PLAYER_X)

    def on_cell_click(self, row: int, col: int) -> None:
        """Handle human player's click on board cell (row, col)."""
        if self._ai_pending or self.game.is_game_over():
            return
        if self.game.current_turn != PLAYER_SYMBOL:
            return
        if not self.game.make_move(row, col, PLAYER_SYMBOL):
            return

        self.refresh_board()

        if self.game.is_game_over():
            self._handle_game_over()
            return

        # Schedule AI response asynchronously so the UI stays responsive.
        self._ai_pending = True
        self.status_var.set("AI Thinking...")
        self.status_label.configure(fg=COLOR_AI_O)
        self.refresh_board()
        self._ai_after_id = self.root.after(
            AI_THINKING_DELAY_MS,
            self._execute_ai_move,
        )

    def _execute_ai_move(self) -> None:
        """Compute and apply the AI's move after the scheduled UI delay."""
        self._ai_after_id = None
        if self.game.is_game_over():
            self._ai_pending = False
            return

        try:
            difficulty = self.difficulty_var.get()
            if difficulty not in VALID_DIFFICULTIES:
                difficulty = DIFFICULTY_HARD
            move = self.ai.get_move(self.game.get_board_copy(), difficulty=difficulty)
        except Exception as exc:  # pragma: no cover - defensive UI guard
            self._ai_pending = False
            messagebox.showerror("AI Error", f"Failed to compute AI move: {exc}")
            return

        self._ai_pending = False

        if move is not None:
            self.game.make_move(move[0], move[1], AI_SYMBOL)

        self.refresh_board()

        if self.game.is_game_over():
            self._handle_game_over()
            return

        self.status_var.set("Your Turn")
        self.status_label.configure(fg=COLOR_PLAYER_X)

    def _handle_game_over(self) -> None:
        """Highlight winning cells, record score, and present result feedback."""
        self.refresh_board()

        if self.game.winner == PLAYER_SYMBOL:
            result_title = "Victory"
            result_message = "You Win!"
            self.status_var.set(result_message)
            self.status_label.configure(fg=COLOR_PLAYER_X)
        elif self.game.winner == AI_SYMBOL:
            result_title = "Game Over"
            result_message = "AI Wins!"
            self.status_var.set(result_message)
            self.status_label.configure(fg=COLOR_AI_O)
        else:
            result_title = "Draw"
            result_message = "It's a Draw!"
            self.status_var.set(result_message)
            self.status_label.configure(fg=COLOR_DRAW)

        try:
            self.score_manager.record_result(self.game.winner)
        except Exception as exc:  # pragma: no cover - defensive UI guard
            messagebox.showwarning("Score Error", f"Could not save score: {exc}")

        self.update_scoreboard()

        if self.show_result_popup:
            self._popup_after_id = self.root.after(
                120,
                lambda: self._show_result_dialog(result_title, result_message),
            )

    def _show_result_dialog(self, title: str, message: str) -> None:
        """Display the end-of-match result popup after the board updates."""
        self._popup_after_id = None
        if not self.root.winfo_exists():
            return
        difficulty = self.difficulty_var.get()
        messagebox.showinfo(
            title,
            f"{message}\n\nDifficulty: {difficulty}\n"
            f"Click 'New Game' to play another round.",
        )

    def refresh_board(self) -> None:
        """Synchronize the 3x3 Tkinter buttons with the current game state."""
        winning_cells = set(self.game.winning_line or ())
        game_finished = self.game.is_game_over()

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                cell_value = self.game.board[row][col]
                button = self.board_buttons[row][col]
                is_win_cell = (row, col) in winning_cells

                bg_color = BG_WIN_CELL if is_win_cell else BG_CELL

                if cell_value == PLAYER_SYMBOL:
                    fg_color = COLOR_PLAYER_X
                    state = tk.DISABLED
                    cursor = "arrow"
                elif cell_value == AI_SYMBOL:
                    fg_color = COLOR_AI_O
                    state = tk.DISABLED
                    cursor = "arrow"
                else:
                    fg_color = COLOR_TEXT
                    if game_finished or self._ai_pending:
                        state = tk.DISABLED
                        cursor = "arrow"
                    else:
                        state = tk.NORMAL
                        cursor = "hand2"

                button.configure(
                    text=cell_value,
                    bg=bg_color,
                    fg=fg_color,
                    disabledforeground=fg_color,
                    state=state,
                    cursor=cursor,
                )

    def update_scoreboard(self) -> None:
        """Refresh all scoreboard labels from ScoreManager statistics."""
        stats = self.score_manager.get_statistics()
        for key, label in self.score_value_labels.items():
            label.configure(text=str(stats[key]))

        self.win_rate_var.set(
            f"Player Win: {stats['player_win_percentage']:.1f}%  |  "
            f"AI Win: {stats['ai_win_percentage']:.1f}%"
        )

    def _cancel_pending_timers(self) -> None:
        """Cancel any scheduled AI move or popup callbacks cleanly."""
        if self._ai_after_id is not None:
            self.root.after_cancel(self._ai_after_id)
            self._ai_after_id = None
        if self._popup_after_id is not None:
            self.root.after_cancel(self._popup_after_id)
            self._popup_after_id = None
        self._ai_pending = False

    def on_new_game(self) -> None:
        """Start a fresh round by resetting the board while preserving scores."""
        self._cancel_pending_timers()
        self.game.reset(starting_player=PLAYER_SYMBOL)
        self.status_var.set("Your Turn")
        self.status_label.configure(fg=COLOR_PLAYER_X)
        self.refresh_board()

    def on_reset_scores(self) -> None:
        """Reset all persisted statistics after explicit user confirmation."""
        confirmed = messagebox.askyesno(
            "Reset Scores",
            "Are you sure you want to reset all game statistics to zero?",
        )
        if not confirmed:
            return

        self.score_manager.reset_scores()
        self.update_scoreboard()

    def on_exit_game(self) -> None:
        """Confirm exit with the user and shut down the application cleanly."""
        confirmed = messagebox.askyesno(
            "Exit Game",
            "Are you sure you want to exit AI-Based Tic-Tac-Toe?",
        )
        if not confirmed:
            return

        self._cancel_pending_timers()
        self.root.destroy()


def get_recommended_difficulty_constants() -> tuple[str, str, str]:
    """Return the supported difficulty levels for external inspection/testing."""
    return (DIFFICULTY_EASY, DIFFICULTY_MEDIUM, DIFFICULTY_HARD)
