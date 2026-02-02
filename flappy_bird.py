import tkinter as tk
import random

class FlappyBird:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Flappy Bird")
        self.window.resizable(False, False)

        # Game constants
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

        # Create canvas
        self.canvas = tk.Canvas(
            self.window,
            width=self.WIDTH,
            height=self.HEIGHT,
            bg=self.SKY_COLOR,
            highlightthickness=0
        )
        self.canvas.pack()

        # Game state
        self.bird_y = self.HEIGHT // 2
        self.bird_velocity = 0
        self.pipes = []
        self.score = 0
        self.high_score = 0
        self.game_active = False
        self.game_over = False
        self.frame_count = 0

        # Bird animation
        self.wing_up = True
        self.wing_timer = 0

        # Cloud positions
        self.clouds = []
        for _ in range(5):
            self.clouds.append({
                'x': random.randint(0, self.WIDTH),
                'y': random.randint(50, 200),
                'size': random.randint(30, 60),
                'speed': random.uniform(0.3, 0.8)
            })

        # Ground animation
        self.ground_offset = 0

        # Bind controls
        self.window.bind("<space>", self.flap)
        self.window.bind("<Up>", self.flap)
        self.window.bind("<Button-1>", self.flap)
        self.window.bind("<Return>", self.restart_game)

        # Draw initial screen
        self.draw_start_screen()

        self.window.mainloop()

    def flap(self, event=None):
        if not self.game_active and not self.game_over:
            self.start_game()
        elif self.game_active:
            self.bird_velocity = self.JUMP_STRENGTH

    def start_game(self):
        self.game_active = True
        self.game_over = False
        self.bird_y = self.HEIGHT // 2
        self.bird_velocity = 0
        self.pipes = []
        self.score = 0
        self.frame_count = 0
        self.game_loop()

    def restart_game(self, event=None):
        if self.game_over:
            self.start_game()

    def add_pipe(self):
        gap_y = random.randint(150, self.HEIGHT - 150 - self.PIPE_GAP)
        self.pipes.append({
            'x': self.WIDTH,
            'gap_y': gap_y,
            'scored': False
        })

    def game_loop(self):
        if not self.game_active:
            return

        self.frame_count += 1

        # Update bird
        self.bird_velocity += self.GRAVITY
        self.bird_y += self.bird_velocity

        # Wing animation
        self.wing_timer += 1
        if self.wing_timer >= 5:
            self.wing_up = not self.wing_up
            self.wing_timer = 0

        # Add new pipes
        if self.frame_count % 90 == 0:
            self.add_pipe()

        # Update pipes
        for pipe in self.pipes:
            pipe['x'] -= self.PIPE_SPEED

            # Check scoring
            if not pipe['scored'] and pipe['x'] + self.PIPE_WIDTH < 80:
                pipe['scored'] = True
                self.score += 1

        # Remove off-screen pipes
        self.pipes = [p for p in self.pipes if p['x'] > -self.PIPE_WIDTH]

        # Update ground
        self.ground_offset = (self.ground_offset + self.PIPE_SPEED) % 40

        # Update clouds
        for cloud in self.clouds:
            cloud['x'] -= cloud['speed']
            if cloud['x'] < -cloud['size']:
                cloud['x'] = self.WIDTH + cloud['size']
                cloud['y'] = random.randint(50, 200)

        # Check collisions
        if self.check_collision():
            self.end_game()
            return

        self.draw()
        self.window.after(16, self.game_loop)

    def check_collision(self):
        bird_x = 80
        bird_top = self.bird_y - self.BIRD_SIZE // 2
        bird_bottom = self.bird_y + self.BIRD_SIZE // 2
        bird_left = bird_x - self.BIRD_SIZE // 2
        bird_right = bird_x + self.BIRD_SIZE // 2

        # Ground and ceiling collision
        if bird_bottom > self.HEIGHT - 80 or bird_top < 0:
            return True

        # Pipe collision
        for pipe in self.pipes:
            pipe_left = pipe['x']
            pipe_right = pipe['x'] + self.PIPE_WIDTH
            gap_top = pipe['gap_y']
            gap_bottom = pipe['gap_y'] + self.PIPE_GAP

            if bird_right > pipe_left and bird_left < pipe_right:
                if bird_top < gap_top or bird_bottom > gap_bottom:
                    return True

        return False

    def end_game(self):
        self.game_active = False
        self.game_over = True
        if self.score > self.high_score:
            self.high_score = self.score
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

    def draw(self):
        self.canvas.delete("all")

        # Draw sky gradient (simplified)
        self.canvas.create_rectangle(0, 0, self.WIDTH, self.HEIGHT - 80,
                                     fill=self.SKY_COLOR, outline="")

        # Draw clouds
        for cloud in self.clouds:
            self.draw_cloud(cloud['x'], cloud['y'], cloud['size'])

        # Draw pipes
        for pipe in self.pipes:
            self.draw_pipe(pipe)

        # Draw ground
        self.draw_ground()

        # Draw bird
        self.draw_bird()

        # Draw score
        self.canvas.create_text(
            self.WIDTH // 2, 50,
            text=str(self.score),
            font=("Arial", 48, "bold"),
            fill="white",
            tags="score"
        )
        # Score shadow
        self.canvas.create_text(
            self.WIDTH // 2 + 3, 53,
            text=str(self.score),
            font=("Arial", 48, "bold"),
            fill="#333333",
            tags="score_shadow"
        )
        self.canvas.tag_raise("score")

    def draw_cloud(self, x, y, size):
        # Simple cloud made of overlapping circles
        self.canvas.create_oval(x - size//2, y - size//3,
                               x + size//2, y + size//3,
                               fill="white", outline="")
        self.canvas.create_oval(x - size//3 - size//4, y - size//4,
                               x - size//3 + size//3, y + size//4,
                               fill="white", outline="")
        self.canvas.create_oval(x + size//3 - size//3, y - size//4,
                               x + size//3 + size//4, y + size//4,
                               fill="white", outline="")

    def draw_pipe(self, pipe):
        x = pipe['x']
        gap_y = pipe['gap_y']

        # Top pipe
        # Main body
        self.canvas.create_rectangle(
            x, 0, x + self.PIPE_WIDTH, gap_y,
            fill=self.PIPE_COLOR, outline=""
        )
        # Highlight
        self.canvas.create_rectangle(
            x, 0, x + 10, gap_y,
            fill=self.PIPE_HIGHLIGHT, outline=""
        )
        # Shadow
        self.canvas.create_rectangle(
            x + self.PIPE_WIDTH - 10, 0, x + self.PIPE_WIDTH, gap_y,
            fill=self.PIPE_SHADOW, outline=""
        )
        # Cap
        self.canvas.create_rectangle(
            x - 5, gap_y - 30, x + self.PIPE_WIDTH + 5, gap_y,
            fill=self.PIPE_COLOR, outline="#1a6b1a", width=2
        )
        self.canvas.create_rectangle(
            x - 5, gap_y - 30, x + 5, gap_y,
            fill=self.PIPE_HIGHLIGHT, outline=""
        )

        # Bottom pipe
        bottom_y = gap_y + self.PIPE_GAP
        # Main body
        self.canvas.create_rectangle(
            x, bottom_y, x + self.PIPE_WIDTH, self.HEIGHT - 80,
            fill=self.PIPE_COLOR, outline=""
        )
        # Highlight
        self.canvas.create_rectangle(
            x, bottom_y, x + 10, self.HEIGHT - 80,
            fill=self.PIPE_HIGHLIGHT, outline=""
        )
        # Shadow
        self.canvas.create_rectangle(
            x + self.PIPE_WIDTH - 10, bottom_y, x + self.PIPE_WIDTH, self.HEIGHT - 80,
            fill=self.PIPE_SHADOW, outline=""
        )
        # Cap
        self.canvas.create_rectangle(
            x - 5, bottom_y, x + self.PIPE_WIDTH + 5, bottom_y + 30,
            fill=self.PIPE_COLOR, outline="#1a6b1a", width=2
        )
        self.canvas.create_rectangle(
            x - 5, bottom_y, x + 5, bottom_y + 30,
            fill=self.PIPE_HIGHLIGHT, outline=""
        )

    def draw_ground(self):
        ground_y = self.HEIGHT - 80

        # Ground base
        self.canvas.create_rectangle(
            0, ground_y, self.WIDTH, self.HEIGHT,
            fill=self.GROUND_COLOR, outline=""
        )

        # Grass layer
        self.canvas.create_rectangle(
            0, ground_y, self.WIDTH, ground_y + 20,
            fill="#228B22", outline=""
        )

        # Ground pattern
        for i in range(-1, self.WIDTH // 40 + 2):
            x = i * 40 - self.ground_offset
            self.canvas.create_line(
                x, ground_y + 20, x + 20, ground_y + 40,
                fill="#654321", width=2
            )

    def draw_bird(self):
        x = 80
        y = self.bird_y

        # Calculate rotation based on velocity
        angle = max(-30, min(30, self.bird_velocity * 3))

        # Body (yellow)
        self.canvas.create_oval(
            x - 17, y - 12, x + 17, y + 12,
            fill="#F4D03F", outline="#D4AC0D", width=2
        )

        # Wing
        wing_offset = -5 if self.wing_up else 5
        self.canvas.create_oval(
            x - 5, y + wing_offset - 8, x + 10, y + wing_offset + 5,
            fill="#E8C43A", outline="#C9A227", width=1
        )

        # Eye (white part)
        self.canvas.create_oval(
            x + 3, y - 10, x + 15, y + 2,
            fill="white", outline=""
        )

        # Eye (pupil)
        self.canvas.create_oval(
            x + 8, y - 6, x + 14, y,
            fill="black", outline=""
        )

        # Beak (orange)
        beak_points = [
            x + 15, y - 2,
            x + 28, y + 2,
            x + 15, y + 6
        ]
        self.canvas.create_polygon(beak_points, fill="#E67E22", outline="#D35400")

        # Eyebrow for angry look when falling fast
        if self.bird_velocity > 5:
            self.canvas.create_line(
                x + 2, y - 10, x + 12, y - 6,
                fill="#333", width=2
            )

    def draw_start_screen(self):
        self.canvas.delete("all")

        # Background
        self.canvas.create_rectangle(0, 0, self.WIDTH, self.HEIGHT - 80,
                                    fill=self.SKY_COLOR, outline="")

        # Draw some clouds
        for cloud in self.clouds:
            self.draw_cloud(cloud['x'], cloud['y'], cloud['size'])

        # Ground
        self.draw_ground()

        # Title
        self.canvas.create_text(
            self.WIDTH // 2 + 3, 153,
            text="Flappy Bird",
            font=("Arial", 42, "bold"),
            fill="#333333"
        )
        self.canvas.create_text(
            self.WIDTH // 2, 150,
            text="Flappy Bird",
            font=("Arial", 42, "bold"),
            fill="#F4D03F"
        )

        # Draw a sample bird
        self.bird_y = 300
        self.draw_bird()

        # Instructions
        self.canvas.create_text(
            self.WIDTH // 2, 420,
            text="Press SPACE or Click to Start",
            font=("Arial", 18),
            fill="white"
        )

        self.canvas.create_text(
            self.WIDTH // 2, 460,
            text="Tap to Flap!",
            font=("Arial", 14),
            fill="#333333"
        )

        if self.high_score > 0:
            self.canvas.create_text(
                self.WIDTH // 2, 500,
                text=f"High Score: {self.high_score}",
                font=("Arial", 16, "bold"),
                fill="#FFD700"
            )

    def draw_game_over(self):
        # Darken screen
        self.canvas.create_rectangle(
            0, 0, self.WIDTH, self.HEIGHT,
            fill="black", stipple="gray50"
        )

        # Game Over panel
        panel_x = self.WIDTH // 2
        panel_y = self.HEIGHT // 2

        self.canvas.create_rectangle(
            panel_x - 120, panel_y - 100,
            panel_x + 120, panel_y + 100,
            fill="#DEB887", outline="#8B4513", width=4
        )

        # Game Over text
        self.canvas.create_text(
            panel_x, panel_y - 60,
            text="Game Over",
            font=("Arial", 28, "bold"),
            fill="#8B0000"
        )

        # Score
        self.canvas.create_text(
            panel_x, panel_y - 10,
            text=f"Score: {self.score}",
            font=("Arial", 20),
            fill="#333333"
        )

        # High score
        self.canvas.create_text(
            panel_x, panel_y + 25,
            text=f"Best: {self.high_score}",
            font=("Arial", 20),
            fill="#FFD700"
        )

        # New high score message
        if self.score == self.high_score and self.score > 0:
            self.canvas.create_text(
                panel_x, panel_y + 55,
                text="New High Score!",
                font=("Arial", 14, "bold"),
                fill="#228B22"
            )

        # Restart instruction
        self.canvas.create_text(
            panel_x, panel_y + 80,
            text="Press ENTER to Restart",
            font=("Arial", 12),
            fill="#666666"
        )


if __name__ == "__main__":
    FlappyBird()

