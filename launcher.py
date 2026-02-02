"""
Arcade Collection - Main Launcher
A collection of classic arcade games with leaderboards.
"""

import tkinter as tk
from tkinter import ttk, messagebox


class ArcadeLauncher:
    """Main launcher for the arcade game collection."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Arcade Collection")
        self.root.resizable(False, False)

        # Window size and position
        window_width = 800
        window_height = 600
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        # Colors
        self.bg_color = "#0a0a1a"
        self.accent_color = "#00f5ff"
        self.text_color = "#ffffff"
        self.hover_color = "#1a1a3e"

        self.root.configure(bg=self.bg_color)

        # Games configuration
        self.games = [
            {
                "id": "snake",
                "name": "Snake",
                "description": "Eat food, grow longer, don't hit yourself!",
                "emoji": "🐍",
                "color": "#4a8c3f",
                "has_leaderboard": True
            },
            {
                "id": "tetris",
                "name": "Tetris",
                "description": "Stack blocks and clear lines!",
                "emoji": "🧱",
                "color": "#00f5ff",
                "has_leaderboard": True
            },
            {
                "id": "flappy_bird",
                "name": "Flappy Bird",
                "description": "Tap to flap through the pipes!",
                "emoji": "🐦",
                "color": "#F4D03F",
                "has_leaderboard": True
            },
            {
                "id": "space_invaders",
                "name": "Space Invaders",
                "description": "Defend Earth from alien invasion!",
                "emoji": "👾",
                "color": "#ff6b6b",
                "has_leaderboard": True
            },
            {
                "id": "missile_command",
                "name": "Missile Command",
                "description": "Protect your cities from missiles!",
                "emoji": "🚀",
                "color": "#FFD700",
                "has_leaderboard": True
            },
            {
                "id": "pong",
                "name": "Online Pong",
                "description": "Classic 2-player pong over network!",
                "emoji": "🏓",
                "color": "#00ff88",
                "has_leaderboard": False
            }
        ]

        self._create_ui()

    def _create_ui(self):
        """Create the main launcher UI."""
        # Main container
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)

        # Title
        title_frame = tk.Frame(main_frame, bg=self.bg_color)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            title_frame,
            text="🎮 ARCADE COLLECTION 🎮",
            font=("Arial", 32, "bold"),
            fg=self.accent_color,
            bg=self.bg_color
        ).pack()

        tk.Label(
            title_frame,
            text="Select a game to play",
            font=("Arial", 14),
            fg="#888888",
            bg=self.bg_color
        ).pack(pady=(5, 0))

        # Separator
        separator = tk.Frame(main_frame, height=2, bg=self.accent_color)
        separator.pack(fill=tk.X, pady=20)

        # Games grid
        games_frame = tk.Frame(main_frame, bg=self.bg_color)
        games_frame.pack(fill=tk.BOTH, expand=True)

        # Create 2 columns x 3 rows grid
        for i, game in enumerate(self.games):
            row = i // 2
            col = i % 2

            game_card = self._create_game_card(games_frame, game)
            game_card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")

        # Configure grid weights
        games_frame.grid_columnconfigure(0, weight=1)
        games_frame.grid_columnconfigure(1, weight=1)
        for i in range(3):
            games_frame.grid_rowconfigure(i, weight=1)

        # Footer
        footer_frame = tk.Frame(main_frame, bg=self.bg_color)
        footer_frame.pack(fill=tk.X, pady=(20, 0))

        tk.Label(
            footer_frame,
            text="Press ESC in any game to return to this menu",
            font=("Arial", 10),
            fg="#666666",
            bg=self.bg_color
        ).pack(side=tk.LEFT)

        # View All Leaderboards button
        tk.Button(
            footer_frame,
            text="📊 All Leaderboards",
            command=self._show_all_leaderboards,
            font=("Arial", 10),
            bg="#2a2a4e",
            fg=self.text_color,
            cursor="hand2",
            relief=tk.FLAT,
            padx=15,
            pady=5
        ).pack(side=tk.RIGHT)

        # Quit button
        tk.Button(
            footer_frame,
            text="Quit",
            command=self.root.quit,
            font=("Arial", 10),
            bg="#661111",
            fg=self.text_color,
            cursor="hand2",
            relief=tk.FLAT,
            padx=15,
            pady=5
        ).pack(side=tk.RIGHT, padx=(0, 10))

    def _create_game_card(self, parent, game):
        """Create a clickable game card."""
        card = tk.Frame(
            parent,
            bg="#1a1a2e",
            cursor="hand2",
            relief=tk.RAISED,
            bd=2
        )

        # Content frame
        content = tk.Frame(card, bg="#1a1a2e")
        content.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Emoji and name row
        header = tk.Frame(content, bg="#1a1a2e")
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text=game["emoji"],
            font=("Arial", 28),
            bg="#1a1a2e"
        ).pack(side=tk.LEFT)

        tk.Label(
            header,
            text=game["name"],
            font=("Arial", 18, "bold"),
            fg=game["color"],
            bg="#1a1a2e"
        ).pack(side=tk.LEFT, padx=(10, 0))

        # Leaderboard indicator
        if game["has_leaderboard"]:
            tk.Label(
                header,
                text="🏆",
                font=("Arial", 14),
                bg="#1a1a2e"
            ).pack(side=tk.RIGHT)

        # Description
        tk.Label(
            content,
            text=game["description"],
            font=("Arial", 11),
            fg="#aaaaaa",
            bg="#1a1a2e",
            wraplength=280,
            justify=tk.LEFT
        ).pack(fill=tk.X, pady=(10, 0), anchor="w")

        # High score display for games with leaderboards
        if game["has_leaderboard"]:
            try:
                from leaderboard import get_leaderboard
                lb = get_leaderboard()
                high_score = lb.get_high_score(game["id"])
                if high_score:
                    tk.Label(
                        content,
                        text=f"High Score: {high_score}",
                        font=("Arial", 10, "bold"),
                        fg="#FFD700",
                        bg="#1a1a2e"
                    ).pack(fill=tk.X, pady=(5, 0), anchor="w")
            except:
                pass

        # Bind click events
        def on_click(event, g=game):
            self._launch_game(g)

        def on_enter(event):
            card.configure(bg=game["color"])
            content.configure(bg="#2a2a4e")
            for child in content.winfo_children():
                try:
                    child.configure(bg="#2a2a4e")
                    for subchild in child.winfo_children():
                        try:
                            subchild.configure(bg="#2a2a4e")
                        except:
                            pass
                except:
                    pass

        def on_leave(event):
            card.configure(bg="#1a1a2e")
            content.configure(bg="#1a1a2e")
            for child in content.winfo_children():
                try:
                    child.configure(bg="#1a1a2e")
                    for subchild in child.winfo_children():
                        try:
                            subchild.configure(bg="#1a1a2e")
                        except:
                            pass
                except:
                    pass

        card.bind("<Button-1>", on_click)
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        content.bind("<Button-1>", on_click)

        # Bind all children
        for child in content.winfo_children():
            child.bind("<Button-1>", on_click)
            for subchild in child.winfo_children():
                subchild.bind("<Button-1>", on_click)

        return card

    def _launch_game(self, game):
        """Launch the selected game."""
        self.root.withdraw()  # Hide the launcher

        try:
            if game["id"] == "snake":
                self._run_snake()
            elif game["id"] == "tetris":
                self._run_tetris()
            elif game["id"] == "flappy_bird":
                self._run_flappy_bird()
            elif game["id"] == "space_invaders":
                self._run_space_invaders()
            elif game["id"] == "missile_command":
                self._run_missile_command()
            elif game["id"] == "pong":
                self._run_pong()
        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to launch game: {e}")
            self._return_to_menu()

    def _create_game_end_handler(self, game_id, game_window):
        """Create a handler for game end events with leaderboard integration."""
        from game_wrapper import GameEndHandler
        handler = GameEndHandler(game_id, self._return_to_menu)

        def on_score(score):
            handler.handle_game_end(game_window, score)

        return on_score

    def _run_snake(self):
        """Run the Snake game."""
        from snake_game import SnakeGame

        game = SnakeGame()

        # Set up leaderboard callback
        handler = self._create_game_end_handler("snake", game.window)
        game.set_game_over_callback(handler)

        # Bind escape to return to menu
        game.window.bind("<Escape>", lambda e: self._close_game_window(game.window))
        game.window.protocol("WM_DELETE_WINDOW", lambda: self._close_game_window(game.window))

        game.run()

    def _run_tetris(self):
        """Run the Tetris game."""
        from tetris import Tetris

        game = Tetris()

        # Set up leaderboard callback
        handler = self._create_game_end_handler("tetris", game.window)
        game.set_game_over_callback(handler)

        # Bind escape to return to menu
        game.window.bind("<Escape>", lambda e: self._close_game_window(game.window))
        game.window.protocol("WM_DELETE_WINDOW", lambda: self._close_game_window(game.window))

        game.window.mainloop()

    def _run_flappy_bird(self):
        """Run the Flappy Bird game."""
        # FlappyBird starts mainloop in __init__, so we need a workaround
        import flappy_bird

        # Store original __init__
        original_init = flappy_bird.FlappyBird.__init__
        launcher = self

        def patched_init(self):
            self.window = tk.Tk()
            self.window.title("Flappy Bird")
            self.window.resizable(False, False)

            # Constants
            self.WIDTH = 400
            self.HEIGHT = 600
            self.GRAVITY = 0.5
            self.JUMP_STRENGTH = -10
            self.PIPE_WIDTH = 60
            self.PIPE_GAP = 180
            self.PIPE_SPEED = 3
            self.BIRD_SIZE = 30

            # Colors
            self.SKY_COLOR = "#87CEEB"
            self.GROUND_COLOR = "#8B4513"
            self.PIPE_COLOR = "#228B22"
            self.PIPE_HIGHLIGHT = "#32CD32"
            self.PIPE_SHADOW = "#006400"

            # Canvas
            self.canvas = tk.Canvas(
                self.window, width=self.WIDTH, height=self.HEIGHT,
                bg=self.SKY_COLOR, highlightthickness=0
            )
            self.canvas.pack()

            # State
            self.bird_y = self.HEIGHT // 2
            self.bird_velocity = 0
            self.pipes = []
            self.score = 0
            self.high_score = 0
            self.game_active = False
            self.game_over = False
            self.frame_count = 0
            self.wing_up = True
            self.wing_timer = 0

            # Clouds
            import random
            self.clouds = []
            for _ in range(5):
                self.clouds.append({
                    'x': random.randint(0, self.WIDTH),
                    'y': random.randint(50, 200),
                    'size': random.randint(30, 60),
                    'speed': random.uniform(0.3, 0.8)
                })

            self.ground_offset = 0

            # Bindings
            self.window.bind("<space>", self.flap)
            self.window.bind("<Up>", self.flap)
            self.window.bind("<Button-1>", self.flap)
            self.window.bind("<Return>", self.restart_game)
            self.window.bind("<Escape>", lambda e: launcher._close_game_window(self.window))

            self.window.protocol("WM_DELETE_WINDOW", lambda: launcher._close_game_window(self.window))

            # Set up leaderboard callback
            handler = launcher._create_game_end_handler("flappy_bird", self.window)
            self.set_game_over_callback(handler)

            self.draw_start_screen()

            # Start mainloop
            self.window.mainloop()

        # Patch and run
        flappy_bird.FlappyBird.__init__ = patched_init
        try:
            flappy_bird.FlappyBird()
        finally:
            flappy_bird.FlappyBird.__init__ = original_init

    def _run_space_invaders(self):
        """Run the Space Invaders game."""
        from space_invaders import SpaceInvaders

        game = SpaceInvaders.__new__(SpaceInvaders)
        launcher = self

        # Initialize manually (copy from original __init__ but without mainloop)
        game.window = tk.Tk()
        game.window.title("Space Invaders")
        game.window.resizable(False, False)

        game.width = 800
        game.height = 600
        game.player_speed = 15
        game.bullet_speed = 10
        game.enemy_bullet_speed = 5
        game.enemy_speed = 2
        game.enemy_drop = 20

        game.bg_color = "#0a0a1a"
        game.player_color = "#00ff88"
        game.enemy_color = "#ff6b6b"
        game.bullet_color = "#ffff00"
        game.enemy_bullet_color = "#ff4444"
        game.text_color = "#ffffff"
        game.shield_color = "#00aaff"

        game.powerup_types = {
            "rapid_fire": {"color": "#ff00ff", "symbol": "R", "duration": 300},
            "shield": {"color": "#00ffff", "symbol": "S", "duration": 200},
            "multi_shot": {"color": "#ffaa00", "symbol": "M", "duration": 250},
            "extra_life": {"color": "#00ff00", "symbol": "+", "duration": 0},
            "slow_enemies": {"color": "#aaaaff", "symbol": "E", "duration": 200}
        }

        game.canvas = tk.Canvas(
            game.window, width=game.width, height=game.height,
            bg=game.bg_color, highlightthickness=0
        )
        game.canvas.pack()

        game.info_frame = tk.Frame(game.window, bg=game.bg_color)
        game.info_frame.pack(fill=tk.X)

        game.score_label = tk.Label(
            game.info_frame, text="Score: 0",
            font=("Arial", 14, "bold"), fg=game.text_color, bg=game.bg_color
        )
        game.score_label.pack(side=tk.LEFT, padx=20)

        game.lives_label = tk.Label(
            game.info_frame, text="Lives: 3",
            font=("Arial", 14, "bold"), fg=game.text_color, bg=game.bg_color
        )
        game.lives_label.pack(side=tk.RIGHT, padx=20)

        game.level_label = tk.Label(
            game.info_frame, text="Level: 1",
            font=("Arial", 14, "bold"), fg=game.text_color, bg=game.bg_color
        )
        game.level_label.pack(side=tk.LEFT, padx=20)

        game.powerup_label = tk.Label(
            game.info_frame, text="",
            font=("Arial", 12, "bold"), fg="#ff00ff", bg=game.bg_color
        )
        game.powerup_label.pack(side=tk.LEFT, padx=20)

        game.keys = {"Left": False, "Right": False, "space": False}

        game.window.bind("<KeyPress-Left>", lambda e: game.key_press("Left"))
        game.window.bind("<KeyRelease-Left>", lambda e: game.key_release("Left"))
        game.window.bind("<KeyPress-Right>", lambda e: game.key_press("Right"))
        game.window.bind("<KeyRelease-Right>", lambda e: game.key_release("Right"))
        game.window.bind("<KeyPress-a>", lambda e: game.key_press("Left"))
        game.window.bind("<KeyRelease-a>", lambda e: game.key_release("Left"))
        game.window.bind("<KeyPress-d>", lambda e: game.key_press("Right"))
        game.window.bind("<KeyRelease-d>", lambda e: game.key_release("Right"))
        game.window.bind("<KeyPress-space>", lambda e: game.shoot())
        game.window.bind("<KeyPress-Return>", lambda e: game.restart_game())
        game.window.bind("<Escape>", lambda e: launcher._close_game_window(game.window))

        game.window.protocol("WM_DELETE_WINDOW", lambda: launcher._close_game_window(game.window))

        # Set up leaderboard callback
        handler = launcher._create_game_end_handler("space_invaders", game.window)
        game.set_game_over_callback(handler)

        game.reset_game()
        game.game_loop()

        game.window.mainloop()

    def _run_missile_command(self):
        """Run the Missile Command game."""
        from missile_command import MissileCommand
        import random

        launcher = self

        game = MissileCommand.__new__(MissileCommand)

        game.window = tk.Tk()
        game.window.title("Missile Command")
        game.window.resizable(False, False)
        game.window.configure(bg="#000000")

        game.WIDTH = 800
        game.HEIGHT = 600
        game.GROUND_HEIGHT = 80

        game.SKY_COLOR = "#000020"
        game.GROUND_COLOR = "#8B4513"
        game.CITY_COLOR = "#00BFFF"
        game.BATTERY_COLOR = "#FFD700"
        game.MISSILE_COLOR = "#FF0000"
        game.COUNTER_MISSILE_COLOR = "#00FF00"
        game.EXPLOSION_COLORS = ["#FFFFFF", "#FFFF00", "#FFA500", "#FF4500", "#FF0000"]

        game.canvas = tk.Canvas(
            game.window, width=game.WIDTH, height=game.HEIGHT,
            bg=game.SKY_COLOR, highlightthickness=0, cursor="crosshair"
        )
        game.canvas.pack()

        game.score = 0
        game.level = 1
        game.lives = 3
        game.game_active = False
        game.game_over = False
        game.level_complete = False
        game.missiles_remaining = 30

        game.cities = []
        game.city_positions = [80, 160, 240, 560, 640, 720]

        game.batteries = []
        game.battery_positions = [50, 400, 750]
        game.battery_ammo = [10, 10, 10]

        game.enemy_missiles = []
        game.enemy_missile_speed = 1.0

        game.counter_missiles = []
        game.counter_missile_speed = 8

        game.explosions = []
        game.trails = []

        game.spawn_timer = 0
        game.spawn_interval = 120
        game.missiles_to_spawn = 10
        game.missiles_spawned = 0

        game.stars = []
        for _ in range(100):
            x = random.randint(0, game.WIDTH)
            y = random.randint(0, game.HEIGHT - game.GROUND_HEIGHT - 100)
            size = random.choice([1, 1, 1, 2])
            game.stars.append((x, y, size))

        game.canvas.bind("<Button-1>", game.fire_missile)
        game.canvas.bind("<Button-3>", game.fire_missile_right)
        game.window.bind("<Return>", game.start_game)
        game.window.bind("<space>", game.start_game)
        game.window.bind("<Escape>", lambda e: launcher._close_game_window(game.window))

        game.window.protocol("WM_DELETE_WINDOW", lambda: launcher._close_game_window(game.window))

        # Set up leaderboard callback
        handler = launcher._create_game_end_handler("missile_command", game.window)
        game.set_game_over_callback(handler)

        game.draw_start_screen()

        game.window.mainloop()

    def _run_pong(self):
        """Run Online Pong (no leaderboard)."""
        from online_pong import PongClient

        launcher = self

        # Create a modified client that returns to menu on close
        original_on_close = PongClient.on_close

        def patched_on_close(self):
            original_on_close(self)
            launcher._return_to_menu()

        PongClient.on_close = patched_on_close

        try:
            PongClient()
        finally:
            PongClient.on_close = original_on_close

    def _close_game_window(self, window):
        """Close a game window and return to menu."""
        try:
            window.destroy()
        except:
            pass
        self._return_to_menu()

    def _return_to_menu(self):
        """Return to the main menu."""
        try:
            # Refresh the launcher to update high scores
            self.root.deiconify()
            # Recreate UI to refresh high scores
            for widget in self.root.winfo_children():
                widget.destroy()
            self._create_ui()
        except tk.TclError:
            # Window was destroyed, create new launcher
            self.__init__()
            self.run()

    def _show_all_leaderboards(self):
        """Show leaderboards for all games."""
        try:
            from leaderboard import get_leaderboard
            lb = get_leaderboard()
        except ImportError:
            messagebox.showinfo("Info", "Leaderboard system not available")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("All Leaderboards")
        dialog.transient(self.root)
        dialog.grab_set()

        window_width = 600
        window_height = 500
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        dialog.geometry(f"{window_width}x{window_height}+{x}+{y}")
        dialog.configure(bg="#1a1a2e")

        tk.Label(
            dialog,
            text="🏆 All Leaderboards 🏆",
            font=("Arial", 20, "bold"),
            fg="#FFD700",
            bg="#1a1a2e"
        ).pack(pady=15)

        # Create notebook for tabs
        style = ttk.Style()
        style.theme_use('default')
        style.configure('TNotebook', background='#1a1a2e')
        style.configure('TNotebook.Tab', background='#2a2a4e', foreground='white', padding=[10, 5])
        style.map('TNotebook.Tab', background=[('selected', '#00f5ff')])

        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        game_names = {
            'snake': 'Snake',
            'tetris': 'Tetris',
            'flappy_bird': 'Flappy Bird',
            'space_invaders': 'Space Invaders',
            'missile_command': 'Missile Command'
        }

        for game_id, game_name in game_names.items():
            frame = tk.Frame(notebook, bg="#0f0f1a")
            notebook.add(frame, text=game_name)

            scores = lb.get_scores(game_id)

            if not scores:
                tk.Label(
                    frame,
                    text="No scores yet!",
                    font=("Arial", 14),
                    fg="#888888",
                    bg="#0f0f1a"
                ).pack(pady=50)
            else:
                # Header
                header = tk.Frame(frame, bg="#2a2a4e")
                header.pack(fill=tk.X, padx=5, pady=5)
                tk.Label(header, text="Rank", font=("Arial", 11, "bold"), fg="#00f5ff", bg="#2a2a4e", width=8).pack(side=tk.LEFT)
                tk.Label(header, text="Name", font=("Arial", 11, "bold"), fg="#00f5ff", bg="#2a2a4e", width=15).pack(side=tk.LEFT)
                tk.Label(header, text="Score", font=("Arial", 11, "bold"), fg="#00f5ff", bg="#2a2a4e", width=12).pack(side=tk.LEFT)
                tk.Label(header, text="Date", font=("Arial", 11, "bold"), fg="#00f5ff", bg="#2a2a4e", width=12).pack(side=tk.LEFT)

                for i, (name, score, date) in enumerate(scores[:10]):
                    row_bg = "#1a1a3e" if i % 2 == 0 else "#0f0f1a"
                    row = tk.Frame(frame, bg=row_bg)
                    row.pack(fill=tk.X, padx=5)

                    rank = str(i + 1)
                    if i == 0: rank = "🥇"
                    elif i == 1: rank = "🥈"
                    elif i == 2: rank = "🥉"

                    tk.Label(row, text=rank, font=("Arial", 10), fg="white", bg=row_bg, width=8).pack(side=tk.LEFT, pady=2)
                    tk.Label(row, text=name, font=("Arial", 10), fg="white", bg=row_bg, width=15).pack(side=tk.LEFT, pady=2)
                    tk.Label(row, text=str(score), font=("Arial", 10, "bold"), fg="#FFD700", bg=row_bg, width=12).pack(side=tk.LEFT, pady=2)
                    date_short = date.split(' ')[0] if date else ''
                    tk.Label(row, text=date_short, font=("Arial", 9), fg="#888888", bg=row_bg, width=12).pack(side=tk.LEFT, pady=2)

        tk.Button(
            dialog,
            text="Close",
            command=dialog.destroy,
            font=("Arial", 11),
            bg="#2a2a4e",
            fg="white",
            cursor="hand2",
            width=10
        ).pack(pady=15)

    def run(self):
        """Start the launcher."""
        self.root.mainloop()


def main():
    """Main entry point."""
    launcher = ArcadeLauncher()
    launcher.run()


if __name__ == "__main__":
    main()
