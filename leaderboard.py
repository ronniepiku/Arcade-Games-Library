"""
Leaderboard management system for the game collection.
Stores and retrieves high scores for each game.
"""

import json
import os
from typing import List, Tuple, Optional
from datetime import datetime


class Leaderboard:
    """Manages leaderboards for all games in the collection."""

    MAX_ENTRIES = 10  # Maximum number of entries per game

    def __init__(self, data_file: str = None):
        """
        Initialize the leaderboard system.

        Args:
            data_file: Path to the leaderboard data file. If None, uses default location.
        """
        if data_file is None:
            # Store in user's app data directory for persistence
            app_data = os.environ.get('APPDATA', os.path.expanduser('~'))
            app_dir = os.path.join(app_data, 'ArcadeCollection')
            os.makedirs(app_dir, exist_ok=True)
            self.data_file = os.path.join(app_dir, 'leaderboards.json')
        else:
            self.data_file = data_file

        self.data = self._load_data()

    def _load_data(self) -> dict:
        """Load leaderboard data from file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}

    def _save_data(self) -> None:
        """Save leaderboard data to file."""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.data, f, indent=2)
        except IOError as e:
            print(f"Warning: Could not save leaderboard data: {e}")

    def get_scores(self, game: str) -> List[Tuple[str, int, str]]:
        """
        Get the leaderboard for a specific game.

        Args:
            game: The game identifier (e.g., 'snake', 'tetris')

        Returns:
            List of tuples (name, score, date) sorted by score descending
        """
        if game not in self.data:
            return []

        scores = self.data[game]
        # Sort by score descending
        scores.sort(key=lambda x: x['score'], reverse=True)
        return [(entry['name'], entry['score'], entry.get('date', '')) for entry in scores]

    def add_score(self, game: str, name: str, score: int) -> int:
        """
        Add a score to the leaderboard.

        Args:
            game: The game identifier
            name: Player name
            score: The score achieved

        Returns:
            The rank position (1-based) if in top 10, or -1 if not
        """
        if game not in self.data:
            self.data[game] = []

        entry = {
            'name': name.strip()[:20] if name else 'Anonymous',  # Limit name length
            'score': score,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M')
        }

        self.data[game].append(entry)

        # Sort by score descending
        self.data[game].sort(key=lambda x: x['score'], reverse=True)

        # Keep only top entries
        self.data[game] = self.data[game][:self.MAX_ENTRIES]

        self._save_data()

        # Find rank of the new entry
        for i, e in enumerate(self.data[game]):
            if e['score'] == score and e['name'] == entry['name'] and e['date'] == entry['date']:
                return i + 1

        return -1

    def is_high_score(self, game: str, score: int) -> bool:
        """
        Check if a score would qualify for the leaderboard.

        Args:
            game: The game identifier
            score: The score to check

        Returns:
            True if the score would make the top 10
        """
        if score <= 0:
            return False

        scores = self.get_scores(game)

        if len(scores) < self.MAX_ENTRIES:
            return True

        # Check if score beats the lowest entry
        return score > scores[-1][1]

    def get_high_score(self, game: str) -> Optional[int]:
        """
        Get the highest score for a game.

        Args:
            game: The game identifier

        Returns:
            The highest score, or None if no scores exist
        """
        scores = self.get_scores(game)
        if scores:
            return scores[0][1]
        return None

    def clear_scores(self, game: str) -> None:
        """
        Clear all scores for a specific game.

        Args:
            game: The game identifier
        """
        if game in self.data:
            del self.data[game]
            self._save_data()

    def clear_all(self) -> None:
        """Clear all leaderboard data."""
        self.data = {}
        self._save_data()


# Global leaderboard instance
_leaderboard = None


def get_leaderboard() -> Leaderboard:
    """Get the global leaderboard instance."""
    global _leaderboard
    if _leaderboard is None:
        _leaderboard = Leaderboard()
    return _leaderboard
