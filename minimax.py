"""Minimax AI engine with Alpha-Beta Pruning for Tic-Tac-Toe.

Provides an unbeatable AI opponent using depth-aware Minimax search with
Alpha-Beta Pruning, along with configurable difficulty levels (Easy, Medium, Hard).
"""

from __future__ import annotations

import math
import random
from typing import Optional

from game_logic import (
    AI_SYMBOL,
    BOARD_SIZE,
    EMPTY_CELL,
    PLAYER_SYMBOL,
    TicTacToeGame,
)

DIFFICULTY_EASY: str = "Easy"
DIFFICULTY_MEDIUM: str = "Medium"
DIFFICULTY_HARD: str = "Hard"
VALID_DIFFICULTIES: tuple[str, ...] = (
    DIFFICULTY_EASY,
    DIFFICULTY_MEDIUM,
    DIFFICULTY_HARD,
)

WIN_SCORE: int = 10
LOSS_SCORE: int = -10
DRAW_SCORE: int = 0


class MinimaxAI:
    """Intelligent Tic-Tac-Toe AI powered by Minimax and Alpha-Beta Pruning."""

    def __init__(
        self,
        ai_symbol: str = AI_SYMBOL,
        player_symbol: str = PLAYER_SYMBOL,
    ) -> None:
        """Initialize the AI engine with configurable AI and player symbols.

        Args:
            ai_symbol: Symbol controlled by the AI ('O' by default).
            player_symbol: Symbol controlled by the human opponent ('X' by default).

        Raises:
            ValueError: If symbols are invalid or identical.
        """
        valid_symbols = (PLAYER_SYMBOL, AI_SYMBOL)
        if ai_symbol not in valid_symbols or player_symbol not in valid_symbols:
            raise ValueError(
                f"Symbols must be {PLAYER_SYMBOL!r} or {AI_SYMBOL!r}. "
                f"Got ai_symbol={ai_symbol!r}, player_symbol={player_symbol!r}."
            )
        if ai_symbol == player_symbol:
            raise ValueError("AI symbol and player symbol must be different.")

        self.ai_symbol: str = ai_symbol
        self.player_symbol: str = player_symbol
        self.nodes_evaluated: int = 0

    @staticmethod
    def _validate_and_copy_board(board: list[list[str]]) -> list[list[str]]:
        """Validate a 3x3 board structure and return an independent copy.

        Raises:
            ValueError: If the board is not a valid 3x3 grid of valid cell values.
        """
        if not isinstance(board, list) or len(board) != BOARD_SIZE:
            raise ValueError(f"Board must be a list of {BOARD_SIZE} rows.")

        valid_cells = (EMPTY_CELL, PLAYER_SYMBOL, AI_SYMBOL)
        copied_board: list[list[str]] = []

        for row in board:
            if not isinstance(row, list) or len(row) != BOARD_SIZE:
                raise ValueError(f"Each board row must be a list of {BOARD_SIZE} cells.")
            for cell in row:
                if cell not in valid_cells:
                    raise ValueError(f"Invalid cell value {cell!r} in board.")
            copied_board.append(row[:])

        return copied_board

    @staticmethod
    def _get_available_moves(board: list[list[str]]) -> list[tuple[int, int]]:
        """Return all empty (row, col) positions on the provided board."""
        return [
            (row, col)
            for row in range(BOARD_SIZE)
            for col in range(BOARD_SIZE)
            if board[row][col] == EMPTY_CELL
        ]

    def evaluate_board(self, board: list[list[str]], depth: int = 0) -> Optional[int]:
        """Evaluate a terminal board state with depth-adjusted scoring.

        Args:
            board: Current 3x3 game board.
            depth: Current recursion depth (used to favor faster wins and
                delay unavoidable losses).

        Returns:
            +10 - depth if the AI wins,
            -10 + depth if the player wins,
            0 if the board is a draw,
            or None if the game is still ongoing.
        """
        winner, _ = TicTacToeGame.check_winner_for_board(board)
        if winner == self.ai_symbol:
            return WIN_SCORE - depth
        if winner == self.player_symbol:
            return LOSS_SCORE + depth
        if TicTacToeGame.is_board_full_for_board(board):
            return DRAW_SCORE
        return None

    def minimax(
        self,
        board: list[list[str]],
        depth: int,
        is_maximizing: bool,
        alpha: float = -math.inf,
        beta: float = math.inf,
    ) -> int:
        """Recursively compute the Minimax score with Alpha-Beta Pruning.

        Args:
            board: 3x3 board state to evaluate.
            depth: Search depth from the root candidate move.
            is_maximizing: True when simulating the AI's turn, False for player's turn.
            alpha: Best guaranteed score found so far for the maximizing player.
            beta: Best guaranteed score found so far for the minimizing player.

        Returns:
            Optimal heuristic integer score for the given board state.
        """
        terminal_score = self.evaluate_board(board, depth)
        if terminal_score is not None:
            return terminal_score

        self.nodes_evaluated += 1
        available_moves = self._get_available_moves(board)

        if is_maximizing:
            best_score = -math.inf
            for row, col in available_moves:
                board[row][col] = self.ai_symbol
                score = self.minimax(board, depth + 1, False, alpha, beta)
                board[row][col] = EMPTY_CELL

                if score > best_score:
                    best_score = score
                if best_score > alpha:
                    alpha = best_score
                if beta <= alpha:
                    break
            return int(best_score)

        best_score = math.inf
        for row, col in available_moves:
            board[row][col] = self.player_symbol
            score = self.minimax(board, depth + 1, True, alpha, beta)
            board[row][col] = EMPTY_CELL

            if score < best_score:
                best_score = score
            if best_score < beta:
                beta = best_score
            if beta <= alpha:
                break
        return int(best_score)

    def get_best_move(self, board: list[list[str]]) -> Optional[tuple[int, int]]:
        """Determine the optimal (row, col) move for the AI on the given board.

        Evaluates a safe copy of the board without mutating the caller's board.
        Returns None if the board is already full or has a winner.

        Args:
            board: 3x3 game board.

        Returns:
            Optimal (row, col) move tuple, or None when no legal move exists.

        Raises:
            ValueError: If the provided board structure or cell values are invalid.
        """
        working_board = self._validate_and_copy_board(board)
        if self.evaluate_board(working_board, depth=0) is not None:
            return None

        available_moves = self._get_available_moves(working_board)
        if not available_moves:
            return None

        self.nodes_evaluated = 0
        best_score = -math.inf
        best_move: Optional[tuple[int, int]] = None
        alpha = -math.inf
        beta = math.inf

        for row, col in available_moves:
            working_board[row][col] = self.ai_symbol
            score = self.minimax(working_board, 0, False, alpha, beta)
            working_board[row][col] = EMPTY_CELL

            if score > best_score:
                best_score = score
                best_move = (row, col)
            if best_score > alpha:
                alpha = best_score

        return best_move

    def get_optimal_move(self, board: list[list[str]]) -> Optional[tuple[int, int]]:
        """Alias for get_best_move() providing the optimal (row, col) move."""
        return self.get_best_move(board)

    def get_move(
        self,
        board: list[list[str]],
        difficulty: str = DIFFICULTY_HARD,
    ) -> Optional[tuple[int, int]]:
        """Select an AI move according to the requested difficulty level.

        Args:
            board: 3x3 game board.
            difficulty: One of 'Easy', 'Medium', or 'Hard'.

        Returns:
            A legal (row, col) move tuple, or None if the game is already over.

        Raises:
            ValueError: If difficulty or board is invalid.
        """
        if difficulty not in VALID_DIFFICULTIES:
            raise ValueError(
                f"Invalid difficulty {difficulty!r}. "
                f"Choose from {VALID_DIFFICULTIES}."
            )

        working_board = self._validate_and_copy_board(board)
        if self.evaluate_board(working_board, depth=0) is not None:
            return None

        available_moves = self._get_available_moves(working_board)
        if not available_moves:
            return None

        if difficulty == DIFFICULTY_EASY:
            return random.choice(available_moves)

        if difficulty == DIFFICULTY_MEDIUM:
            if random.random() < 0.5:
                return random.choice(available_moves)
            return self.get_best_move(working_board)

        return self.get_best_move(working_board)
