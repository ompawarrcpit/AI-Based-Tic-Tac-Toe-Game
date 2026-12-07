"""Core game logic for the AI-Based Tic-Tac-Toe Game.

This module manages the 3x3 game board, move validation, move execution,
win/draw detection, and overall game state without any UI or AI coupling.
"""

from __future__ import annotations

from typing import Optional

PLAYER_SYMBOL: str = "X"
AI_SYMBOL: str = "O"
EMPTY_CELL: str = ""
BOARD_SIZE: int = 3

# All 8 winning line coordinate triplets: 3 rows, 3 columns, 2 diagonals.
WINNING_COMBINATIONS: tuple[tuple[tuple[int, int], ...], ...] = (
    # Rows
    ((0, 0), (0, 1), (0, 2)),
    ((1, 0), (1, 1), (1, 2)),
    ((2, 0), (2, 1), (2, 2)),
    # Columns
    ((0, 0), (1, 0), (2, 0)),
    ((0, 1), (1, 1), (2, 1)),
    ((0, 2), (1, 2), (2, 2)),
    # Diagonals
    ((0, 0), (1, 1), (2, 2)),
    ((0, 2), (1, 1), (2, 0)),
)


class TicTacToeGame:
    """Manages the state and rules of a 3x3 Tic-Tac-Toe match."""

    def __init__(self, starting_player: str = PLAYER_SYMBOL) -> None:
        """Initialize a new Tic-Tac-Toe game.

        Args:
            starting_player: Symbol that takes the first turn ('X' or 'O').

        Raises:
            ValueError: If starting_player is not 'X' or 'O'.
        """
        self.board: list[list[str]] = []
        self.current_turn: str = PLAYER_SYMBOL
        self.winner: Optional[str] = None
        self.winning_line: Optional[tuple[tuple[int, int], ...]] = None
        self.is_draw: bool = False
        self.game_over: bool = False
        self.reset(starting_player=starting_player)

    def reset(self, starting_player: str = PLAYER_SYMBOL) -> None:
        """Reset the board and all game state flags for a new round.

        Args:
            starting_player: Symbol that takes the first turn ('X' or 'O').

        Raises:
            ValueError: If starting_player is not 'X' or 'O'.
        """
        self._validate_symbol(starting_player)
        self.board = [
            [EMPTY_CELL for _ in range(BOARD_SIZE)]
            for _ in range(BOARD_SIZE)
        ]
        self.current_turn = starting_player
        self.winner = None
        self.winning_line = None
        self.is_draw = False
        self.game_over = False

    @staticmethod
    def _validate_symbol(symbol: str) -> None:
        """Ensure the provided symbol is either PLAYER_SYMBOL or AI_SYMBOL."""
        if symbol not in (PLAYER_SYMBOL, AI_SYMBOL):
            raise ValueError(
                f"Invalid symbol {symbol!r}. Expected {PLAYER_SYMBOL!r} or {AI_SYMBOL!r}."
            )

    @staticmethod
    def _is_valid_coordinate(row: int, col: int) -> bool:
        """Check whether (row, col) are integer indices within the 3x3 board."""
        if isinstance(row, bool) or isinstance(col, bool):
            return False
        if not (isinstance(row, int) and isinstance(col, int)):
            return False
        return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE

    def is_valid_move(self, row: int, col: int) -> bool:
        """Return True if a move at (row, col) is legal in the current state."""
        if self.game_over:
            return False
        if not self._is_valid_coordinate(row, col):
            return False
        return self.board[row][col] == EMPTY_CELL

    def make_move(
        self,
        row: int,
        col: int,
        symbol: Optional[str] = None,
    ) -> bool:
        """Place a symbol on the board and update win/draw/turn state.

        Args:
            row: Target row index (0-2).
            col: Target column index (0-2).
            symbol: Optional explicit symbol ('X' or 'O'). Defaults to current_turn.

        Returns:
            True if the move was executed, False if the move was invalid or
            the game had already ended.

        Raises:
            ValueError: If an explicit symbol is not 'X' or 'O'.
        """
        active_symbol = self.current_turn if symbol is None else symbol
        self._validate_symbol(active_symbol)

        if not self.is_valid_move(row, col):
            return False

        self.board[row][col] = active_symbol

        winner, line = self.check_winner_for_board(self.board)
        if winner is not None:
            self.winner = winner
            self.winning_line = line
            self.is_draw = False
            self.game_over = True
        elif self.is_board_full_for_board(self.board):
            self.winner = None
            self.winning_line = None
            self.is_draw = True
            self.game_over = True
        else:
            self.current_turn = (
                AI_SYMBOL if active_symbol == PLAYER_SYMBOL else PLAYER_SYMBOL
            )

        return True

    def get_available_moves(self) -> list[tuple[int, int]]:
        """Return a list of empty (row, col) coordinates, or [] if game is over."""
        if self.game_over:
            return []
        return [
            (row, col)
            for row in range(BOARD_SIZE)
            for col in range(BOARD_SIZE)
            if self.board[row][col] == EMPTY_CELL
        ]

    def get_board_copy(self) -> list[list[str]]:
        """Return a shallow-independent 3x3 copy of the current board."""
        return [row[:] for row in self.board]

    def check_winner(self) -> Optional[str]:
        """Return the winning symbol ('X' or 'O') if one exists, else None."""
        winner, _ = self.check_winner_for_board(self.board)
        return winner

    def check_draw(self) -> bool:
        """Return True when the board is full and neither player has won."""
        winner, _ = self.check_winner_for_board(self.board)
        return winner is None and self.is_board_full_for_board(self.board)

    def is_game_over(self) -> bool:
        """Return True if the match has ended in a win or a draw."""
        return self.game_over

    @staticmethod
    def check_winner_for_board(
        board: list[list[str]],
    ) -> tuple[Optional[str], Optional[tuple[tuple[int, int], ...]]]:
        """Evaluate any 3x3 board and return (winner_symbol, winning_line).

        Args:
            board: A 3x3 nested list representing cell contents.

        Returns:
            A tuple of (winner, winning_line) when a 3-in-a-row exists, or
            (None, None) otherwise.
        """
        for combination in WINNING_COMBINATIONS:
            (r1, c1), (r2, c2), (r3, c3) = combination
            first_cell = board[r1][c1]
            if (
                first_cell != EMPTY_CELL
                and first_cell == board[r2][c2] == board[r3][c3]
            ):
                return first_cell, combination
        return None, None

    @staticmethod
    def is_board_full_for_board(board: list[list[str]]) -> bool:
        """Return True if every cell in the provided 3x3 board is occupied."""
        return all(
            cell != EMPTY_CELL
            for row in board
            for cell in row
        )
