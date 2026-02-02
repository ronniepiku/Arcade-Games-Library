"""
Game wrapper module - wraps each game to integrate with the launcher and leaderboard system.
"""

import tkinter as tk
from typing import Callable, Optional


class GameEndHandler:
    """Handles game end events, including leaderboard integration."""

    def __init__(self, game_id: str, on_return_to_menu: Callable):
        """
        Initialize the game end handler.

        Args:
            game_id: Identifier for the game (e.g., 'snake', 'tetris')
            on_return_to_menu: Callback function to return to main menu
        """
        self.game_id = game_id
        self.on_return_to_menu = on_return_to_menu
        self.leaderboard = None
        self._import_leaderboard()

    def _import_leaderboard(self):
        """Import leaderboard module."""
        try:
            from leaderboard import get_leaderboard
            self.leaderboard = get_leaderboard()
        except ImportError:
            print("Warning: Leaderboard module not available")

    def handle_game_end(self, window: tk.Tk, score: int, canvas: tk.Canvas = None):
        """
        Handle the end of a game.

        Args:
            window: The game window
            score: Final score achieved
            canvas: Optional canvas for displaying leaderboard
        """
        if self.leaderboard is None:
            return

        # Check if score qualifies for leaderboard
        if self.leaderboard.is_high_score(self.game_id, score):
            # Prompt for name
            name = self._prompt_for_name(window)
            if name:
                self.leaderboard.add_score(self.game_id, name, score)

        # Show leaderboard
        self._show_leaderboard_dialog(window, score)

    def _prompt_for_name(self, parent: tk.Tk) -> Optional[str]:
        """Prompt the user to enter their name."""
        dialog = NameEntryDialog(parent, "High Score!")
        return dialog.result

    def _show_leaderboard_dialog(self, parent: tk.Tk, current_score: int):
        """Show the leaderboard in a dialog."""
        LeaderboardDialog(parent, self.game_id, self.leaderboard, current_score, self.on_return_to_menu)


class NameEntryDialog:
    """Dialog for entering player name after achieving a high score."""

    def __init__(self, parent, title="Enter Your Name"):
        self.result = None

        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Center the dialog
        window_width = 350
        window_height = 200
        screen_width = parent.winfo_screenwidth()
        screen_height = parent.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.dialog.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.dialog.configure(bg="#1a1a2e")
        self.dialog.resizable(False, False)

        # Content
        tk.Label(
            self.dialog,
            text="🎉 Congratulations! 🎉",
            font=("Arial", 18, "bold"),
            fg="#FFD700",
            bg="#1a1a2e"
        ).pack(pady=(20, 10))

        tk.Label(
            self.dialog,
            text="You made the Top 10!",
            font=("Arial", 14),
            fg="#00ff88",
            bg="#1a1a2e"
        ).pack(pady=(0, 10))

        tk.Label(
            self.dialog,
            text="Enter your name:",
            font=("Arial", 12),
            fg="white",
            bg="#1a1a2e"
        ).pack(pady=(10, 5))

        self.entry = tk.Entry(
            self.dialog,
            font=("Arial", 14),
            width=20,
            justify="center"
        )
        self.entry.pack(pady=5)
        self.entry.focus_set()

        btn_frame = tk.Frame(self.dialog, bg="#1a1a2e")
        btn_frame.pack(pady=15)

        tk.Button(
            btn_frame,
            text="Submit",
            command=self._submit,
            font=("Arial", 12),
            bg="#4CAF50",
            fg="white",
            width=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame,
            text="Skip",
            command=self._skip,
            font=("Arial", 12),
            bg="#666666",
            fg="white",
            width=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)

        self.dialog.bind("<Return>", lambda e: self._submit())
        self.dialog.bind("<Escape>", lambda e: self._skip())

        parent.wait_window(self.dialog)

    def _submit(self):
        name = self.entry.get().strip()
        if name:
            self.result = name[:20]  # Limit to 20 characters
        else:
            self.result = "Anonymous"
        self.dialog.destroy()

    def _skip(self):
        self.result = None
        self.dialog.destroy()


