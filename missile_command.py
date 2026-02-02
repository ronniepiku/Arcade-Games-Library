import tkinter as tk
import random
import math

class MissileCommand:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Missile Command")
        self.window.resizable(False, False)
        self.window.configure(bg="#000000")

        # Game constants
        self.WIDTH = 800
        self.HEIGHT = 600
        self.GROUND_HEIGHT = 80

        # Colors
        self.SKY_COLOR = "#000020"
        self.GROUND_COLOR = "#8B4513"
        self.CITY_COLOR = "#00BFFF"
        self.BATTERY_COLOR = "#FFD700"
        self.MISSILE_COLOR = "#FF0000"
        self.COUNTER_MISSILE_COLOR = "#00FF00"
        self.EXPLOSION_COLORS = ["#FFFFFF", "#FFFF00", "#FFA500", "#FF4500", "#FF0000"]

        # Create canvas
        self.canvas = tk.Canvas(
            self.window,
            width=self.WIDTH,
            height=self.HEIGHT,
            bg=self.SKY_COLOR,
            highlightthickness=0,
            cursor="crosshair"
        )
        self.canvas.pack()

        # Game state
        self.score = 0
        self.level = 1
        self.lives = 3
        self.game_active = False
        self.game_over = False
        self.level_complete = False
        self.missiles_remaining = 30

        # Cities (6 cities, 3 on each side of center battery)
        self.cities = []
        self.city_positions = [80, 160, 240, 560, 640, 720]

        # Missile batteries (3 batteries - left, center, right)
        self.batteries = []
        self.battery_positions = [50, 400, 750]
        self.battery_ammo = [10, 10, 10]

        # Incoming missiles
        self.enemy_missiles = []
        self.enemy_missile_speed = 1.0

        # Player counter-missiles
        self.counter_missiles = []
        self.counter_missile_speed = 8

        # Explosions
        self.explosions = []

        # Missile trails
        self.trails = []

        # Level timing
        self.spawn_timer = 0
        self.spawn_interval = 120
        self.missiles_to_spawn = 10
        self.missiles_spawned = 0

        # Stars background
        self.stars = []
        for _ in range(100):
            x = random.randint(0, self.WIDTH)
            y = random.randint(0, self.HEIGHT - self.GROUND_HEIGHT - 100)
            size = random.choice([1, 1, 1, 2])
            self.stars.append((x, y, size))

        # Bind controls
        self.canvas.bind("<Button-1>", self.fire_missile)
        self.canvas.bind("<Button-3>", self.fire_missile_right)
        self.window.bind("<Return>", self.start_game)
        self.window.bind("<space>", self.start_game)
        self.window.bind("<1>", lambda e: None)
        self.window.bind("<2>", lambda e: None)
        self.window.bind("<3>", lambda e: None)

        # Draw start screen
        self.draw_start_screen()

        self.window.mainloop()

    def init_level(self):
        # Initialize cities
        if self.level == 1:
            self.cities = [True] * 6

        # Reset batteries
        base_ammo = max(5, 12 - self.level // 2)
        self.battery_ammo = [base_ammo, base_ammo, base_ammo]
        self.missiles_remaining = sum(self.battery_ammo)

        # Clear missiles and explosions
        self.enemy_missiles = []
        self.counter_missiles = []
        self.explosions = []
        self.trails = []

        # Level settings
        self.enemy_missile_speed = 1.0 + (self.level - 1) * 0.3
        self.missiles_to_spawn = 8 + self.level * 2
        self.missiles_spawned = 0
        self.spawn_interval = max(40, 120 - self.level * 10)
        self.spawn_timer = 0

        self.level_complete = False

    def start_game(self, event=None):
        if self.game_over or not self.game_active:
            self.score = 0
            self.level = 1
            self.game_active = True
            self.game_over = False
            self.cities = [True] * 6
            self.init_level()
            self.game_loop()

    def fire_missile(self, event):
        if not self.game_active or self.game_over or self.level_complete:
            return

        target_x = event.x
        target_y = event.y

        # Find nearest battery with ammo
        best_battery = self.find_best_battery(target_x)

        if best_battery is not None and self.battery_ammo[best_battery] > 0:
            self.launch_counter_missile(best_battery, target_x, target_y)

    def fire_missile_right(self, event):
        # Right click uses center battery if available
        if not self.game_active or self.game_over or self.level_complete:
            return

        if self.battery_ammo[1] > 0:
            self.launch_counter_missile(1, event.x, event.y)

    def find_best_battery(self, target_x):
        # Find closest battery with ammo
        best = None
        best_dist = float('inf')

        for i, pos in enumerate(self.battery_positions):
            if self.battery_ammo[i] > 0:
                dist = abs(pos - target_x)
                if dist < best_dist:
                    best_dist = dist
                    best = i

        return best

    def launch_counter_missile(self, battery_idx, target_x, target_y):
        battery_x = self.battery_positions[battery_idx]
        battery_y = self.HEIGHT - self.GROUND_HEIGHT - 20

        # Calculate direction
        dx = target_x - battery_x
        dy = target_y - battery_y
        dist = math.sqrt(dx * dx + dy * dy)

        if dist > 0:
            vx = (dx / dist) * self.counter_missile_speed
            vy = (dy / dist) * self.counter_missile_speed

            self.counter_missiles.append({
                'x': battery_x,
                'y': battery_y,
                'vx': vx,
                'vy': vy,
                'target_x': target_x,
                'target_y': target_y,
                'start_x': battery_x,
                'start_y': battery_y
            })

            self.battery_ammo[battery_idx] -= 1
            self.missiles_remaining = sum(self.battery_ammo)

    def spawn_enemy_missile(self):
        # Random start position at top
        start_x = random.randint(50, self.WIDTH - 50)

        # Target a city or battery
        targets = []
        for i, alive in enumerate(self.cities):
            if alive:
                targets.append(self.city_positions[i])
        for i, pos in enumerate(self.battery_positions):
            if self.battery_ammo[i] > 0:
                targets.append(pos)

        if not targets:
            return

        target_x = random.choice(targets)
        target_y = self.HEIGHT - self.GROUND_HEIGHT

        # Calculate velocity
        dx = target_x - start_x
        dy = target_y - 0
        dist = math.sqrt(dx * dx + dy * dy)

        speed = self.enemy_missile_speed * random.uniform(0.8, 1.2)
        vx = (dx / dist) * speed
        vy = (dy / dist) * speed

        # Chance of MIRV (splitting missile) at higher levels
        is_mirv = self.level >= 3 and random.random() < 0.1 * (self.level - 2)

        self.enemy_missiles.append({
            'x': start_x,
            'y': 0,
            'vx': vx,
            'vy': vy,
            'start_x': start_x,
            'start_y': 0,
            'is_mirv': is_mirv,
            'mirv_split': False
        })

        self.missiles_spawned += 1

    def create_explosion(self, x, y, is_player=True):
        self.explosions.append({
            'x': x,
            'y': y,
            'radius': 5,
            'max_radius': 50 if is_player else 30,
            'growing': True,
            'is_player': is_player
        })

    def game_loop(self):
        if not self.game_active:
            return

        if self.level_complete:
            self.window.after(16, self.game_loop)
            return

        # Spawn enemy missiles
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval and self.missiles_spawned < self.missiles_to_spawn:
            self.spawn_enemy_missile()
            self.spawn_timer = 0

            # Sometimes spawn multiple at higher levels
            if self.level >= 4 and random.random() < 0.3:
                self.spawn_enemy_missile()

        # Update counter missiles
        for missile in self.counter_missiles[:]:
            missile['x'] += missile['vx']
            missile['y'] += missile['vy']

            # Check if reached target
            dx = missile['x'] - missile['target_x']
            dy = missile['y'] - missile['target_y']
            if math.sqrt(dx*dx + dy*dy) < 10:
                self.create_explosion(missile['target_x'], missile['target_y'], True)
                self.counter_missiles.remove(missile)

        # Update enemy missiles
        for missile in self.enemy_missiles[:]:
            missile['x'] += missile['vx']
            missile['y'] += missile['vy']

            # MIRV split
            if missile['is_mirv'] and not missile['mirv_split'] and missile['y'] > self.HEIGHT * 0.3:
                missile['mirv_split'] = True
                # Create 2 additional missiles
                for _ in range(2):
                    targets = []
                    for i, alive in enumerate(self.cities):
                        if alive:
                            targets.append(self.city_positions[i])
                    if targets:
                        target_x = random.choice(targets)
                        target_y = self.HEIGHT - self.GROUND_HEIGHT
                        dx = target_x - missile['x']
                        dy = target_y - missile['y']
                        dist = math.sqrt(dx*dx + dy*dy)
                        speed = self.enemy_missile_speed
                        self.enemy_missiles.append({
                            'x': missile['x'],
                            'y': missile['y'],
                            'vx': (dx/dist) * speed,
                            'vy': (dy/dist) * speed,
                            'start_x': missile['x'],
                            'start_y': missile['y'],
                            'is_mirv': False,
                            'mirv_split': False
                        })

            # Check if hit ground
            if missile['y'] >= self.HEIGHT - self.GROUND_HEIGHT:
                self.create_explosion(missile['x'], missile['y'], False)
                self.check_ground_impact(missile['x'])
                self.enemy_missiles.remove(missile)
                continue

            # Check if destroyed by explosion
            destroyed = False
            for exp in self.explosions:
                if exp['is_player']:
                    dx = missile['x'] - exp['x']
                    dy = missile['y'] - exp['y']
                    if math.sqrt(dx*dx + dy*dy) < exp['radius']:
                        self.score += 25
                        self.enemy_missiles.remove(missile)
                        destroyed = True
                        break

            if destroyed:
                continue

        # Update explosions
        for exp in self.explosions[:]:
            if exp['growing']:
                exp['radius'] += 2
                if exp['radius'] >= exp['max_radius']:
                    exp['growing'] = False
            else:
                exp['radius'] -= 1.5
                if exp['radius'] <= 0:
                    self.explosions.remove(exp)

        # Check for level complete
        if self.missiles_spawned >= self.missiles_to_spawn and len(self.enemy_missiles) == 0 and len(self.explosions) == 0:
            self.complete_level()

        # Check for game over
        if not any(self.cities):
            self.end_game()
            return

        self.draw()
        self.window.after(16, self.game_loop)

    def check_ground_impact(self, x):
        # Check if a city was hit
        for i, pos in enumerate(self.city_positions):
            if self.cities[i] and abs(x - pos) < 40:
                self.cities[i] = False
                return

        # Check if a battery was hit
        for i, pos in enumerate(self.battery_positions):
            if abs(x - pos) < 30:
                self.battery_ammo[i] = 0
                self.missiles_remaining = sum(self.battery_ammo)

    def complete_level(self):
        self.level_complete = True

        # Bonus points for surviving cities and remaining missiles
        city_bonus = sum(self.cities) * 100
        missile_bonus = self.missiles_remaining * 5
        self.score += city_bonus + missile_bonus

        # Show level complete message
        self.draw()
        self.canvas.create_rectangle(
            self.WIDTH//2 - 150, self.HEIGHT//2 - 80,
            self.WIDTH//2 + 150, self.HEIGHT//2 + 80,
            fill="#000040", outline="#00BFFF", width=3
        )

        self.canvas.create_text(
            self.WIDTH//2, self.HEIGHT//2 - 50,
            text=f"LEVEL {self.level} COMPLETE!",
            font=("Arial", 24, "bold"),
            fill="#00FF00"
        )

        self.canvas.create_text(
            self.WIDTH//2, self.HEIGHT//2 - 10,
            text=f"Cities Saved: {sum(self.cities)} (+{city_bonus})",
            font=("Arial", 16),
            fill="#00BFFF"
        )

        self.canvas.create_text(
            self.WIDTH//2, self.HEIGHT//2 + 20,
            text=f"Missiles Left: {self.missiles_remaining} (+{missile_bonus})",
            font=("Arial", 16),
            fill="#FFD700"
        )

        self.canvas.create_text(
            self.WIDTH//2, self.HEIGHT//2 + 60,
            text="Click to continue...",
            font=("Arial", 14),
            fill="#FFFFFF"
        )

        # Bind click to continue
        self.canvas.bind("<Button-1>", self.next_level)

    def next_level(self, event=None):
        self.level += 1
        self.init_level()
        self.canvas.bind("<Button-1>", self.fire_missile)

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

    def draw(self):
        self.canvas.delete("all")

        # Draw stars
        for x, y, size in self.stars:
            color = random.choice(["#FFFFFF", "#AAAAFF", "#FFAAAA"]) if random.random() < 0.01 else "#FFFFFF"
            self.canvas.create_oval(x, y, x + size, y + size, fill=color, outline="")

        # Draw ground
        self.draw_ground()

        # Draw cities
        for i, alive in enumerate(self.cities):
            self.draw_city(self.city_positions[i], alive)

        # Draw batteries
        for i, pos in enumerate(self.battery_positions):
            self.draw_battery(pos, i)

        # Draw enemy missile trails and missiles
        for missile in self.enemy_missiles:
            # Trail
            self.canvas.create_line(
                missile['start_x'], missile['start_y'],
                missile['x'], missile['y'],
                fill="#FF0000", width=2
            )
            # Missile head
            self.canvas.create_oval(
                missile['x'] - 3, missile['y'] - 3,
                missile['x'] + 3, missile['y'] + 3,
                fill="#FFFFFF", outline=""
            )

        # Draw counter missile trails and missiles
        for missile in self.counter_missiles:
            # Trail
            self.canvas.create_line(
                missile['start_x'], missile['start_y'],
                missile['x'], missile['y'],
                fill="#00FF00", width=2
            )
            # Missile head
            self.canvas.create_oval(
                missile['x'] - 2, missile['y'] - 2,
                missile['x'] + 2, missile['y'] + 2,
                fill="#00FF00", outline=""
            )
            # Target crosshair
            self.canvas.create_line(
                missile['target_x'] - 8, missile['target_y'],
                missile['target_x'] + 8, missile['target_y'],
                fill="#00FF00", width=1
            )
            self.canvas.create_line(
                missile['target_x'], missile['target_y'] - 8,
                missile['target_x'], missile['target_y'] + 8,
                fill="#00FF00", width=1
            )

        # Draw explosions
        for exp in self.explosions:
            # Multiple circles for explosion effect
            for i, color in enumerate(self.EXPLOSION_COLORS):
                r = exp['radius'] * (1 - i * 0.15)
                if r > 0:
                    self.canvas.create_oval(
                        exp['x'] - r, exp['y'] - r,
                        exp['x'] + r, exp['y'] + r,
                        fill=color, outline=""
                    )

        # Draw HUD
        self.draw_hud()

    def draw_ground(self):
        # Main ground
        self.canvas.create_rectangle(
            0, self.HEIGHT - self.GROUND_HEIGHT,
            self.WIDTH, self.HEIGHT,
            fill="#4a3728", outline=""
        )

        # Ground top layer
        self.canvas.create_rectangle(
            0, self.HEIGHT - self.GROUND_HEIGHT,
            self.WIDTH, self.HEIGHT - self.GROUND_HEIGHT + 10,
            fill="#6b4423", outline=""
        )

        # Ground texture lines
        for i in range(0, self.WIDTH, 50):
            self.canvas.create_line(
                i, self.HEIGHT - self.GROUND_HEIGHT + 10,
                i + 25, self.HEIGHT - 20,
                fill="#3d2817", width=1
            )

    def draw_city(self, x, alive):
        if alive:
            # City buildings
            buildings = [
                (-30, 35), (-20, 50), (-5, 40), (5, 55), (20, 45), (30, 35)
            ]

            for bx, height in buildings:
                # Building body
                self.canvas.create_rectangle(
                    x + bx - 8, self.HEIGHT - self.GROUND_HEIGHT - height,
                    x + bx + 8, self.HEIGHT - self.GROUND_HEIGHT,
                    fill="#00688B", outline="#00BFFF", width=1
                )

                # Windows
                for wy in range(10, height - 5, 12):
                    for wx in [-4, 4]:
                        color = "#FFFF00" if random.random() < 0.7 else "#000000"
                        self.canvas.create_rectangle(
                            x + bx + wx - 2, self.HEIGHT - self.GROUND_HEIGHT - height + wy,
                            x + bx + wx + 2, self.HEIGHT - self.GROUND_HEIGHT - height + wy + 6,
                            fill=color, outline=""
                        )
        else:
            # Destroyed city - rubble
            for i in range(-30, 35, 10):
                height = random.randint(5, 15)
                self.canvas.create_rectangle(
                    x + i - 5, self.HEIGHT - self.GROUND_HEIGHT - height,
                    x + i + 5, self.HEIGHT - self.GROUND_HEIGHT,
                    fill="#333333", outline=""
                )

    def draw_battery(self, x, idx):
        y = self.HEIGHT - self.GROUND_HEIGHT

        # Battery base
        self.canvas.create_polygon(
            x - 25, y,
            x - 20, y - 25,
            x + 20, y - 25,
            x + 25, y,
            fill="#8B7355", outline="#FFD700", width=2
        )

        # Battery top / launcher
        if self.battery_ammo[idx] > 0:
            self.canvas.create_oval(
                x - 15, y - 35,
                x + 15, y - 20,
                fill="#FFD700", outline="#FFA500", width=2
            )
        else:
            # Destroyed battery
            self.canvas.create_oval(
                x - 15, y - 35,
                x + 15, y - 20,
                fill="#333333", outline="#666666", width=2
            )

        # Ammo count
        self.canvas.create_text(
            x, y - 45,
            text=str(self.battery_ammo[idx]),
            font=("Arial", 12, "bold"),
            fill="#FFFFFF" if self.battery_ammo[idx] > 0 else "#666666"
        )

    def draw_hud(self):
        # Score
        self.canvas.create_text(
            10, 10,
            text=f"SCORE: {self.score}",
            font=("Arial", 18, "bold"),
            fill="#FFFFFF",
            anchor="nw"
        )

        # Level
        self.canvas.create_text(
            self.WIDTH // 2, 10,
            text=f"LEVEL {self.level}",
            font=("Arial", 18, "bold"),
            fill="#00BFFF",
            anchor="n"
        )

        # Missiles remaining
        self.canvas.create_text(
            self.WIDTH - 10, 10,
            text=f"MISSILES: {self.missiles_remaining}",
            font=("Arial", 18, "bold"),
            fill="#00FF00",
            anchor="ne"
        )

        # Cities remaining indicator
        cities_left = sum(self.cities)
        self.canvas.create_text(
            self.WIDTH // 2, 35,
            text=f"CITIES: {cities_left}",
            font=("Arial", 14),
            fill="#00BFFF" if cities_left > 2 else "#FF0000",
            anchor="n"
        )

    def draw_start_screen(self):
        self.canvas.delete("all")

        # Stars
        for x, y, size in self.stars:
            self.canvas.create_oval(x, y, x + size, y + size, fill="#FFFFFF", outline="")

        # Ground
        self.draw_ground()

        # Title
        self.canvas.create_text(
            self.WIDTH // 2, 120,
            text="MISSILE COMMAND",
            font=("Arial", 48, "bold"),
            fill="#FF0000"
        )

        self.canvas.create_text(
            self.WIDTH // 2, 170,
            text="DEFEND YOUR CITIES",
            font=("Arial", 20),
            fill="#00BFFF"
        )

        # Draw sample cities
        for pos in self.city_positions:
            self.draw_city(pos, True)

        # Draw batteries
        self.battery_ammo = [10, 10, 10]
        for i, pos in enumerate(self.battery_positions):
            self.draw_battery(pos, i)

        # Instructions
        instructions = [
            "LEFT CLICK - Fire missile from nearest battery",
            "RIGHT CLICK - Fire from center battery",
            "Destroy incoming missiles before they hit your cities!",
            "Bonus points for surviving cities and remaining missiles"
        ]

        for i, text in enumerate(instructions):
            self.canvas.create_text(
                self.WIDTH // 2, 280 + i * 30,
                text=text,
                font=("Arial", 14),
                fill="#FFFFFF"
            )

        # Start prompt
        self.canvas.create_text(
            self.WIDTH // 2, 450,
            text="Press ENTER or SPACE to Start",
            font=("Arial", 20, "bold"),
            fill="#FFD700"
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
            self.WIDTH//2 - 180, self.HEIGHT//2 - 100,
            self.WIDTH//2 + 180, self.HEIGHT//2 + 100,
            fill="#200000", outline="#FF0000", width=4
        )

        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2 - 60,
            text="THE END",
            font=("Arial", 42, "bold"),
            fill="#FF0000"
        )

        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2,
            text=f"Final Score: {self.score}",
            font=("Arial", 24),
            fill="#FFFFFF"
        )

        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2 + 35,
            text=f"Level Reached: {self.level}",
            font=("Arial", 18),
            fill="#00BFFF"
        )

        self.canvas.create_text(
            self.WIDTH // 2, self.HEIGHT // 2 + 75,
            text="Press ENTER to Play Again",
            font=("Arial", 14),
            fill="#FFD700"
        )


if __name__ == "__main__":
    MissileCommand()

