import tkinter as tk
import random

class Tetris:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Tetris")
        self.window.resizable(False, False)
        self.window.configure(bg="#1a1a2e")

        # Game constants
        self.COLS = 10
        self.ROWS = 20
        self.CELL_SIZE = 30
        self.WIDTH = self.COLS * self.CELL_SIZE
        self.HEIGHT = self.ROWS * self.CELL_SIZE

        # Tetromino shapes and colors
        self.SHAPES = {
            'I': [[1, 1, 1, 1]],
            'O': [[1, 1], [1, 1]],
            'T': [[0, 1, 0], [1, 1, 1]],
            'S': [[0, 1, 1], [1, 1, 0]],
            'Z': [[1, 1, 0], [0, 1, 1]],
            'J': [[1, 0, 0], [1, 1, 1]],
            'L': [[0, 0, 1], [1, 1, 1]]
        }

        self.COLORS = {
            'I': ('#00f5ff', '#00c4cc', '#008b99'),  # Cyan
            'O': ('#ffff00', '#cccc00', '#999900'),  # Yellow
            'T': ('#bf00ff', '#9900cc', '#660099'),  # Purple
            'S': ('#00ff00', '#00cc00', '#009900'),  # Green
            'Z': ('#ff0000', '#cc0000', '#990000'),  # Red
            'J': ('#0000ff', '#0000cc', '#000099'),  # Blue
            'L': ('#ff8c00', '#cc7000', '#995400'),  # Orange
        }

        # Create main frame
        self.main_frame = tk.Frame(self.window, bg="#1a1a2e")
        self.main_frame.pack(padx=20, pady=20)

        # Left panel (next piece and info)
        self.left_panel = tk.Frame(self.main_frame, bg="#1a1a2e")
        self.left_panel.pack(side=tk.LEFT, padx=(0, 20))

        # Hold piece display
        tk.Label(self.left_panel, text="HOLD", font=("Arial", 14, "bold"),
                fg="#00f5ff", bg="#1a1a2e").pack(pady=(0, 5))
        self.hold_canvas = tk.Canvas(self.left_panel, width=120, height=80,
                                     bg="#0f0f1a", highlightthickness=2,
                                     highlightbackground="#00f5ff")
        self.hold_canvas.pack(pady=(0, 20))

        # Next piece display
        tk.Label(self.left_panel, text="NEXT", font=("Arial", 14, "bold"),
                fg="#00f5ff", bg="#1a1a2e").pack(pady=(0, 5))
        self.next_canvas = tk.Canvas(self.left_panel, width=120, height=80,
                                     bg="#0f0f1a", highlightthickness=2,
                                     highlightbackground="#00f5ff")
        self.next_canvas.pack()

        # Game canvas
        self.canvas = tk.Canvas(
            self.main_frame,
            width=self.WIDTH,
            height=self.HEIGHT,
            bg="#0f0f1a",
            highlightthickness=2,
            highlightbackground="#00f5ff"
        )
        self.canvas.pack(side=tk.LEFT)

        # Right panel (score and controls)
        self.right_panel = tk.Frame(self.main_frame, bg="#1a1a2e")
        self.right_panel.pack(side=tk.LEFT, padx=(20, 0))

        # Score display
        tk.Label(self.right_panel, text="SCORE", font=("Arial", 14, "bold"),
                fg="#00f5ff", bg="#1a1a2e").pack(pady=(0, 5))
        self.score_label = tk.Label(self.right_panel, text="0",
                                    font=("Arial", 24, "bold"),
                                    fg="white", bg="#0f0f1a", width=8,
                                    relief=tk.RIDGE, bd=3)
        self.score_label.pack(pady=(0, 20))

        # Level display
        tk.Label(self.right_panel, text="LEVEL", font=("Arial", 14, "bold"),
                fg="#00f5ff", bg="#1a1a2e").pack(pady=(0, 5))
        self.level_label = tk.Label(self.right_panel, text="1",
                                    font=("Arial", 24, "bold"),
                                    fg="white", bg="#0f0f1a", width=8,
                                    relief=tk.RIDGE, bd=3)
        self.level_label.pack(pady=(0, 20))

        # Lines display
        tk.Label(self.right_panel, text="LINES", font=("Arial", 14, "bold"),
                fg="#00f5ff", bg="#1a1a2e").pack(pady=(0, 5))
        self.lines_label = tk.Label(self.right_panel, text="0",
                                    font=("Arial", 24, "bold"),
                                    fg="white", bg="#0f0f1a", width=8,
                                    relief=tk.RIDGE, bd=3)
        self.lines_label.pack(pady=(0, 20))

        # Controls
        controls_frame = tk.Frame(self.right_panel, bg="#1a1a2e")
        controls_frame.pack(pady=(20, 0))
        tk.Label(controls_frame, text="CONTROLS", font=("Arial", 12, "bold"),
                fg="#00f5ff", bg="#1a1a2e").pack()
        controls_text = """
← → : Move
↓ : Soft Drop
↑ : Rotate
Space : Hard Drop
C : Hold
P : Pause
        """
        tk.Label(controls_frame, text=controls_text, font=("Arial", 10),
                fg="#888888", bg="#1a1a2e", justify=tk.LEFT).pack()

        # Game state
        self.board = [[None for _ in range(self.COLS)] for _ in range(self.ROWS)]
        self.current_piece = None
        self.current_shape = None
        self.current_x = 0
        self.current_y = 0
        self.next_piece = None
        self.hold_piece = None
        self.can_hold = True
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_active = False
        self.game_over = False
        self.paused = False
        self.drop_speed = 500

        # Line clear animation
        self.clearing_lines = []
        self.clear_animation_frame = 0

        # Bind controls
        self.window.bind("<Left>", self.move_left)
        self.window.bind("<Right>", self.move_right)
        self.window.bind("<Down>", self.move_down)
        self.window.bind("<Up>", self.rotate)
        self.window.bind("<space>", self.hard_drop)
        self.window.bind("<c>", self.hold)
        self.window.bind("<C>", self.hold)
        self.window.bind("<p>", self.toggle_pause)
        self.window.bind("<P>", self.toggle_pause)
        self.window.bind("<Return>", self.start_game)

        self.draw_start_screen()

        self.window.mainloop()

    def start_game(self, event=None):
        if self.game_over or not self.game_active:
            self.board = [[None for _ in range(self.COLS)] for _ in range(self.ROWS)]
            self.score = 0
            self.level = 1
            self.lines_cleared = 0
            self.drop_speed = 500
            self.hold_piece = None
            self.can_hold = True
            self.game_active = True
            self.game_over = False
            self.paused = False

            self.next_piece = random.choice(list(self.SHAPES.keys()))
            self.spawn_piece()
            self.update_display()
            self.game_loop()

    def spawn_piece(self):
        self.current_piece = self.next_piece
        self.next_piece = random.choice(list(self.SHAPES.keys()))
        self.current_shape = [row[:] for row in self.SHAPES[self.current_piece]]
        self.current_x = self.COLS // 2 - len(self.current_shape[0]) // 2
        self.current_y = 0
        self.can_hold = True

        # Check game over
        if not self.is_valid_position(self.current_x, self.current_y, self.current_shape):
            self.end_game()

        self.draw_next_piece()
        self.draw_hold_piece()

    def is_valid_position(self, x, y, shape):
        for row_idx, row in enumerate(shape):
            for col_idx, cell in enumerate(row):
                if cell:
                    new_x = x + col_idx
                    new_y = y + row_idx

                    if new_x < 0 or new_x >= self.COLS:
                        return False
                    if new_y >= self.ROWS:
                        return False
                    if new_y >= 0 and self.board[new_y][new_x]:
                        return False
        return True

    def move_left(self, event=None):
        if self.game_active and not self.paused:
            if self.is_valid_position(self.current_x - 1, self.current_y, self.current_shape):
                self.current_x -= 1
                self.draw()

    def move_right(self, event=None):
        if self.game_active and not self.paused:
            if self.is_valid_position(self.current_x + 1, self.current_y, self.current_shape):
                self.current_x += 1
                self.draw()

    def move_down(self, event=None):
        if self.game_active and not self.paused:
            if self.is_valid_position(self.current_x, self.current_y + 1, self.current_shape):
                self.current_y += 1
                self.score += 1
                self.draw()
                return True
            else:
                self.lock_piece()
                return False
        return False

    def rotate(self, event=None):
        if self.game_active and not self.paused:
            # Rotate 90 degrees clockwise
            rotated = list(zip(*self.current_shape[::-1]))
            rotated = [list(row) for row in rotated]

            # Wall kick - try original position, then left, then right
            for offset in [0, -1, 1, -2, 2]:
                if self.is_valid_position(self.current_x + offset, self.current_y, rotated):
                    self.current_shape = rotated
                    self.current_x += offset
                    self.draw()
                    return

    def hard_drop(self, event=None):
        if self.game_active and not self.paused:
            drop_distance = 0
            while self.is_valid_position(self.current_x, self.current_y + 1, self.current_shape):
                self.current_y += 1
                drop_distance += 1
            self.score += drop_distance * 2
            self.lock_piece()

    def hold(self, event=None):
        if self.game_active and not self.paused and self.can_hold:
            self.can_hold = False
            if self.hold_piece is None:
                self.hold_piece = self.current_piece
                self.spawn_piece()
            else:
                self.hold_piece, self.current_piece = self.current_piece, self.hold_piece
                self.current_shape = [row[:] for row in self.SHAPES[self.current_piece]]
                self.current_x = self.COLS // 2 - len(self.current_shape[0]) // 2
                self.current_y = 0
            self.draw_hold_piece()
            self.draw()

    def lock_piece(self):
        # Add piece to board
        for row_idx, row in enumerate(self.current_shape):
            for col_idx, cell in enumerate(row):
                if cell:
                    y = self.current_y + row_idx
                    x = self.current_x + col_idx
                    if 0 <= y < self.ROWS and 0 <= x < self.COLS:
                        self.board[y][x] = self.current_piece

        # Check for completed lines
        self.check_lines()

        # Spawn new piece
        self.spawn_piece()

    def check_lines(self):
        lines_to_clear = []
        for row_idx in range(self.ROWS):
            if all(self.board[row_idx]):
                lines_to_clear.append(row_idx)

        if lines_to_clear:
            self.clearing_lines = lines_to_clear
            self.animate_line_clear()

    def animate_line_clear(self):
        if self.clear_animation_frame < 5:
            self.clear_animation_frame += 1
            self.draw()
            self.window.after(50, self.animate_line_clear)
        else:
            self.clear_animation_frame = 0
            self.complete_line_clear()

    def complete_line_clear(self):
        lines = len(self.clearing_lines)

        # Remove lines
        for row_idx in sorted(self.clearing_lines, reverse=True):
            del self.board[row_idx]
            self.board.insert(0, [None for _ in range(self.COLS)])

        # Update score
        score_multiplier = {1: 100, 2: 300, 3: 500, 4: 800}
        self.score += score_multiplier.get(lines, 0) * self.level

        # Update lines and level
        self.lines_cleared += lines
        new_level = self.lines_cleared // 10 + 1
        if new_level > self.level:
            self.level = new_level
            self.drop_speed = max(100, 500 - (self.level - 1) * 40)

        self.clearing_lines = []
        self.update_display()
        self.draw()

    def toggle_pause(self, event=None):
        if self.game_active and not self.game_over:
            self.paused = not self.paused
            if not self.paused:
                self.game_loop()
            else:
                self.draw_pause_screen()

    def game_loop(self):
        if not self.game_active or self.paused or self.game_over:
            return

        if not self.clearing_lines:
            self.move_down()

        self.draw()
        self.window.after(self.drop_speed, self.game_loop)

    def end_game(self):
        self.game_active = False
        self.game_over = True
        self.draw_game_over()
        self._on_game_over()

    def _on_game_over(self):
        """Called when game ends - can be overridden for leaderboard integration."""
        pass

    def set_game_over_callback(self, callback):
        """Set a callback to be called when game is over."""
        self._game_over_callback = callback
        original_on_game_over = self._on_game_over
        def new_on_game_over():
            original_on_game_over()
            if hasattr(self, '_game_over_callback') and self._game_over_callback:
                self.window.after(1500, lambda: self._game_over_callback(self.score))
        self._on_game_over = new_on_game_over

    def update_display(self):
        self.score_label.config(text=str(self.score))
        self.level_label.config(text=str(self.level))
        self.lines_label.config(text=str(self.lines_cleared))

    def draw_block(self, canvas, x, y, size, piece_type, ghost=False):
        colors = self.COLORS[piece_type]

        if ghost:
            # Ghost piece - transparent outline
            canvas.create_rectangle(
                x + 2, y + 2, x + size - 2, y + size - 2,
                fill="", outline=colors[0], width=2, stipple="gray50"
            )
        else:
            # Main block
            canvas.create_rectangle(
                x + 1, y + 1, x + size - 1, y + size - 1,
                fill=colors[0], outline=""
            )

            # Highlight (top-left)
            canvas.create_polygon(
                x + 1, y + 1,
                x + size - 1, y + 1,
                x + size - 5, y + 5,
                x + 5, y + 5,
                x + 5, y + size - 5,
                x + 1, y + size - 1,
                fill=colors[1], outline=""
            )

            # Shadow (bottom-right)
            canvas.create_polygon(
                x + size - 1, y + 1,
                x + size - 1, y + size - 1,
                x + 1, y + size - 1,
                x + 5, y + size - 5,
                x + size - 5, y + size - 5,
                x + size - 5, y + 5,
                fill=colors[2], outline=""
            )

            # Inner shine
            canvas.create_rectangle(
                x + 5, y + 5, x + size - 5, y + size - 5,
                fill=colors[0], outline=""
            )

    def draw(self):
        self.canvas.delete("all")

        # Draw grid
        for i in range(self.COLS + 1):
            x = i * self.CELL_SIZE
            self.canvas.create_line(x, 0, x, self.HEIGHT, fill="#1a1a3e", width=1)
        for i in range(self.ROWS + 1):
            y = i * self.CELL_SIZE
            self.canvas.create_line(0, y, self.WIDTH, y, fill="#1a1a3e", width=1)

        # Draw board
        for row_idx, row in enumerate(self.board):
            for col_idx, cell in enumerate(row):
                if cell:
                    x = col_idx * self.CELL_SIZE
                    y = row_idx * self.CELL_SIZE

                    # Check if this is a clearing line
                    if row_idx in self.clearing_lines:
                        if self.clear_animation_frame % 2 == 0:
                            self.draw_block(self.canvas, x, y, self.CELL_SIZE, cell)
                    else:
                        self.draw_block(self.canvas, x, y, self.CELL_SIZE, cell)

        if self.current_piece and not self.clearing_lines:
            # Draw ghost piece
            ghost_y = self.current_y
            while self.is_valid_position(self.current_x, ghost_y + 1, self.current_shape):
                ghost_y += 1

            if ghost_y != self.current_y:
                for row_idx, row in enumerate(self.current_shape):
                    for col_idx, cell in enumerate(row):
                        if cell:
                            x = (self.current_x + col_idx) * self.CELL_SIZE
                            y = (ghost_y + row_idx) * self.CELL_SIZE
                            self.draw_block(self.canvas, x, y, self.CELL_SIZE,
                                          self.current_piece, ghost=True)

            # Draw current piece
            for row_idx, row in enumerate(self.current_shape):
                for col_idx, cell in enumerate(row):
                    if cell:
                        x = (self.current_x + col_idx) * self.CELL_SIZE
                        y = (self.current_y + row_idx) * self.CELL_SIZE
                        if y >= 0:
                            self.draw_block(self.canvas, x, y, self.CELL_SIZE,
                                          self.current_piece)

        self.update_display()

    def draw_next_piece(self):
        self.next_canvas.delete("all")
        if self.next_piece:
            shape = self.SHAPES[self.next_piece]
            block_size = 20

            # Center the piece
            width = len(shape[0]) * block_size
            height = len(shape) * block_size
            offset_x = (120 - width) // 2
            offset_y = (80 - height) // 2

            for row_idx, row in enumerate(shape):
                for col_idx, cell in enumerate(row):
                    if cell:
                        x = offset_x + col_idx * block_size
                        y = offset_y + row_idx * block_size
                        self.draw_block(self.next_canvas, x, y, block_size,
                                       self.next_piece)

    def draw_hold_piece(self):
        self.hold_canvas.delete("all")
        if self.hold_piece:
            shape = self.SHAPES[self.hold_piece]
            block_size = 20

            # Center the piece
            width = len(shape[0]) * block_size
            height = len(shape) * block_size
            offset_x = (120 - width) // 2
            offset_y = (80 - height) // 2

            for row_idx, row in enumerate(shape):
                for col_idx, cell in enumerate(row):
                    if cell:
                        x = offset_x + col_idx * block_size
                        y = offset_y + row_idx * block_size
                        self.draw_block(self.hold_canvas, x, y, block_size,
                                       self.hold_piece)

    def draw_start_screen(self):
        self.canvas.delete("all")

        # Background pattern
        for i in range(self.COLS + 1):
            x = i * self.CELL_SIZE
            self.canvas.create_line(x, 0, x, self.HEIGHT, fill="#1a1a3e", width=1)
        for i in range(self.ROWS + 1):
            y = i * self.CELL_SIZE
            self.canvas.create_line(0, y, self.WIDTH, y, fill="#1a1a3e", width=1)

        # Title
        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2 - 60,
            text="TETRIS",
            font=("Arial", 48, "bold"),
            fill="#00f5ff"
        )

        # Draw decorative blocks
        colors = list(self.COLORS.keys())
        for i, piece in enumerate(colors):
            x = 30 + (i % 4) * 70
            y = self.HEIGHT // 2 + (i // 4) * 40
            self.draw_block(self.canvas, x, y, 25, piece)

        # Instructions
        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2 + 100,
            text="Press ENTER to Start",
            font=("Arial", 16),
            fill="white"
        )

    def draw_pause_screen(self):
        # Overlay
        self.canvas.create_rectangle(
            0, 0, self.WIDTH, self.HEIGHT,
            fill="black", stipple="gray50"
        )

        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2,
            text="PAUSED",
            font=("Arial", 36, "bold"),
            fill="#00f5ff"
        )

        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2 + 50,
            text="Press P to Resume",
            font=("Arial", 14),
            fill="white"
        )

    def draw_game_over(self):
        self.draw()

        # Overlay
        self.canvas.create_rectangle(
            0, 0, self.WIDTH, self.HEIGHT,
            fill="black", stipple="gray50"
        )

        # Game over panel
        self.canvas.create_rectangle(
            self.WIDTH // 2 - 100, self.HEIGHT // 2 - 80,
            self.WIDTH // 2 + 100, self.HEIGHT // 2 + 80,
            fill="#1a1a2e", outline="#ff0000", width=3
        )

        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2 - 40,
            text="GAME OVER",
            font=("Arial", 24, "bold"),
            fill="#ff0000"
        )

        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2,
            text=f"Score: {self.score}",
            font=("Arial", 18),
            fill="white"
        )

        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2 + 30,
            text=f"Level: {self.level}",
            font=("Arial", 16),
            fill="#00f5ff"
        )

        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2 + 60,
            text="Press ENTER to Restart",
            font=("Arial", 12),
            fill="#888888"
        )

if __name__ == "__main__":
    Tetris()

