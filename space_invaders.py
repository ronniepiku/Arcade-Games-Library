import tkinter as tk
import random
import math


class SpaceInvaders:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Space Invaders")
        self.window.resizable(False, False)

        # Game settings
        self.width = 800
        self.height = 600
        self.player_speed = 15
        self.bullet_speed = 10
        self.enemy_bullet_speed = 5
        self.enemy_speed = 2
        self.enemy_drop = 20

        # Colors
        self.bg_color = "#0a0a1a"
        self.player_color = "#00ff88"
        self.enemy_color = "#ff6b6b"
        self.bullet_color = "#ffff00"
        self.enemy_bullet_color = "#ff4444"
        self.text_color = "#ffffff"
        self.shield_color = "#00aaff"

        # Power-up colors and types
        self.powerup_types = {
            "rapid_fire": {"color": "#ff00ff", "symbol": "R", "duration": 300},
            "shield": {"color": "#00ffff", "symbol": "S", "duration": 200},
            "multi_shot": {"color": "#ffaa00", "symbol": "M", "duration": 250},
            "extra_life": {"color": "#00ff00", "symbol": "+", "duration": 0},
            "slow_enemies": {"color": "#aaaaff", "symbol": "E", "duration": 200}
        }

        # Create canvas
        self.canvas = tk.Canvas(
            self.window,
            width=self.width,
            height=self.height,
            bg=self.bg_color,
            highlightthickness=0
        )
        self.canvas.pack()

        # Score and lives label
        self.info_frame = tk.Frame(self.window, bg=self.bg_color)
        self.info_frame.pack(fill=tk.X)

        self.score_label = tk.Label(
            self.info_frame,
            text="Score: 0",
            font=("Arial", 14, "bold"),
            fg=self.text_color,
            bg=self.bg_color
        )
        self.score_label.pack(side=tk.LEFT, padx=20)

        self.lives_label = tk.Label(
            self.info_frame,
            text="Lives: 3",
            font=("Arial", 14, "bold"),
            fg=self.text_color,
            bg=self.bg_color
        )
        self.lives_label.pack(side=tk.RIGHT, padx=20)

        self.level_label = tk.Label(
            self.info_frame,
            text="Level: 1",
            font=("Arial", 14, "bold"),
            fg=self.text_color,
            bg=self.bg_color
        )
        self.level_label.pack(side=tk.LEFT, padx=20)

        self.powerup_label = tk.Label(
            self.info_frame,
            text="",
            font=("Arial", 12, "bold"),
            fg="#ff00ff",
            bg=self.bg_color
        )
        self.powerup_label.pack(side=tk.LEFT, padx=20)

        # Key states
        self.keys = {"Left": False, "Right": False, "space": False}

        # Bind keys
        self.window.bind("<KeyPress-Left>", lambda e: self.key_press("Left"))
        self.window.bind("<KeyRelease-Left>", lambda e: self.key_release("Left"))
        self.window.bind("<KeyPress-Right>", lambda e: self.key_press("Right"))
        self.window.bind("<KeyRelease-Right>", lambda e: self.key_release("Right"))
        self.window.bind("<KeyPress-a>", lambda e: self.key_press("Left"))
        self.window.bind("<KeyRelease-a>", lambda e: self.key_release("Left"))
        self.window.bind("<KeyPress-d>", lambda e: self.key_press("Right"))
        self.window.bind("<KeyRelease-d>", lambda e: self.key_release("Right"))
        self.window.bind("<KeyPress-space>", lambda e: self.shoot())
        self.window.bind("<KeyPress-Return>", lambda e: self.restart_game())

        # Initialize game
        self.reset_game()

        # Start game loop
        self.game_loop()

    def key_press(self, key):
        self.keys[key] = True

    def key_release(self, key):
        self.keys[key] = False

    def reset_game(self):
        """Reset the game state."""
        # Player
        self.player_width = 50
        self.player_height = 20
        self.player_x = self.width // 2 - self.player_width // 2
        self.player_y = self.height - 60

        # Game state
        self.score = 0
        self.lives = 3
        self.level = 1
        self.game_over = False
        self.victory = False

        # Visual feedback
        self.hit_flash_timer = 0
        self.screen_shake = 0
        self.shake_offset_x = 0
        self.shake_offset_y = 0

        # Explosions and particles
        self.explosions = []
        self.particles = []

        # Power-ups
        self.powerups = []
        self.active_powerups = {}  # {type: frames_remaining}

        # Bullets
        self.bullets = []
        self.enemy_bullets = []
        self.shoot_cooldown = 0
        self.base_shoot_cooldown = 15

        # Enemies
        self.enemies = []
        self.enemy_direction = 1
        self.enemy_shoot_timer = 0
        self.create_enemies()

        # Shields
        self.shields = []
        self.create_shields()

        # Stars background with layers for parallax
        self.stars = []
        for _ in range(50):
            self.stars.append({
                "x": random.randint(0, self.width),
                "y": random.randint(0, self.height),
                "speed": 0.5,
                "size": 1,
                "brightness": random.randint(100, 200)
            })
        for _ in range(30):
            self.stars.append({
                "x": random.randint(0, self.width),
                "y": random.randint(0, self.height),
                "speed": 1,
                "size": 2,
                "brightness": random.randint(150, 255)
            })
        for _ in range(15):
            self.stars.append({
                "x": random.randint(0, self.width),
                "y": random.randint(0, self.height),
                "speed": 1.5,
                "size": 3,
                "brightness": 255
            })

        # Animation frame
        self.animation_frame = 0

    def create_enemies(self):
        """Create the enemy grid with progressive difficulty."""
        self.enemies = []
        enemy_width = 40
        enemy_height = 30

        # Progressive difficulty scaling
        # Rows increase every 2 levels, max 6
        base_rows = 3
        extra_rows = min((self.level - 1) // 2, 3)
        rows = base_rows + extra_rows

        # Columns increase every 3 levels, max 10
        cols = min(8 + (self.level - 1) // 3, 10)

        start_x = 50
        start_y = 50

        for row in range(rows):
            for col in range(cols):
                x = start_x + col * (enemy_width + 15)
                y = start_y + row * (enemy_height + 15)

                # Determine enemy type based on row and level
                # Types: 0=squid, 1=crab, 2=octopus, 3=elite, 4=bomber, 5=teleporter
                base_type = min(row // 2, 2)  # 0, 1, or 2 for basic types

                # Introduce special enemies at higher levels
                enemy_type = base_type
                behavior = "normal"  # normal, zigzag, dive, teleport, circle

                # Level 3+: Introduce zigzag movement for some enemies
                if self.level >= 3 and random.random() < 0.15 * (self.level / 10):
                    behavior = "zigzag"

                # Level 5+: Elite enemies (type 3) appear in top row
                if self.level >= 5 and row == 0 and random.random() < 0.3:
                    enemy_type = 3  # Elite
                    behavior = "zigzag"

                # Level 7+: Bomber enemies (type 4) that dive at player
                if self.level >= 7 and row <= 1 and random.random() < 0.2:
                    enemy_type = 4  # Bomber
                    behavior = "dive"

                # Level 10+: Teleporter enemies (type 5)
                if self.level >= 10 and random.random() < 0.15:
                    enemy_type = 5  # Teleporter
                    behavior = "teleport"

                # Level 15+: Circle movement for some enemies
                if self.level >= 15 and random.random() < 0.1:
                    behavior = "circle"

                # Calculate points based on enemy type
                base_points = {
                    0: 10, 1: 20, 2: 30,  # Basic enemies
                    3: 50,  # Elite
                    4: 40,  # Bomber
                    5: 60   # Teleporter
                }.get(enemy_type, 10)

                # Scale points with level
                points = base_points + (self.level - 1) * 5

                # Health scales with level and enemy type
                base_health = 1 + (self.level - 1) // 5
                health_multiplier = {0: 1, 1: 1, 2: 1, 3: 2, 4: 1.5, 5: 1}.get(enemy_type, 1)
                health = max(1, int(base_health * health_multiplier))

                # Speed multiplier for different behaviors
                speed_mult = {
                    "normal": 1.0,
                    "zigzag": 1.2,
                    "dive": 1.5,
                    "teleport": 0.8,
                    "circle": 1.3
                }.get(behavior, 1.0)

                self.enemies.append({
                    "x": x, "y": y,
                    "width": enemy_width, "height": enemy_height,
                    "type": enemy_type, "points": points,
                    "health": health, "max_health": health,
                    "hit_flash": 0,
                    "behavior": behavior,
                    "speed_mult": speed_mult,
                    "phase": random.uniform(0, 2 * math.pi),  # For oscillating movements
                    "dive_active": False,
                    "original_x": x,
                    "original_y": y,
                    "teleport_cooldown": random.randint(60, 180),
                    "circle_radius": random.randint(20, 40),
                    "circle_speed": random.uniform(0.02, 0.05)
                })

        # Add boss enemies every 5 levels
        if self.level % 5 == 0:
            self.spawn_boss()

    def spawn_boss(self):
        """Spawn a boss enemy for milestone levels."""
        boss_width = 80
        boss_height = 50
        x = self.width // 2 - boss_width // 2
        y = 30

        # Boss gets stronger every 5 levels
        boss_tier = self.level // 5
        health = 10 + boss_tier * 5
        points = 500 + boss_tier * 200

        self.enemies.append({
            "x": x, "y": y,
            "width": boss_width, "height": boss_height,
            "type": 6,  # Boss type
            "points": points,
            "health": health, "max_health": health,
            "hit_flash": 0,
            "behavior": "boss",
            "speed_mult": 1.0,
            "phase": 0,
            "dive_active": False,
            "original_x": x,
            "original_y": y,
            "teleport_cooldown": 0,
            "circle_radius": 0,
            "circle_speed": 0,
            "boss_attack_timer": 60,
            "boss_pattern": 0
        })

    def create_shields(self):
        """Create protective shields."""
        self.shields = []
        shield_width = 80
        shield_height = 40
        num_shields = 4
        spacing = self.width // (num_shields + 1)

        for i in range(num_shields):
            x = spacing * (i + 1) - shield_width // 2
            y = self.height - 150
            # Each shield is made of blocks
            for bx in range(0, shield_width, 10):
                for by in range(0, shield_height, 10):
                    # Create arch shape
                    if by < 10 and (bx < 20 or bx >= shield_width - 20):
                        continue
                    if by >= shield_height - 10 and bx >= 25 and bx < shield_width - 25:
                        continue
                    self.shields.append({
                        "x": x + bx, "y": y + by,
                        "width": 10, "height": 10,
                        "health": 3 + self.level // 3  # Stronger shields at higher levels
                    })

    def shoot(self):
        """Player shoots a bullet."""
        if not self.game_over and self.shoot_cooldown <= 0:
            bullet_x = self.player_x + self.player_width // 2 - 3
            bullet_y = self.player_y - 10

            # Check for multi-shot power-up
            if "multi_shot" in self.active_powerups:
                # Triple shot
                self.bullets.append({"x": bullet_x - 15, "y": bullet_y, "width": 6, "height": 15, "dx": -1})
                self.bullets.append({"x": bullet_x, "y": bullet_y, "width": 6, "height": 15, "dx": 0})
                self.bullets.append({"x": bullet_x + 15, "y": bullet_y, "width": 6, "height": 15, "dx": 1})
            else:
                self.bullets.append({"x": bullet_x, "y": bullet_y, "width": 6, "height": 15, "dx": 0})

            # Rapid fire reduces cooldown
            if "rapid_fire" in self.active_powerups:
                self.shoot_cooldown = self.base_shoot_cooldown // 3
            else:
                self.shoot_cooldown = self.base_shoot_cooldown

    def enemy_shoot(self):
        """Random enemy shoots."""
        if self.enemies and self.enemy_shoot_timer <= 0:
            # Pick a random enemy from the bottom rows
            bottom_enemies = {}
            for enemy in self.enemies:
                col = enemy["x"]
                if col not in bottom_enemies or enemy["y"] > bottom_enemies[col]["y"]:
                    bottom_enemies[col] = enemy

            if bottom_enemies:
                # Number of shooters scales with level
                num_shooters = min(1 + self.level // 3, 3)
                shooters = random.sample(list(bottom_enemies.values()), min(num_shooters, len(bottom_enemies)))
                for shooter in shooters:
                    bullet_x = shooter["x"] + shooter["width"] // 2 - 3
                    bullet_y = shooter["y"] + shooter["height"]
                    self.enemy_bullets.append({"x": bullet_x, "y": bullet_y, "width": 6, "height": 15})
                self.enemy_shoot_timer = max(40 - self.level * 3, 12)  # Faster shooting at higher levels

    def spawn_powerup(self, x, y):
        """Spawn a random power-up at the given position."""
        # Drop rate scales with level: starts at 3% and increases to 15% by level 10+
        base_drop_rate = 0.03  # 3% at level 1
        max_drop_rate = 0.10   # 15% cap
        # Increase by ~1.3% per level
        drop_rate = min(base_drop_rate + (self.level - 1) * 0.013, max_drop_rate)

        if random.random() < drop_rate:
            powerup_type = random.choice(list(self.powerup_types.keys()))
            self.powerups.append({
                "x": x, "y": y,
                "width": 25, "height": 25,
                "type": powerup_type,
                "speed": 2,
                "pulse": 0
            })

    def create_explosion(self, x, y, size=1, color="#ff6600"):
        """Create an explosion effect."""
        self.explosions.append({
            "x": x, "y": y,
            "radius": 5,
            "max_radius": 20 * size,
            "color": color,
            "alpha": 255
        })
        # Add particles
        for _ in range(int(8 * size)):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 5) * size
            self.particles.append({
                "x": x, "y": y,
                "dx": math.cos(angle) * speed,
                "dy": math.sin(angle) * speed,
                "life": random.randint(15, 30),
                "color": color,
                "size": random.randint(2, 4)
            })

    def restart_game(self):
        """Restart the game."""
        if self.game_over or self.victory:
            self.reset_game()

    def next_level(self):
        """Advance to next level."""
        self.level += 1
        self.bullets = []
        self.enemy_bullets = []
        self.powerups = []
        self.enemy_direction = 1
        self.create_enemies()
        self.create_shields()

        # Small bonus for completing level
        self.score += self.level * 100

    def move_player(self):
        """Move player based on key states."""
        if self.keys["Left"] and self.player_x > 0:
            self.player_x -= self.player_speed
        if self.keys["Right"] and self.player_x < self.width - self.player_width:
            self.player_x += self.player_speed

    def move_bullets(self):
        """Move all bullets."""
        # Player bullets
        for bullet in self.bullets[:]:
            bullet["y"] -= self.bullet_speed
            # Apply horizontal movement for multi-shot
            if "dx" in bullet:
                bullet["x"] += bullet["dx"]
            if bullet["y"] < 0 or bullet["x"] < 0 or bullet["x"] > self.width:
                self.bullets.remove(bullet)

        # Enemy bullets
        for bullet in self.enemy_bullets[:]:
            bullet["y"] += self.enemy_bullet_speed
            # Apply horizontal movement for spread shots
            if "dx" in bullet:
                bullet["x"] += bullet["dx"]
            if bullet["y"] > self.height or bullet["x"] < -20 or bullet["x"] > self.width + 20:
                self.enemy_bullets.remove(bullet)

    def move_enemies(self):
        """Move enemies with various behavior patterns."""
        if not self.enemies:
            return

        # Check if any normal enemy hits the edge (for standard movement)
        move_down = False
        for enemy in self.enemies:
            if enemy["behavior"] in ["normal", "zigzag"]:
                if enemy["x"] + enemy["width"] >= self.width - 10 and self.enemy_direction > 0:
                    move_down = True
                    break
                if enemy["x"] <= 10 and self.enemy_direction < 0:
                    move_down = True
                    break

        # Calculate base speed (slowed if power-up active)
        base_speed = self.enemy_speed + self.level * 0.3
        if "slow_enemies" in self.active_powerups:
            base_speed *= 0.5

        # Move each enemy according to its behavior
        for enemy in self.enemies:
            behavior = enemy.get("behavior", "normal")
            speed_mult = enemy.get("speed_mult", 1.0)
            speed = base_speed * speed_mult
            enemy["phase"] = enemy.get("phase", 0) + 0.1

            if behavior == "normal":
                # Standard space invaders movement
                if move_down:
                    enemy["y"] += self.enemy_drop
                else:
                    enemy["x"] += speed * self.enemy_direction

            elif behavior == "zigzag":
                # Move side to side with wave pattern
                if move_down:
                    enemy["y"] += self.enemy_drop
                else:
                    enemy["x"] += speed * self.enemy_direction
                # Add vertical zigzag
                enemy["y"] += math.sin(enemy["phase"]) * 2

            elif behavior == "dive":
                # Bomber dive attack
                if not enemy.get("dive_active", False):
                    # Normal movement until triggered
                    if move_down:
                        enemy["y"] += self.enemy_drop
                    else:
                        enemy["x"] += speed * self.enemy_direction

                    # Chance to start dive when above player
                    if abs(enemy["x"] + enemy["width"] // 2 - self.player_x - self.player_width // 2) < 50:
                        if random.random() < 0.02:  # 2% chance per frame
                            enemy["dive_active"] = True
                            enemy["dive_target_x"] = self.player_x + self.player_width // 2
                else:
                    # Diving towards player
                    target_x = enemy.get("dive_target_x", self.player_x)
                    dx = target_x - enemy["x"] - enemy["width"] // 2
                    enemy["x"] += math.copysign(min(abs(dx), speed * 2), dx)
                    enemy["y"] += speed * 3  # Fast downward movement

                    # Reset if goes off screen
                    if enemy["y"] > self.height:
                        enemy["y"] = enemy["original_y"]
                        enemy["x"] = enemy["original_x"]
                        enemy["dive_active"] = False

            elif behavior == "teleport":
                # Normal movement with periodic teleportation
                if move_down:
                    enemy["y"] += self.enemy_drop
                else:
                    enemy["x"] += speed * self.enemy_direction * 0.5  # Slower base movement

                # Teleport countdown
                enemy["teleport_cooldown"] = enemy.get("teleport_cooldown", 100) - 1
                if enemy["teleport_cooldown"] <= 0:
                    # Teleport to random position
                    old_x, old_y = enemy["x"], enemy["y"]
                    enemy["x"] = random.randint(50, self.width - 50 - enemy["width"])
                    enemy["y"] = max(30, min(enemy["y"] + random.randint(-50, 50), self.height // 2))
                    enemy["teleport_cooldown"] = random.randint(90, 180)
                    # Visual effect for teleport
                    self.create_explosion(old_x + enemy["width"] // 2, old_y + enemy["height"] // 2,
                                         size=0.5, color="#aa00ff")

            elif behavior == "circle":
                # Circular movement pattern
                center_x = enemy.get("original_x", enemy["x"])
                center_y = enemy.get("original_y", enemy["y"])
                radius = enemy.get("circle_radius", 30)
                circle_speed = enemy.get("circle_speed", 0.03)

                enemy["x"] = center_x + math.cos(enemy["phase"] * circle_speed * 60) * radius
                enemy["y"] = center_y + math.sin(enemy["phase"] * circle_speed * 60) * radius * 0.5

                # Also drift with main group
                if move_down:
                    enemy["original_y"] += self.enemy_drop
                else:
                    enemy["original_x"] += speed * self.enemy_direction * 0.5

            elif behavior == "boss":
                # Boss movement pattern - moves side to side independently
                enemy["phase"] += 0.02
                enemy["x"] = self.width // 2 - enemy["width"] // 2 + math.sin(enemy["phase"]) * 200

                # Boss attack patterns
                enemy["boss_attack_timer"] = enemy.get("boss_attack_timer", 60) - 1
                if enemy["boss_attack_timer"] <= 0:
                    self.boss_attack(enemy)
                    enemy["boss_attack_timer"] = max(30, 90 - self.level * 2)
                    enemy["boss_pattern"] = (enemy.get("boss_pattern", 0) + 1) % 3

            # Update hit flash
            if enemy["hit_flash"] > 0:
                enemy["hit_flash"] -= 1

        if move_down:
            self.enemy_direction *= -1

        # Check if enemies reached the bottom
        for enemy in self.enemies:
            if enemy["y"] + enemy["height"] >= self.player_y:
                self.lives = 0
                self.game_over = True

    def boss_attack(self, boss):
        """Boss performs a special attack."""
        pattern = boss.get("boss_pattern", 0)
        boss_center_x = boss["x"] + boss["width"] // 2
        boss_bottom_y = boss["y"] + boss["height"]

        if pattern == 0:
            # Spread shot
            for angle in range(-30, 31, 15):
                rad = math.radians(angle)
                dx = math.sin(rad) * 3
                self.enemy_bullets.append({
                    "x": boss_center_x - 3,
                    "y": boss_bottom_y,
                    "width": 8, "height": 20,
                    "dx": dx
                })
        elif pattern == 1:
            # Rapid fire straight down
            for i in range(3):
                self.enemy_bullets.append({
                    "x": boss_center_x - 20 + i * 20 - 3,
                    "y": boss_bottom_y,
                    "width": 6, "height": 15,
                    "dx": 0
                })
        elif pattern == 2:
            # Aimed shot at player
            dx = (self.player_x + self.player_width // 2 - boss_center_x) / 50
            dx = max(-5, min(5, dx))  # Clamp
            self.enemy_bullets.append({
                "x": boss_center_x - 4,
                "y": boss_bottom_y,
                "width": 10, "height": 25,
                "dx": dx
            })

    def move_powerups(self):
        """Move power-ups downward."""
        for powerup in self.powerups[:]:
            powerup["y"] += powerup["speed"]
            powerup["pulse"] = (powerup["pulse"] + 0.2) % (2 * math.pi)
            if powerup["y"] > self.height:
                self.powerups.remove(powerup)

    def update_effects(self):
        """Update visual effects."""
        # Update explosions
        for explosion in self.explosions[:]:
            explosion["radius"] += 2
            explosion["alpha"] -= 15
            if explosion["alpha"] <= 0 or explosion["radius"] >= explosion["max_radius"]:
                self.explosions.remove(explosion)

        # Update particles
        for particle in self.particles[:]:
            particle["x"] += particle["dx"]
            particle["y"] += particle["dy"]
            particle["dy"] += 0.2  # Gravity
            particle["life"] -= 1
            if particle["life"] <= 0:
                self.particles.remove(particle)

        # Update screen shake
        if self.screen_shake > 0:
            self.screen_shake -= 1
            self.shake_offset_x = random.randint(-5, 5)
            self.shake_offset_y = random.randint(-5, 5)
        else:
            self.shake_offset_x = 0
            self.shake_offset_y = 0

        # Update hit flash
        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= 1

        # Update active power-ups
        expired = []
        for powerup_type, frames in self.active_powerups.items():
            self.active_powerups[powerup_type] = frames - 1
            if frames <= 1:
                expired.append(powerup_type)
        for powerup_type in expired:
            del self.active_powerups[powerup_type]

        # Update stars for parallax effect
        for star in self.stars:
            star["y"] += star["speed"]
            if star["y"] > self.height:
                star["y"] = 0
                star["x"] = random.randint(0, self.width)

    def check_collisions(self):
        """Check all collisions."""
        # Bullet vs Enemy
        for bullet in self.bullets[:]:
            for enemy in self.enemies[:]:
                if self.collides(bullet, enemy):
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    enemy["health"] -= 1
                    enemy["hit_flash"] = 5

                    if enemy["health"] <= 0:
                        # Create explosion at enemy position
                        self.create_explosion(
                            enemy["x"] + enemy["width"] // 2,
                            enemy["y"] + enemy["height"] // 2,
                            size=1.2
                        )
                        # Chance to spawn power-up
                        self.spawn_powerup(
                            enemy["x"] + enemy["width"] // 2,
                            enemy["y"] + enemy["height"] // 2
                        )
                        self.enemies.remove(enemy)
                        self.score += enemy["points"]
                    break

        # Bullet vs Shield
        for bullet in self.bullets[:]:
            for shield in self.shields[:]:
                if self.collides(bullet, shield):
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    shield["health"] -= 1
                    if shield["health"] <= 0:
                        self.shields.remove(shield)
                    break

        # Enemy bullet vs Player
        player_rect = {
            "x": self.player_x, "y": self.player_y,
            "width": self.player_width, "height": self.player_height
        }

        # Check if shield power-up is active
        has_shield = "shield" in self.active_powerups

        for bullet in self.enemy_bullets[:]:
            if self.collides(bullet, player_rect):
                self.enemy_bullets.remove(bullet)
                if has_shield:
                    # Shield absorbs hit
                    self.create_explosion(bullet["x"], bullet["y"], size=0.5, color="#00ffff")
                else:
                    self.lives -= 1
                    self.hit_flash_timer = 20  # Flash for 20 frames
                    self.screen_shake = 15  # Shake screen for 15 frames
                    self.create_explosion(
                        self.player_x + self.player_width // 2,
                        self.player_y,
                        size=0.8,
                        color="#00ff88"
                    )
                    if self.lives <= 0:
                        self.game_over = True
                        self.create_explosion(
                            self.player_x + self.player_width // 2,
                            self.player_y + self.player_height // 2,
                            size=2,
                            color="#ff0000"
                        )
                break

        # Enemy bullet vs Shield
        for bullet in self.enemy_bullets[:]:
            for shield in self.shields[:]:
                if self.collides(bullet, shield):
                    if bullet in self.enemy_bullets:
                        self.enemy_bullets.remove(bullet)
                    shield["health"] -= 1
                    if shield["health"] <= 0:
                        self.shields.remove(shield)
                    break

        # Power-up vs Player
        for powerup in self.powerups[:]:
            if self.collides(powerup, player_rect):
                self.powerups.remove(powerup)
                self.activate_powerup(powerup["type"])
                # Visual feedback
                self.create_explosion(
                    powerup["x"] + powerup["width"] // 2,
                    powerup["y"] + powerup["height"] // 2,
                    size=0.5,
                    color=self.powerup_types[powerup["type"]]["color"]
                )

    def activate_powerup(self, powerup_type):
        """Activate a power-up."""
        powerup_info = self.powerup_types[powerup_type]

        if powerup_type == "extra_life":
            self.lives += 1
        else:
            self.active_powerups[powerup_type] = powerup_info["duration"]

    def collides(self, rect1, rect2):
        """Check if two rectangles collide."""
        return (rect1["x"] < rect2["x"] + rect2["width"] and
                rect1["x"] + rect1["width"] > rect2["x"] and
                rect1["y"] < rect2["y"] + rect2["height"] and
                rect1["y"] + rect1["height"] > rect2["y"])

    def draw(self):
        """Draw the game state."""
        self.canvas.delete("all")

        # Apply screen shake offset
        offset_x = self.shake_offset_x
        offset_y = self.shake_offset_y

        # Draw background gradient (simulated with rectangles)
        for i in range(10):
            color_val = int(10 + i * 2)
            color = f"#{color_val:02x}{color_val:02x}{color_val + 10:02x}"
            self.canvas.create_rectangle(
                0, i * 60, self.width, (i + 1) * 60,
                fill=color, outline=""
            )

        # Draw stars with parallax
        for star in self.stars:
            brightness = star["brightness"]
            color = f"#{brightness:02x}{brightness:02x}{brightness:02x}"
            x = star["x"] + offset_x
            y = star["y"] + offset_y
            size = star["size"]
            self.canvas.create_oval(
                x, y, x + size, y + size,
                fill=color, outline=""
            )

        # Draw shields with glow effect
        for shield in self.shields:
            max_health = 3 + self.level // 3
            health_ratio = shield["health"] / max_health
            green = int(150 * health_ratio)
            blue = int(255 * health_ratio)
            color = f"#00{green:02x}{blue:02x}"

            # Glow effect
            if health_ratio > 0.5:
                glow_color = f"#00{green // 2:02x}{blue // 2:02x}"
                self.canvas.create_rectangle(
                    shield["x"] + offset_x - 2, shield["y"] + offset_y - 2,
                    shield["x"] + shield["width"] + offset_x + 2,
                    shield["y"] + shield["height"] + offset_y + 2,
                    fill=glow_color, outline=""
                )

            self.canvas.create_rectangle(
                shield["x"] + offset_x, shield["y"] + offset_y,
                shield["x"] + shield["width"] + offset_x,
                shield["y"] + shield["height"] + offset_y,
                fill=color, outline=""
            )

        # Draw enemies
        for enemy in self.enemies:
            # Flash white when hit
            if enemy["hit_flash"] > 0:
                flash_color = "#ffffff"
            else:
                flash_color = None

            if enemy["type"] == 0:
                self.draw_squid(enemy, offset_x, offset_y, flash_color)
            elif enemy["type"] == 1:
                self.draw_crab(enemy, offset_x, offset_y, flash_color)
            elif enemy["type"] == 2:
                self.draw_octopus(enemy, offset_x, offset_y, flash_color)
            elif enemy["type"] == 3:
                self.draw_elite(enemy, offset_x, offset_y, flash_color)
            elif enemy["type"] == 4:
                self.draw_bomber(enemy, offset_x, offset_y, flash_color)
            elif enemy["type"] == 5:
                self.draw_teleporter(enemy, offset_x, offset_y, flash_color)
            elif enemy["type"] == 6:
                self.draw_boss(enemy, offset_x, offset_y, flash_color)

            # Draw health bar for enemies with more than 1 health
            if enemy["max_health"] > 1:
                bar_width = enemy["width"] - 4
                bar_height = 3
                health_ratio = enemy["health"] / enemy["max_health"]
                self.canvas.create_rectangle(
                    enemy["x"] + offset_x + 2, enemy["y"] + offset_y - 6,
                    enemy["x"] + offset_x + 2 + bar_width, enemy["y"] + offset_y - 6 + bar_height,
                    fill="#333333", outline=""
                )
                self.canvas.create_rectangle(
                    enemy["x"] + offset_x + 2, enemy["y"] + offset_y - 6,
                    enemy["x"] + offset_x + 2 + bar_width * health_ratio,
                    enemy["y"] + offset_y - 6 + bar_height,
                    fill="#ff4444", outline=""
                )

            # Draw behavior indicator for special enemies
            behavior = enemy.get("behavior", "normal")
            if behavior != "normal" and behavior != "boss":
                indicator_colors = {
                    "zigzag": "#ffff00",
                    "dive": "#ff0000",
                    "teleport": "#aa00ff",
                    "circle": "#00ffff"
                }
                if behavior in indicator_colors:
                    self.canvas.create_oval(
                        enemy["x"] + offset_x + enemy["width"] - 8,
                        enemy["y"] + offset_y - 8,
                        enemy["x"] + offset_x + enemy["width"],
                        enemy["y"] + offset_y,
                        fill=indicator_colors[behavior], outline=""
                    )

        # Draw power-ups
        for powerup in self.powerups:
            self.draw_powerup(powerup, offset_x, offset_y)

        # Draw player (with hit flash effect)
        self.draw_player(offset_x, offset_y)

        # Draw player bullets with glow
        for bullet in self.bullets:
            # Glow
            self.canvas.create_oval(
                bullet["x"] + offset_x - 3, bullet["y"] + offset_y - 3,
                bullet["x"] + bullet["width"] + offset_x + 3,
                bullet["y"] + bullet["height"] + offset_y + 3,
                fill="#444400", outline=""
            )
            self.canvas.create_rectangle(
                bullet["x"] + offset_x, bullet["y"] + offset_y,
                bullet["x"] + bullet["width"] + offset_x,
                bullet["y"] + bullet["height"] + offset_y,
                fill=self.bullet_color, outline=""
            )

        # Draw enemy bullets with glow
        for bullet in self.enemy_bullets:
            # Glow
            self.canvas.create_oval(
                bullet["x"] + offset_x - 2, bullet["y"] + offset_y - 2,
                bullet["x"] + bullet["width"] + offset_x + 2,
                bullet["y"] + bullet["height"] + offset_y + 2,
                fill="#440000", outline=""
            )
            self.canvas.create_rectangle(
                bullet["x"] + offset_x, bullet["y"] + offset_y,
                bullet["x"] + bullet["width"] + offset_x,
                bullet["y"] + bullet["height"] + offset_y,
                fill=self.enemy_bullet_color, outline=""
            )

        # Draw explosions
        for explosion in self.explosions:
            alpha = explosion["alpha"]
            # Simulate alpha with color intensity
            intensity = int(255 * (alpha / 255))
            if explosion["color"] == "#ff6600":
                color = f"#{intensity:02x}{intensity // 2:02x}00"
            elif explosion["color"] == "#00ff88":
                color = f"#00{intensity:02x}{intensity // 2:02x}"
            elif explosion["color"] == "#00ffff":
                color = f"#00{intensity:02x}{intensity:02x}"
            elif explosion["color"] == "#ff0000":
                color = f"#{intensity:02x}0000"
            else:
                color = explosion["color"]

            self.canvas.create_oval(
                explosion["x"] - explosion["radius"] + offset_x,
                explosion["y"] - explosion["radius"] + offset_y,
                explosion["x"] + explosion["radius"] + offset_x,
                explosion["y"] + explosion["radius"] + offset_y,
                fill="", outline=color, width=2
            )

        # Draw particles
        for particle in self.particles:
            life_ratio = particle["life"] / 30
            size = int(particle["size"] * life_ratio)
            if size > 0:
                self.canvas.create_oval(
                    particle["x"] - size + offset_x,
                    particle["y"] - size + offset_y,
                    particle["x"] + size + offset_x,
                    particle["y"] + size + offset_y,
                    fill=particle["color"], outline=""
                )

        # Draw active power-up indicators
        self.draw_powerup_indicators()

        # Update labels
        self.score_label.config(text=f"Score: {self.score}")
        lives_color = "#ff0000" if self.hit_flash_timer > 0 else self.text_color
        self.lives_label.config(text=f"Lives: {self.lives}", fg=lives_color)
        self.level_label.config(text=f"Level: {self.level}")

        # Draw hit overlay
        if self.hit_flash_timer > 0:
            alpha = int(100 * (self.hit_flash_timer / 20))
            # Draw red border flash
            self.canvas.create_rectangle(
                0, 0, self.width, 10,
                fill="#ff0000", outline=""
            )
            self.canvas.create_rectangle(
                0, self.height - 10, self.width, self.height,
                fill="#ff0000", outline=""
            )
            self.canvas.create_rectangle(
                0, 0, 10, self.height,
                fill="#ff0000", outline=""
            )
            self.canvas.create_rectangle(
                self.width - 10, 0, self.width, self.height,
                fill="#ff0000", outline=""
            )

        # Draw game over or victory screen
        if self.game_over:
            self.draw_overlay("GAME OVER", f"Final Score: {self.score}", "Press ENTER to restart")

    def draw_powerup_indicators(self):
        """Draw indicators for active power-ups."""
        y_offset = 30
        for powerup_type, frames in self.active_powerups.items():
            info = self.powerup_types[powerup_type]
            # Calculate remaining time as percentage
            percent = frames / info["duration"] * 100

            # Draw indicator bar
            bar_width = 80
            bar_height = 8
            x = 20
            y = y_offset

            # Background
            self.canvas.create_rectangle(
                x, y, x + bar_width, y + bar_height,
                fill="#333333", outline=""
            )
            # Fill
            fill_width = bar_width * (frames / info["duration"])
            self.canvas.create_rectangle(
                x, y, x + fill_width, y + bar_height,
                fill=info["color"], outline=""
            )
            # Label
            self.canvas.create_text(
                x + bar_width + 10, y + bar_height // 2,
                text=powerup_type.replace("_", " ").title(),
                font=("Arial", 8),
                fill=info["color"],
                anchor="w"
            )

            y_offset += 15

    def draw_powerup(self, powerup, offset_x, offset_y):
        """Draw a power-up with pulsing effect."""
        info = self.powerup_types[powerup["type"]]
        pulse_scale = 1 + 0.2 * math.sin(powerup["pulse"])

        x = powerup["x"] + offset_x
        y = powerup["y"] + offset_y
        w = powerup["width"] * pulse_scale
        h = powerup["height"] * pulse_scale

        # Outer glow
        self.canvas.create_oval(
            x - w // 2 - 5, y - h // 2 - 5,
            x + w // 2 + 5, y + h // 2 + 5,
            fill="", outline=info["color"], width=2
        )

        # Inner circle
        self.canvas.create_oval(
            x - w // 2, y - h // 2,
            x + w // 2, y + h // 2,
            fill=info["color"], outline="#ffffff", width=2
        )

        # Symbol
        self.canvas.create_text(
            x, y,
            text=info["symbol"],
            font=("Arial", 12, "bold"),
            fill="#ffffff"
        )

    def draw_overlay(self, title, subtitle, instruction):
        """Draw an overlay message."""
        self.canvas.create_rectangle(
            self.width // 4, self.height // 3,
            3 * self.width // 4, 2 * self.height // 3,
            fill="#1a1a2e", outline=self.text_color, width=2
        )
        self.canvas.create_text(
            self.width // 2, self.height // 2 - 30,
            text=title,
            font=("Arial", 32, "bold"),
            fill=self.enemy_color
        )
        self.canvas.create_text(
            self.width // 2, self.height // 2 + 10,
            text=subtitle,
            font=("Arial", 16),
            fill=self.text_color
        )
        self.canvas.create_text(
            self.width // 2, self.height // 2 + 50,
            text=instruction,
            font=("Arial", 14),
            fill=self.text_color
        )

    def draw_player(self, offset_x, offset_y):
        """Draw the player ship."""
        x, y = self.player_x + offset_x, self.player_y + offset_y
        w, h = self.player_width, self.player_height

        # Hit flash effect
        if self.hit_flash_timer > 0 and self.hit_flash_timer % 4 < 2:
            main_color = "#ff0000"
            outline_color = "#ff4444"
        else:
            main_color = self.player_color
            outline_color = "#00ffaa"

        # Engine glow
        glow_intensity = 0.5 + 0.5 * math.sin(self.animation_frame * 0.3)
        glow_color = f"#00{int(100 * glow_intensity):02x}00"
        self.canvas.create_oval(
            x + w // 2 - 8, y + h - 5,
            x + w // 2 + 8, y + h + 10,
            fill=glow_color, outline=""
        )

        # Ship body - more detailed
        body_points = [
            x + w // 2, y - 5,           # Nose
            x + w - 5, y + h - 5,        # Right wing tip
            x + w - 10, y + h,           # Right wing inner
            x + w // 2 + 5, y + h - 3,   # Right body
            x + w // 2, y + h + 5,       # Engine
            x + w // 2 - 5, y + h - 3,   # Left body
            x + 10, y + h,               # Left wing inner
            x + 5, y + h - 5             # Left wing tip
        ]
        self.canvas.create_polygon(body_points, fill=main_color, outline=outline_color, width=2)

        # Cockpit window
        self.canvas.create_oval(
            x + w // 2 - 6, y + 3,
            x + w // 2 + 6, y + 13,
            fill="#00ddff", outline="#00ffff", width=1
        )

        # Wing details
        self.canvas.create_line(
            x + 8, y + h - 3, x + w // 2 - 5, y + 5,
            fill=outline_color, width=1
        )
        self.canvas.create_line(
            x + w - 8, y + h - 3, x + w // 2 + 5, y + 5,
            fill=outline_color, width=1
        )

        # Shield effect if active
        if "shield" in self.active_powerups:
            shield_pulse = 1 + 0.1 * math.sin(self.animation_frame * 0.5)
            shield_radius = 35 * shield_pulse
            self.canvas.create_oval(
                x + w // 2 - shield_radius, y + h // 2 - shield_radius + 5,
                x + w // 2 + shield_radius, y + h // 2 + shield_radius + 5,
                fill="", outline="#00ffff", width=2, dash=(5, 3)
            )

    def draw_squid(self, enemy, offset_x, offset_y, flash_color=None):
        """Draw squid-type enemy with animation."""
        x, y = enemy["x"] + offset_x, enemy["y"] + offset_y
        w, h = enemy["width"], enemy["height"]

        color = flash_color if flash_color else "#ff4444"
        dark_color = flash_color if flash_color else "#cc2222"

        # Animated wobble
        wobble = math.sin(self.animation_frame * 0.2 + x * 0.1) * 2

        # Body (dome shape)
        self.canvas.create_arc(
            x + 3, y, x + w - 3, y + h - 8,
            start=0, extent=180,
            fill=color, outline=dark_color, width=2
        )

        # Tentacles with animation
        for i in range(4):
            tx = x + 8 + i * 8
            wave = math.sin(self.animation_frame * 0.3 + i) * 3
            points = [
                tx, y + h - 12,
                tx + wave, y + h - 6,
                tx + 4 + wave, y + h
            ]
            self.canvas.create_line(points, fill=color, width=3, smooth=True)

        # Eyes with glow
        eye_y = y + 8 + wobble
        self.canvas.create_oval(x + 10, eye_y, x + 18, eye_y + 8, fill="#ffffff", outline="")
        self.canvas.create_oval(x + 22, eye_y, x + 30, eye_y + 8, fill="#ffffff", outline="")
        # Pupils
        self.canvas.create_oval(x + 13, eye_y + 2, x + 17, eye_y + 6, fill="#000000", outline="")
        self.canvas.create_oval(x + 25, eye_y + 2, x + 29, eye_y + 6, fill="#000000", outline="")

    def draw_crab(self, enemy, offset_x, offset_y, flash_color=None):
        """Draw crab-type enemy with animation."""
        x, y = enemy["x"] + offset_x, enemy["y"] + offset_y
        w, h = enemy["width"], enemy["height"]

        color = flash_color if flash_color else "#ff8844"
        dark_color = flash_color if flash_color else "#dd6622"

        # Animated claw movement
        claw_angle = math.sin(self.animation_frame * 0.15) * 10

        # Body (hexagonal)
        body_points = [
            x + w // 2, y + 2,
            x + w - 8, y + 8,
            x + w - 8, y + h - 12,
            x + w // 2, y + h - 8,
            x + 8, y + h - 12,
            x + 8, y + 8
        ]
        self.canvas.create_polygon(body_points, fill=color, outline=dark_color, width=2)

        # Claws with rotation
        # Left claw
        self.canvas.create_oval(x - 2, y + 6 + claw_angle, x + 14, y + 22 + claw_angle,
                                fill=color, outline=dark_color, width=2)
        self.canvas.create_line(x + 2, y + 14 + claw_angle, x + 10, y + 14 + claw_angle,
                                fill=dark_color, width=2)
        # Right claw
        self.canvas.create_oval(x + w - 14, y + 6 - claw_angle, x + w + 2, y + 22 - claw_angle,
                                fill=color, outline=dark_color, width=2)
        self.canvas.create_line(x + w - 10, y + 14 - claw_angle, x + w - 2, y + 14 - claw_angle,
                                fill=dark_color, width=2)

        # Eyes
        self.canvas.create_oval(x + 12, y + 8, x + 18, y + 14, fill="#ffffff", outline="")
        self.canvas.create_oval(x + 22, y + 8, x + 28, y + 14, fill="#ffffff", outline="")
        self.canvas.create_oval(x + 14, y + 9, x + 17, y + 13, fill="#000000", outline="")
        self.canvas.create_oval(x + 24, y + 9, x + 27, y + 13, fill="#000000", outline="")

        # Legs
        for i in range(3):
            lx = x + 12 + i * 8
            self.canvas.create_line(lx, y + h - 10, lx + 5, y + h, fill=color, width=2)

    def draw_octopus(self, enemy, offset_x, offset_y, flash_color=None):
        """Draw octopus-type enemy with animation."""
        x, y = enemy["x"] + offset_x, enemy["y"] + offset_y
        w, h = enemy["width"], enemy["height"]

        color = flash_color if flash_color else "#ffaa44"
        dark_color = flash_color if flash_color else "#dd8822"

        # Body pulsing
        pulse = 1 + 0.05 * math.sin(self.animation_frame * 0.2)

        # Body (rounded)
        body_w = (w - 10) * pulse
        body_offset = (w - 10 - body_w) / 2
        self.canvas.create_oval(
            x + 5 + body_offset, y,
            x + w - 5 - body_offset, y + h - 8,
            fill=color, outline=dark_color, width=2
        )

        # Spots on body
        self.canvas.create_oval(x + 8, y + h // 2, x + 14, y + h // 2 + 4,
                                fill=dark_color, outline="")
        self.canvas.create_oval(x + w - 14, y + h // 2, x + w - 8, y + h // 2 + 4,
                                fill=dark_color, outline="")

        # Tentacles with wave animation
        for i in range(6):
            tx = x + 4 + i * 6
            wave1 = math.sin(self.animation_frame * 0.25 + i * 0.5) * 4
            wave2 = math.cos(self.animation_frame * 0.25 + i * 0.5) * 2
            points = [
                tx + 3, y + h - 10,
                tx + wave1, y + h - 4,
                tx + 3 + wave2, y + h + 2
            ]
            self.canvas.create_line(points, fill=color, width=3, smooth=True)

        # Eyes (bigger, cuter)
        self.canvas.create_oval(x + 10, y + 6, x + 20, y + 16, fill="#ffffff", outline="")
        self.canvas.create_oval(x + 20, y + 6, x + 30, y + 16, fill="#ffffff", outline="")
        # Pupils that follow player direction
        pupil_offset = min(max((self.player_x - x - w // 2) / 50, -2), 2)
        self.canvas.create_oval(x + 13 + pupil_offset, y + 9, x + 18 + pupil_offset, y + 14,
                                fill="#000000", outline="")
        self.canvas.create_oval(x + 23 + pupil_offset, y + 9, x + 28 + pupil_offset, y + 14,
                                fill="#000000", outline="")

    def draw_elite(self, enemy, offset_x, offset_y, flash_color=None):
        """Draw elite enemy - armored and dangerous."""
        x, y = enemy["x"] + offset_x, enemy["y"] + offset_y
        w, h = enemy["width"], enemy["height"]

        color = flash_color if flash_color else "#9933ff"
        dark_color = flash_color if flash_color else "#6622aa"
        accent = flash_color if flash_color else "#ff00ff"

        # Animated pulse
        pulse = 1 + 0.1 * math.sin(self.animation_frame * 0.15)

        # Shield/armor effect
        self.canvas.create_oval(
            x - 3, y - 3, x + w + 3, y + h + 3,
            fill="", outline=accent, width=2, dash=(4, 2)
        )

        # Main body - diamond shape
        body_points = [
            x + w // 2, y,
            x + w, y + h // 2,
            x + w // 2, y + h,
            x, y + h // 2
        ]
        self.canvas.create_polygon(body_points, fill=color, outline=dark_color, width=2)

        # Inner core
        core_size = 8 * pulse
        self.canvas.create_oval(
            x + w // 2 - core_size, y + h // 2 - core_size,
            x + w // 2 + core_size, y + h // 2 + core_size,
            fill=accent, outline="#ffffff", width=1
        )

        # Eyes on sides
        self.canvas.create_oval(x + 5, y + h // 2 - 4, x + 13, y + h // 2 + 4,
                                fill="#ffffff", outline="")
        self.canvas.create_oval(x + w - 13, y + h // 2 - 4, x + w - 5, y + h // 2 + 4,
                                fill="#ffffff", outline="")
        self.canvas.create_oval(x + 7, y + h // 2 - 2, x + 11, y + h // 2 + 2,
                                fill="#ff0000", outline="")
        self.canvas.create_oval(x + w - 11, y + h // 2 - 2, x + w - 7, y + h // 2 + 2,
                                fill="#ff0000", outline="")

    def draw_bomber(self, enemy, offset_x, offset_y, flash_color=None):
        """Draw bomber enemy - fast and aggressive."""
        x, y = enemy["x"] + offset_x, enemy["y"] + offset_y
        w, h = enemy["width"], enemy["height"]

        color = flash_color if flash_color else "#ff3300"
        dark_color = flash_color if flash_color else "#cc2200"

        # Diving indicator
        is_diving = enemy.get("dive_active", False)
        if is_diving:
            # Draw flame trail when diving
            flame_length = 15 + math.sin(self.animation_frame * 0.5) * 5
            self.canvas.create_polygon(
                x + w // 2, y - flame_length,
                x + w // 2 - 8, y,
                x + w // 2 + 8, y,
                fill="#ffaa00", outline="#ff6600"
            )

        # Pointed nose shape - like a missile
        body_points = [
            x + w // 2, y + h,  # Nose point
            x + w - 5, y + 5,   # Right wing
            x + w - 8, y,       # Right top
            x + 8, y,           # Left top
            x + 5, y + 5        # Left wing
        ]
        self.canvas.create_polygon(body_points, fill=color, outline=dark_color, width=2)

        # Fins
        self.canvas.create_polygon(
            x, y, x + 8, y + 8, x + 8, y,
            fill=dark_color, outline=""
        )
        self.canvas.create_polygon(
            x + w, y, x + w - 8, y + 8, x + w - 8, y,
            fill=dark_color, outline=""
        )

        # Angry eyes
        eye_y = y + 10
        self.canvas.create_polygon(
            x + 10, eye_y, x + 18, eye_y - 3, x + 18, eye_y + 5, x + 10, eye_y + 3,
            fill="#ffffff", outline=""
        )
        self.canvas.create_polygon(
            x + w - 10, eye_y, x + w - 18, eye_y - 3, x + w - 18, eye_y + 5, x + w - 10, eye_y + 3,
            fill="#ffffff", outline=""
        )
        self.canvas.create_oval(x + 12, eye_y - 1, x + 16, eye_y + 3, fill="#000000", outline="")
        self.canvas.create_oval(x + w - 16, eye_y - 1, x + w - 12, eye_y + 3, fill="#000000", outline="")

    def draw_teleporter(self, enemy, offset_x, offset_y, flash_color=None):
        """Draw teleporter enemy - phases in and out."""
        x, y = enemy["x"] + offset_x, enemy["y"] + offset_y
        w, h = enemy["width"], enemy["height"]

        # Flickering effect based on teleport cooldown
        cooldown = enemy.get("teleport_cooldown", 100)
        if cooldown < 30:
            # About to teleport - flicker
            if self.animation_frame % 4 < 2:
                return  # Don't draw (flickering)

        color = flash_color if flash_color else "#aa00ff"
        dark_color = flash_color if flash_color else "#7700aa"
        glow_color = "#dd44ff"

        # Ethereal glow
        glow_pulse = abs(math.sin(self.animation_frame * 0.1)) * 5
        self.canvas.create_oval(
            x - glow_pulse, y - glow_pulse,
            x + w + glow_pulse, y + h + glow_pulse,
            fill="", outline=glow_color, width=1
        )

        # Ghost-like body
        body_points = [
            x + w // 2, y,
            x + w - 3, y + h // 3,
            x + w, y + h - 5,
            x + w - 10, y + h,
            x + w - 15, y + h - 5,
            x + w // 2, y + h,
            x + 15, y + h - 5,
            x + 10, y + h,
            x, y + h - 5,
            x + 3, y + h // 3
        ]
        self.canvas.create_polygon(body_points, fill=color, outline=dark_color, width=2)

        # Glowing eyes
        eye_pulse = 2 + math.sin(self.animation_frame * 0.2) * 2
        self.canvas.create_oval(
            x + 10, y + 10, x + 10 + eye_pulse * 2, y + 10 + eye_pulse * 2,
            fill="#ffffff", outline=glow_color, width=1
        )
        self.canvas.create_oval(
            x + w - 10 - eye_pulse * 2, y + 10, x + w - 10, y + 10 + eye_pulse * 2,
            fill="#ffffff", outline=glow_color, width=1
        )

    def draw_boss(self, enemy, offset_x, offset_y, flash_color=None):
        """Draw boss enemy - large and intimidating."""
        x, y = enemy["x"] + offset_x, enemy["y"] + offset_y
        w, h = enemy["width"], enemy["height"]

        color = flash_color if flash_color else "#880088"
        dark_color = flash_color if flash_color else "#550055"
        accent = flash_color if flash_color else "#ff00ff"

        # Health-based color intensity
        health_ratio = enemy["health"] / enemy["max_health"]

        # Pulsing aura
        aura_pulse = 5 + math.sin(self.animation_frame * 0.1) * 3
        self.canvas.create_oval(
            x - aura_pulse, y - aura_pulse,
            x + w + aura_pulse, y + h + aura_pulse,
            fill="", outline=accent, width=3
        )

        # Main body - hexagonal shape
        body_points = [
            x + w // 4, y,
            x + 3 * w // 4, y,
            x + w, y + h // 3,
            x + w, y + 2 * h // 3,
            x + 3 * w // 4, y + h,
            x + w // 4, y + h,
            x, y + 2 * h // 3,
            x, y + h // 3
        ]
        self.canvas.create_polygon(body_points, fill=color, outline=dark_color, width=3)

        # Armor plating
        self.canvas.create_rectangle(
            x + 10, y + 10, x + w - 10, y + h - 10,
            fill=dark_color, outline=accent, width=2
        )

        # Central eye/core
        core_x = x + w // 2
        core_y = y + h // 2
        core_size = 15 + math.sin(self.animation_frame * 0.15) * 3

        # Eye glow
        self.canvas.create_oval(
            core_x - core_size - 5, core_y - core_size - 5,
            core_x + core_size + 5, core_y + core_size + 5,
            fill="#ff0066", outline=""
        )
        self.canvas.create_oval(
            core_x - core_size, core_y - core_size,
            core_x + core_size, core_y + core_size,
            fill="#ffffff", outline=accent, width=2
        )
        # Pupil that tracks player
        pupil_offset_x = min(max((self.player_x - x - w // 2) / 30, -5), 5)
        self.canvas.create_oval(
            core_x - 8 + pupil_offset_x, core_y - 8,
            core_x + 8 + pupil_offset_x, core_y + 8,
            fill="#000000", outline=""
        )
        self.canvas.create_oval(
            core_x - 3 + pupil_offset_x, core_y - 3,
            core_x + 3 + pupil_offset_x, core_y + 3,
            fill="#ff0000", outline=""
        )

        # Side cannons
        cannon_pulse = math.sin(self.animation_frame * 0.2) * 2
        # Left cannon
        self.canvas.create_rectangle(
            x - 10, y + h // 3 + cannon_pulse,
            x + 5, y + 2 * h // 3 + cannon_pulse,
            fill=dark_color, outline=accent, width=2
        )
        # Right cannon
        self.canvas.create_rectangle(
            x + w - 5, y + h // 3 - cannon_pulse,
            x + w + 10, y + 2 * h // 3 - cannon_pulse,
            fill=dark_color, outline=accent, width=2
        )

        # Health indicator on boss
        bar_width = w - 20
        bar_height = 5
        self.canvas.create_rectangle(
            x + 10, y + h + 5, x + 10 + bar_width, y + h + 5 + bar_height,
            fill="#333333", outline="#ffffff", width=1
        )
        self.canvas.create_rectangle(
            x + 10, y + h + 5, x + 10 + bar_width * health_ratio, y + h + 5 + bar_height,
            fill="#ff0066", outline=""
        )

    def game_loop(self):
        """Main game loop."""
        self.animation_frame += 1

        # Check if game just ended
        was_game_over = getattr(self, '_was_game_over', False)

        if not self.game_over:
            # Update cooldowns
            if self.shoot_cooldown > 0:
                self.shoot_cooldown -= 1
            if self.enemy_shoot_timer > 0:
                self.enemy_shoot_timer -= 1

            # Game logic
            self.move_player()
            self.move_bullets()
            self.move_enemies()
            self.move_powerups()
            self.enemy_shoot()
            self.check_collisions()
            self.update_effects()

            # Check for level complete - infinite levels!
            if not self.enemies:
                self.next_level()

            self._was_game_over = False
        else:
            # Game is over - trigger callback once
            if not was_game_over:
                self._was_game_over = True
                self._on_game_over()

        self.draw()
        self.window.after(16, self.game_loop)  # ~60 FPS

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
    game = SpaceInvaders()
    game.run()

