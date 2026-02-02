import tkinter as tk
import random

class SnakeGame:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Snake")
        self.window.resizable(False, False)

        # Game settings - Higher resolution
        self.width = 600
        self.height = 500
        self.cell_size = 20
        self.speed = 100  # milliseconds between moves

        # Colors
        self.bg_color = "#1a1a2e"
        self.snake_head_color = "#2d5a27"
        self.snake_body_color = "#4a8c3f"
        self.snake_body_light = "#6ab85e"
        self.snake_eye_color = "#ffffff"
        self.snake_pupil_color = "#000000"
        self.snake_tongue_color = "#ff3333"
        self.text_color = "#ffffff"

        # Food types with colors and point values
        self.food_types = [
            {"name": "apple", "color": "#ff4444", "highlight": "#ff6666", "stem": "#5d4037", "points": 10},
            {"name": "cherry", "color": "#c62828", "highlight": "#e53935", "stem": "#4e342e", "points": 15},
            {"name": "orange", "color": "#ff9800", "highlight": "#ffb74d", "stem": "#5d4037", "points": 10},
            {"name": "grape", "color": "#7b1fa2", "highlight": "#9c27b0", "stem": "#4e342e", "points": 20},
            {"name": "banana", "color": "#ffeb3b", "highlight": "#fff176", "stem": "#5d4037", "points": 10},
            {"name": "watermelon", "color": "#4caf50", "highlight": "#81c784", "inside": "#ef5350", "points": 25},
            {"name": "strawberry", "color": "#e91e63", "highlight": "#f48fb1", "stem": "#4caf50", "points": 15},
            {"name": "blueberry", "color": "#3f51b5", "highlight": "#7986cb", "stem": None, "points": 20},
        ]

        # Create canvas
        self.canvas = tk.Canvas(
            self.window,
            width=self.width,
            height=self.height,
            bg=self.bg_color,
            highlightthickness=0
        )
        self.canvas.pack()

        # Score label
        self.score_label = tk.Label(
            self.window,
            text="Score: 0",
            font=("Arial", 14, "bold"),
            fg=self.text_color,
            bg=self.bg_color
        )
        self.score_label.pack()

        # Initialize game state
        self.reset_game()

        # Bind keys
        self.window.bind("<Up>", lambda e: self.change_direction("Up"))
        self.window.bind("<Down>", lambda e: self.change_direction("Down"))
        self.window.bind("<Left>", lambda e: self.change_direction("Left"))
        self.window.bind("<Right>", lambda e: self.change_direction("Right"))
        self.window.bind("<w>", lambda e: self.change_direction("Up"))
        self.window.bind("<s>", lambda e: self.change_direction("Down"))
        self.window.bind("<a>", lambda e: self.change_direction("Left"))
        self.window.bind("<d>", lambda e: self.change_direction("Right"))
        self.window.bind("<space>", lambda e: self.restart_game())

        # Start game loop
        self.game_loop()

    def reset_game(self):
        """Reset the game state."""
        # Snake starts in the middle
        start_x = (self.width // 2) // self.cell_size * self.cell_size
        start_y = (self.height // 2) // self.cell_size * self.cell_size

        self.snake = [(start_x, start_y)]
        self.direction = "Right"
        self.next_direction = "Right"
        self.score = 0
        self.game_over = False
        self.food = None
        self.current_food_type = None
        self.spawn_food()

    def restart_game(self):
        """Restart the game after game over."""
        if self.game_over:
            self.reset_game()
            self.game_loop()

    def spawn_food(self):
        """Spawn food at a random location not occupied by the snake."""
        while True:
            x = random.randint(0, (self.width - self.cell_size) // self.cell_size) * self.cell_size
            y = random.randint(0, (self.height - self.cell_size) // self.cell_size) * self.cell_size
            if (x, y) not in self.snake:
                self.food = (x, y)
                self.current_food_type = random.choice(self.food_types)
                break

    def change_direction(self, new_direction):
        """Change snake direction (prevent 180-degree turns)."""
        opposites = {
            "Up": "Down", "Down": "Up",
            "Left": "Right", "Right": "Left"
        }
        if new_direction != opposites.get(self.direction):
            self.next_direction = new_direction

    def move_snake(self):
        """Move the snake in the current direction with wall wrapping."""
        self.direction = self.next_direction
        head_x, head_y = self.snake[0]

        if self.direction == "Up":
            new_head = (head_x, head_y - self.cell_size)
        elif self.direction == "Down":
            new_head = (head_x, head_y + self.cell_size)
        elif self.direction == "Left":
            new_head = (head_x - self.cell_size, head_y)
        else:  # Right
            new_head = (head_x + self.cell_size, head_y)

        # Wall wrapping - snake travels through walls
        new_x, new_y = new_head
        if new_x < 0:
            new_x = self.width - self.cell_size
        elif new_x >= self.width:
            new_x = 0
        if new_y < 0:
            new_y = self.height - self.cell_size
        elif new_y >= self.height:
            new_y = 0

        return new_x, new_y

    def check_collision(self, head):
        """Check if the snake has collided with itself (no wall collision with wrapping)."""
        # Self collision only
        if head in self.snake:
            return True
        return False

    def draw_snake_head(self, x, y):
        """Draw a detailed snake head."""
        cs = self.cell_size

        # Head base (rounded)
        self.canvas.create_oval(
            x + 1, y + 1,
            x + cs - 1, y + cs - 1,
            fill=self.snake_head_color, outline=self.snake_body_light, width=1
        )

        # Eyes based on direction
        if self.direction == "Right":
            # Right-facing eyes
            self.canvas.create_oval(x + cs - 8, y + 4, x + cs - 4, y + 8, fill=self.snake_eye_color, outline="")
            self.canvas.create_oval(x + cs - 8, y + cs - 8, x + cs - 4, y + cs - 4, fill=self.snake_eye_color, outline="")
            self.canvas.create_oval(x + cs - 7, y + 5, x + cs - 5, y + 7, fill=self.snake_pupil_color, outline="")
            self.canvas.create_oval(x + cs - 7, y + cs - 7, x + cs - 5, y + cs - 5, fill=self.snake_pupil_color, outline="")
            # Tongue
            self.canvas.create_line(x + cs, y + cs // 2, x + cs + 6, y + cs // 2, fill=self.snake_tongue_color, width=2)
            self.canvas.create_line(x + cs + 6, y + cs // 2, x + cs + 9, y + cs // 2 - 3, fill=self.snake_tongue_color, width=2)
            self.canvas.create_line(x + cs + 6, y + cs // 2, x + cs + 9, y + cs // 2 + 3, fill=self.snake_tongue_color, width=2)
        elif self.direction == "Left":
            self.canvas.create_oval(x + 4, y + 4, x + 8, y + 8, fill=self.snake_eye_color, outline="")
            self.canvas.create_oval(x + 4, y + cs - 8, x + 8, y + cs - 4, fill=self.snake_eye_color, outline="")
            self.canvas.create_oval(x + 5, y + 5, x + 7, y + 7, fill=self.snake_pupil_color, outline="")
            self.canvas.create_oval(x + 5, y + cs - 7, x + 7, y + cs - 5, fill=self.snake_pupil_color, outline="")
            # Tongue
            self.canvas.create_line(x, y + cs // 2, x - 6, y + cs // 2, fill=self.snake_tongue_color, width=2)
            self.canvas.create_line(x - 6, y + cs // 2, x - 9, y + cs // 2 - 3, fill=self.snake_tongue_color, width=2)
            self.canvas.create_line(x - 6, y + cs // 2, x - 9, y + cs // 2 + 3, fill=self.snake_tongue_color, width=2)
        elif self.direction == "Up":
            self.canvas.create_oval(x + 4, y + 4, x + 8, y + 8, fill=self.snake_eye_color, outline="")
            self.canvas.create_oval(x + cs - 8, y + 4, x + cs - 4, y + 8, fill=self.snake_eye_color, outline="")
            self.canvas.create_oval(x + 5, y + 5, x + 7, y + 7, fill=self.snake_pupil_color, outline="")
            self.canvas.create_oval(x + cs - 7, y + 5, x + cs - 5, y + 7, fill=self.snake_pupil_color, outline="")
            # Tongue
            self.canvas.create_line(x + cs // 2, y, x + cs // 2, y - 6, fill=self.snake_tongue_color, width=2)
            self.canvas.create_line(x + cs // 2, y - 6, x + cs // 2 - 3, y - 9, fill=self.snake_tongue_color, width=2)
            self.canvas.create_line(x + cs // 2, y - 6, x + cs // 2 + 3, y - 9, fill=self.snake_tongue_color, width=2)
        else:  # Down
            self.canvas.create_oval(x + 4, y + cs - 8, x + 8, y + cs - 4, fill=self.snake_eye_color, outline="")
            self.canvas.create_oval(x + cs - 8, y + cs - 8, x + cs - 4, y + cs - 4, fill=self.snake_eye_color, outline="")
            self.canvas.create_oval(x + 5, y + cs - 7, x + 7, y + cs - 5, fill=self.snake_pupil_color, outline="")
            self.canvas.create_oval(x + cs - 7, y + cs - 7, x + cs - 5, y + cs - 5, fill=self.snake_pupil_color, outline="")
            # Tongue
            self.canvas.create_line(x + cs // 2, y + cs, x + cs // 2, y + cs + 6, fill=self.snake_tongue_color, width=2)
            self.canvas.create_line(x + cs // 2, y + cs + 6, x + cs // 2 - 3, y + cs + 9, fill=self.snake_tongue_color, width=2)
            self.canvas.create_line(x + cs // 2, y + cs + 6, x + cs // 2 + 3, y + cs + 9, fill=self.snake_tongue_color, width=2)

    def draw_snake_body(self, x, y, index):
        """Draw a snake body segment with scale pattern."""
        cs = self.cell_size

        # Alternating pattern for scales effect
        if index % 2 == 0:
            color = self.snake_body_color
        else:
            color = self.snake_body_light

        # Body segment (rounded)
        self.canvas.create_oval(
            x + 2, y + 2,
            x + cs - 2, y + cs - 2,
            fill=color, outline=self.snake_head_color, width=1
        )

        # Scale pattern (diamond shape)
        center_x = x + cs // 2
        center_y = y + cs // 2
        scale_size = cs // 4
        self.canvas.create_polygon(
            center_x, center_y - scale_size,
            center_x + scale_size, center_y,
            center_x, center_y + scale_size,
            center_x - scale_size, center_y,
            fill=self.snake_head_color, outline=""
        )

    def draw_snake_tail(self, x, y, prev_x, prev_y):
        """Draw the snake tail segment."""
        cs = self.cell_size

        # Determine tail direction
        dx = prev_x - x
        dy = prev_y - y

        # Handle wrapping
        if abs(dx) > cs:
            dx = -cs if dx > 0 else cs
        if abs(dy) > cs:
            dy = -cs if dy > 0 else cs

        center_x = x + cs // 2
        center_y = y + cs // 2

        # Draw pointed tail
        if dx > 0:  # Tail points left
            points = [x, center_y, x + cs - 2, y + 3, x + cs - 2, y + cs - 3]
        elif dx < 0:  # Tail points right
            points = [x + cs, center_y, x + 2, y + 3, x + 2, y + cs - 3]
        elif dy > 0:  # Tail points up
            points = [center_x, y, x + 3, y + cs - 2, x + cs - 3, y + cs - 2]
        else:  # Tail points down
            points = [center_x, y + cs, x + 3, y + 2, x + cs - 3, y + 2]

        self.canvas.create_polygon(points, fill=self.snake_body_color, outline=self.snake_head_color, width=1)

    def draw_food(self, x, y, food_type):
        """Draw different types of food."""
        cs = self.cell_size
        name = food_type["name"]
        color = food_type["color"]
        highlight = food_type["highlight"]

        if name == "apple":
            # Apple body
            self.canvas.create_oval(x + 2, y + 4, x + cs - 2, y + cs - 2, fill=color, outline="")
            # Highlight
            self.canvas.create_oval(x + 4, y + 6, x + 8, y + 10, fill=highlight, outline="")
            # Stem
            self.canvas.create_line(x + cs // 2, y + 4, x + cs // 2, y + 1, fill=food_type["stem"], width=2)
            # Leaf
            self.canvas.create_oval(x + cs // 2, y + 1, x + cs // 2 + 5, y + 5, fill="#4caf50", outline="")

        elif name == "cherry":
            # Two cherries
            self.canvas.create_oval(x + 2, y + 8, x + 10, y + cs - 2, fill=color, outline="")
            self.canvas.create_oval(x + cs - 10, y + 8, x + cs - 2, y + cs - 2, fill=color, outline="")
            # Highlights
            self.canvas.create_oval(x + 3, y + 9, x + 6, y + 12, fill=highlight, outline="")
            self.canvas.create_oval(x + cs - 9, y + 9, x + cs - 6, y + 12, fill=highlight, outline="")
            # Stems
            self.canvas.create_line(x + 6, y + 8, x + cs // 2, y + 2, fill=food_type["stem"], width=2)
            self.canvas.create_line(x + cs - 6, y + 8, x + cs // 2, y + 2, fill=food_type["stem"], width=2)

        elif name == "orange":
            # Orange body
            self.canvas.create_oval(x + 2, y + 2, x + cs - 2, y + cs - 2, fill=color, outline="")
            # Highlight
            self.canvas.create_oval(x + 4, y + 4, x + 9, y + 9, fill=highlight, outline="")
            # Navel
            self.canvas.create_oval(x + cs // 2 - 2, y + cs - 6, x + cs // 2 + 2, y + cs - 3, fill="#e65100", outline="")

        elif name == "grape":
            # Grape cluster
            positions = [(cs // 2 - 3, 4), (cs // 2 + 1, 4), (cs // 2 - 5, 9), (cs // 2 - 1, 9),
                        (cs // 2 + 3, 9), (cs // 2 - 3, 14), (cs // 2 + 1, 14)]
            for px, py in positions:
                self.canvas.create_oval(x + px, y + py, x + px + 6, y + py + 6, fill=color, outline="")
            # Highlights
            self.canvas.create_oval(x + cs // 2 - 2, y + 5, x + cs // 2, y + 7, fill=highlight, outline="")

        elif name == "banana":
            # Banana (curved shape using arc)
            self.canvas.create_arc(x + 2, y + 2, x + cs - 2, y + cs + 6,
                                   start=45, extent=180, fill=color, outline="#c8a415", width=1, style=tk.PIESLICE)
            # Brown tips
            self.canvas.create_oval(x + 2, y + cs // 2 - 2, x + 6, y + cs // 2 + 4, fill="#8d6e63", outline="")

        elif name == "watermelon":
            # Watermelon slice
            self.canvas.create_arc(x + 1, y + 1, x + cs - 1, y + cs + 8,
                                   start=0, extent=180, fill=color, outline="", style=tk.PIESLICE)
            self.canvas.create_arc(x + 3, y + 3, x + cs - 3, y + cs + 4,
                                   start=0, extent=180, fill=food_type["inside"], outline="", style=tk.PIESLICE)
            # Seeds
            self.canvas.create_oval(x + 6, y + 8, x + 8, y + 11, fill="#1a1a1a", outline="")
            self.canvas.create_oval(x + cs - 8, y + 8, x + cs - 6, y + 11, fill="#1a1a1a", outline="")
            self.canvas.create_oval(x + cs // 2 - 1, y + 6, x + cs // 2 + 1, y + 9, fill="#1a1a1a", outline="")

        elif name == "strawberry":
            # Strawberry body
            self.canvas.create_polygon(
                x + cs // 2, y + cs - 2,
                x + 3, y + 8,
                x + 5, y + 4,
                x + cs - 5, y + 4,
                x + cs - 3, y + 8,
                fill=color, outline=""
            )
            # Seeds
            for sx, sy in [(7, 8), (cs - 7, 8), (cs // 2, 10), (6, 13), (cs - 6, 13)]:
                self.canvas.create_oval(x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1, fill="#ffeb3b", outline="")
            # Stem/leaves
            self.canvas.create_polygon(
                x + cs // 2 - 4, y + 5,
                x + cs // 2, y + 2,
                x + cs // 2 + 4, y + 5,
                x + cs // 2, y + 6,
                fill=food_type["stem"], outline=""
            )

        elif name == "blueberry":
            # Blueberry body
            self.canvas.create_oval(x + 3, y + 3, x + cs - 3, y + cs - 3, fill=color, outline="")
            # Highlight
            self.canvas.create_oval(x + 5, y + 5, x + 9, y + 9, fill=highlight, outline="")
            # Crown
            self.canvas.create_line(x + cs // 2 - 3, y + 4, x + cs // 2 + 3, y + 4, fill="#1a237e", width=2)

    def draw(self):
        """Draw the game state on the canvas."""
        self.canvas.delete("all")

        # Draw grid (subtle)
        for i in range(0, self.width, self.cell_size):
            self.canvas.create_line(i, 0, i, self.height, fill="#2a2a4e", width=1)
        for i in range(0, self.height, self.cell_size):
            self.canvas.create_line(0, i, self.width, i, fill="#2a2a4e", width=1)

        # Draw food
        if self.food and self.current_food_type:
            x, y = self.food
            self.draw_food(x, y, self.current_food_type)

        # Draw snake
        for i, (x, y) in enumerate(self.snake):
            if i == 0:
                # Draw head
                self.draw_snake_head(x, y)
            elif i == len(self.snake) - 1 and len(self.snake) > 1:
                # Draw tail
                prev_x, prev_y = self.snake[i - 1]
                self.draw_snake_tail(x, y, prev_x, prev_y)
            else:
                # Draw body
                self.draw_snake_body(x, y, i)

        # Update score
        self.score_label.config(text=f"Score: {self.score}")

        # Draw game over screen
        if self.game_over:
            self.canvas.create_rectangle(
                self.width // 4, self.height // 3,
                3 * self.width // 4, 2 * self.height // 3,
                fill="#2a2a4e", outline=self.text_color, width=2
            )
            self.canvas.create_text(
                self.width // 2, self.height // 2 - 20,
                text="GAME OVER",
                font=("Arial", 24, "bold"),
                fill="#ff6b6b"
            )
            self.canvas.create_text(
                self.width // 2, self.height // 2 + 20,
                text=f"Final Score: {self.score}",
                font=("Arial", 14),
                fill=self.text_color
            )
            self.canvas.create_text(
                self.width // 2, self.height // 2 + 50,
                text="Press SPACE to restart",
                font=("Arial", 12),
                fill=self.text_color
            )

    def game_loop(self):
        """Main game loop."""
        if not self.game_over:
            new_head = self.move_snake()

            if self.check_collision(new_head):
                self.game_over = True
                self._on_game_over()
            else:
                self.snake.insert(0, new_head)

                # Check if food eaten
                if new_head == self.food:
                    self.score += self.current_food_type["points"]
                    self.spawn_food()
                    # Speed up slightly
                    if self.speed > 50:
                        self.speed -= 1
                else:
                    self.snake.pop()

            self.draw()

            if not self.game_over:
                self.window.after(self.speed, self.game_loop)
        else:
            self.draw()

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

    def run(self):
        """Start the game."""
        self.window.mainloop()


if __name__ == "__main__":
    game = SnakeGame()
    game.run()