class LeaderboardDialog:
    """Dialog for displaying the leaderboard."""

    def __init__(self, parent, game_id: str, leaderboard, current_score: int, on_return_to_menu: Callable):
        self.on_return_to_menu = on_return_to_menu
        self.parent = parent

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Leaderboard")
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Center and size the dialog
        window_width = 450
        window_height = 550
        screen_width = parent.winfo_screenwidth()
        screen_height = parent.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.dialog.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.dialog.configure(bg="#1a1a2e")
        self.dialog.resizable(False, False)

        # Game name mapping
        game_names = {
            'snake': 'Snake',
            'tetris': 'Tetris',
            'flappy_bird': 'Flappy Bird',
            'space_invaders': 'Space Invaders',
            'missile_command': 'Missile Command'
        }
        game_name = game_names.get(game_id, game_id.replace('_', ' ').title())

        # Title
        tk.Label(
            self.dialog,
            text=f"🏆 {game_name} Leaderboard 🏆",
            font=("Arial", 20, "bold"),
            fg="#FFD700",
            bg="#1a1a2e"
        ).pack(pady=(20, 5))

        # Current score display
        tk.Label(
            self.dialog,
            text=f"Your Score: {current_score}",
            font=("Arial", 14),
            fg="#00ff88",
            bg="#1a1a2e"
        ).pack(pady=(5, 15))

        # Leaderboard frame
        lb_frame = tk.Frame(self.dialog, bg="#0f0f1a", bd=2, relief=tk.RIDGE)
        lb_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        # Header
        header_frame = tk.Frame(lb_frame, bg="#2a2a4e")
        header_frame.pack(fill=tk.X, padx=2, pady=2)

        tk.Label(header_frame, text="Rank", font=("Arial", 12, "bold"), fg="#00f5ff", bg="#2a2a4e", width=6).pack(side=tk.LEFT, padx=5)
        tk.Label(header_frame, text="Name", font=("Arial", 12, "bold"), fg="#00f5ff", bg="#2a2a4e", width=15).pack(side=tk.LEFT, padx=5)
        tk.Label(header_frame, text="Score", font=("Arial", 12, "bold"), fg="#00f5ff", bg="#2a2a4e", width=10).pack(side=tk.LEFT, padx=5)
        tk.Label(header_frame, text="Date", font=("Arial", 12, "bold"), fg="#00f5ff", bg="#2a2a4e", width=12).pack(side=tk.LEFT, padx=5)

        # Scores
        scores = leaderboard.get_scores(game_id)

        if not scores:
            tk.Label(
                lb_frame,
                text="No scores yet!\nBe the first to set a record!",
                font=("Arial", 14),
                fg="#888888",
                bg="#0f0f1a"
            ).pack(pady=50)
        else:
            for i, (name, score, date) in enumerate(scores[:10]):
                row_bg = "#1a1a3e" if i % 2 == 0 else "#0f0f1a"

                # Highlight current score
                is_current = (score == current_score)
                row_fg = "#FFD700" if is_current else "white"

                row_frame = tk.Frame(lb_frame, bg=row_bg)
                row_frame.pack(fill=tk.X, padx=2, pady=1)

                # Rank with medal for top 3
                rank_text = str(i + 1)
                if i == 0:
                    rank_text = "🥇"
                elif i == 1:
                    rank_text = "🥈"
                elif i == 2:
                    rank_text = "🥉"

                tk.Label(row_frame, text=rank_text, font=("Arial", 11), fg=row_fg, bg=row_bg, width=6).pack(side=tk.LEFT, padx=5, pady=3)
                tk.Label(row_frame, text=name, font=("Arial", 11), fg=row_fg, bg=row_bg, width=15, anchor="w").pack(side=tk.LEFT, padx=5, pady=3)
                tk.Label(row_frame, text=str(score), font=("Arial", 11, "bold"), fg=row_fg, bg=row_bg, width=10).pack(side=tk.LEFT, padx=5, pady=3)

                # Format date to show just date part
                date_display = date.split(' ')[0] if date else ''
                tk.Label(row_frame, text=date_display, font=("Arial", 10), fg="#888888", bg=row_bg, width=12).pack(side=tk.LEFT, padx=5, pady=3)

        # Fill remaining slots if less than 10
        for i in range(len(scores), 10):
            row_bg = "#1a1a3e" if i % 2 == 0 else "#0f0f1a"
            row_frame = tk.Frame(lb_frame, bg=row_bg)
            row_frame.pack(fill=tk.X, padx=2, pady=1)
            tk.Label(row_frame, text=str(i + 1), font=("Arial", 11), fg="#444444", bg=row_bg, width=6).pack(side=tk.LEFT, padx=5, pady=3)
            tk.Label(row_frame, text="---", font=("Arial", 11), fg="#444444", bg=row_bg, width=15).pack(side=tk.LEFT, padx=5, pady=3)
            tk.Label(row_frame, text="---", font=("Arial", 11), fg="#444444", bg=row_bg, width=10).pack(side=tk.LEFT, padx=5, pady=3)
            tk.Label(row_frame, text="", font=("Arial", 10), fg="#444444", bg=row_bg, width=12).pack(side=tk.LEFT, padx=5, pady=3)

        # Buttons
        btn_frame = tk.Frame(self.dialog, bg="#1a1a2e")
        btn_frame.pack(pady=20)

        tk.Button(
            btn_frame,
            text="Play Again",
            command=self._play_again,
            font=("Arial", 12),
            bg="#4CAF50",
            fg="white",
            width=12,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            btn_frame,
            text="Main Menu",
            command=self._main_menu,
            font=("Arial", 12),
            bg="#2196F3",
            fg="white",
            width=12,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=10)

        self.dialog.bind("<Return>", lambda e: self._play_again())
        self.dialog.bind("<Escape>", lambda e: self._main_menu())
        self.dialog.protocol("WM_DELETE_WINDOW", self._main_menu)

    def _play_again(self):
        self.dialog.destroy()

    def _main_menu(self):
        self.dialog.destroy()
        self.parent.destroy()
        if self.on_return_to_menu:
            self.on_return_to_menu()
