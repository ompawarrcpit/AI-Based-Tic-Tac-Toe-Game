"""Persistent JSON score management for the AI-Based Tic-Tac-Toe Game.

Reads, updates, validates, and persists match statistics in data/scores.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from game_logic import AI_SYMBOL, PLAYER_SYMBOL

DEFAULT_SCORES_PATH: Path = Path(__file__).resolve().parent / "data" / "scores.json"
SCORE_KEYS: tuple[str, ...] = ("total_games", "player_wins", "ai_wins", "draws")


class ScoreManager:
    """Manages loading, updating, and persisting game statistics in JSON."""

    def __init__(self, filepath: Optional[Path | str] = None) -> None:
        """Initialize the ScoreManager and load existing scores from disk.

        Args:
            filepath: Optional custom path to the JSON file. Defaults to
                data/scores.json inside the project directory.
        """
        self.filepath: Path = (
            Path(filepath) if filepath is not None else DEFAULT_SCORES_PATH
        )
        self.scores: dict[str, int] = self._default_scores()
        self.load_scores()

    @staticmethod
    def _default_scores() -> dict[str, int]:
        """Return a fresh dictionary with all score counters set to zero."""
        return {key: 0 for key in SCORE_KEYS}

    @staticmethod
    def _sanitize_scores(raw_data: object) -> tuple[dict[str, int], bool]:
        """Validate loaded JSON data and return (clean_scores, was_repaired).

        Ensures the exact four expected keys exist and hold non-negative ints.
        """
        if not isinstance(raw_data, dict):
            return ScoreManager._default_scores(), True

        clean: dict[str, int] = {}
        repaired = set(raw_data.keys()) != set(SCORE_KEYS)

        for key in SCORE_KEYS:
            value = raw_data.get(key)
            if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
                clean[key] = value
            else:
                clean[key] = 0
                repaired = True

        # Keep total_games aligned if individual outcome counts exceed or mismatch it.
        expected_total = clean["player_wins"] + clean["ai_wins"] + clean["draws"]
        if clean["total_games"] != expected_total:
            clean["total_games"] = expected_total
            repaired = True

        return clean, repaired

    def load_scores(self) -> dict[str, int]:
        """Load scores from JSON, recovering gracefully if missing or corrupted.

        Returns:
            A copy of the loaded (or initialized) scores dictionary.
        """
        if not self.filepath.exists():
            self.scores = self._default_scores()
            self.save_scores()
            return dict(self.scores)

        try:
            content = self.filepath.read_text(encoding="utf-8")
            if not content.strip():
                raise ValueError("Score file is empty.")
            raw_data = json.loads(content)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
            self.scores = self._default_scores()
            self.save_scores()
            return dict(self.scores)

        clean_scores, was_repaired = self._sanitize_scores(raw_data)
        self.scores = clean_scores
        if was_repaired:
            self.save_scores()

        return dict(self.scores)

    def save_scores(self) -> bool:
        """Persist current scores to the JSON file.

        Returns:
            True if saving succeeded, False if an OS error occurred.
        """
        try:
            self.filepath.parent.mkdir(parents=True, exist_ok=True)
            serialized = json.dumps(self.scores, indent=2) + "\n"
            self.filepath.write_text(serialized, encoding="utf-8")
            return True
        except OSError:
            return False

    def record_result(self, winner: Optional[str]) -> dict[str, int]:
        """Record the outcome of a finished game and save it immediately.

        Args:
            winner: 'X' for player win, 'O' for AI win, or None for a draw.

        Returns:
            A copy of the updated scores dictionary.

        Raises:
            ValueError: If winner is not 'X', 'O', or None.
        """
        if winner == PLAYER_SYMBOL:
            self.scores["player_wins"] += 1
        elif winner == AI_SYMBOL:
            self.scores["ai_wins"] += 1
        elif winner is None:
            self.scores["draws"] += 1
        else:
            raise ValueError(
                f"Invalid game result {winner!r}. "
                f"Expected {PLAYER_SYMBOL!r}, {AI_SYMBOL!r}, or None."
            )

        self.scores["total_games"] += 1
        self.save_scores()
        return dict(self.scores)

    def reset_scores(self) -> dict[str, int]:
        """Reset all tracked scores to zero and persist to disk."""
        self.scores = self._default_scores()
        self.save_scores()
        return dict(self.scores)

    @property
    def total_games(self) -> int:
        """Total number of completed games."""
        return self.scores["total_games"]

    @property
    def player_wins(self) -> int:
        """Total number of games won by the human player."""
        return self.scores["player_wins"]

    @property
    def ai_wins(self) -> int:
        """Total number of games won by the AI."""
        return self.scores["ai_wins"]

    @property
    def draws(self) -> int:
        """Total number of drawn games."""
        return self.scores["draws"]

    @property
    def player_win_percentage(self) -> float:
        """Percentage of total games won by the player (0.0 to 100.0)."""
        if self.total_games == 0:
            return 0.0
        return round((self.player_wins / self.total_games) * 100.0, 2)

    @property
    def ai_win_percentage(self) -> float:
        """Percentage of total games won by the AI (0.0 to 100.0)."""
        if self.total_games == 0:
            return 0.0
        return round((self.ai_wins / self.total_games) * 100.0, 2)

    def get_statistics(self) -> dict[str, int | float]:
        """Return full score metrics including derived win percentages."""
        return {
            "total_games": self.total_games,
            "player_wins": self.player_wins,
            "ai_wins": self.ai_wins,
            "draws": self.draws,
            "player_win_percentage": self.player_win_percentage,
            "ai_win_percentage": self.ai_win_percentage,
        }
