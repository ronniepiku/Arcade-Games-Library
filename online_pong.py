import tkinter as tk
from tkinter import ttk, messagebox
import socket
import threading
import json
import time
import random
import string

class PongServer:
    """Server that manages game rooms and relays game state"""
    def __init__(self, host='0.0.0.0', port=5555):
        self.host = host
        self.port = port
        self.server = None
        self.rooms = {}  # room_code -> {'players': [], 'game_state': {}, 'lock': threading.Lock()}
        self.running = False
        self.ready = False  # Flag to indicate server is ready to accept connections
        self.start_error = None  # Store any startup error
        self.lock = threading.Lock()

        # Game constants
        self.WIDTH = 800
        self.HEIGHT = 500
        self.PADDLE_HEIGHT = 100
        self.PADDLE_WIDTH = 15
        self.BALL_SIZE = 15

    def create_game_state(self):
        return {
            'paddle1_y': self.HEIGHT // 2 - 50,
            'paddle2_y': self.HEIGHT // 2 - 50,
            'ball_x': self.WIDTH // 2,
            'ball_y': self.HEIGHT // 2,
            'ball_vx': 6 * random.choice([-1, 1]),  # Faster initial speed
            'ball_vy': 3.5 * random.choice([-1, 1]),
            'score1': 0,
            'score2': 0,
            'game_started': False,
            'winner': None,
            'power_shot': False,  # True when ball is in power shot mode
            'restart_votes': [False, False]  # Track restart votes from each player
        }

    def start(self):
        try:
            self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            # On Windows, use SO_REUSEADDR to allow quick restart after close
            # Note: Don't use SO_EXCLUSIVEADDRUSE with SO_REUSEADDR - they conflict
            self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        except Exception as e:
            self.start_error = f"Failed to create socket: {e}"
            print(f"Socket creation error: {e}")
            return

        try:
            self.server.bind((self.host, self.port))
            self.server.listen(10)
            self.running = True
            self.ready = True  # Server is now ready to accept connections
            print(f"Pong Server started on {self.host}:{self.port}")

            # Start game update thread
            threading.Thread(target=self.game_update_loop, daemon=True).start()

            while self.running:
                try:
                    self.server.settimeout(1.0)
                    conn, addr = self.server.accept()
                    threading.Thread(target=self.handle_client, args=(conn, addr), daemon=True).start()
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        print(f"Accept error: {e}")
        except OSError as e:
            if e.errno == 10048 or "already in use" in str(e).lower():
                self.start_error = f"Port {self.port} is already in use. Try a different port (e.g., 5556)."
            elif e.errno == 10049:
                self.start_error = f"Cannot bind to address. Try using port {self.port} with localhost."
            else:
                self.start_error = f"Server error: {e}"
            print(f"Server error: {e}")
        except Exception as e:
            self.start_error = f"Server error: {e}"
            print(f"Server error: {e}")
        finally:
            self.ready = False
            if self.server:
                try:
                    self.server.close()
                except:
                    pass

    def handle_client(self, conn, addr):
        print(f"New connection from {addr}")
        player_id = None
        room_code = None

        try:
            # Receive initial command (create or join)
            data = conn.recv(4096).decode()
            if not data:
                return

            msg = json.loads(data)
            command = msg.get('command')

            if command == 'create':
                room_code = msg.get('room_code', '').upper()
                if not room_code or len(room_code) < 4:
                    room_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

                with self.lock:
                    if room_code in self.rooms:
                        conn.send(json.dumps({'error': 'Room code already exists'}).encode())
                        return

                    self.rooms[room_code] = {
                        'players': [conn],
                        'game_state': self.create_game_state(),
                        'lock': threading.Lock()
                    }

                player_id = 0
                conn.send(json.dumps({
                    'status': 'created',
                    'room_code': room_code,
                    'player_id': player_id,
                    'message': f'Room {room_code} created. Waiting for opponent...'
                }).encode())
                print(f"Room {room_code} created by {addr}")

            elif command == 'join':
                room_code = msg.get('room_code', '').upper().strip()

                with self.lock:
                    if room_code not in self.rooms:
                        # List available rooms for debugging (don't show in production)
                        available = list(self.rooms.keys())
                        if available:
                            conn.send(json.dumps({'error': f'Room "{room_code}" not found. Available rooms: {", ".join(available)}'}).encode())
                        else:
                            conn.send(json.dumps({'error': f'Room "{room_code}" not found. No active rooms on this server.'}).encode())
                        return

                    room = self.rooms[room_code]
                    if len(room['players']) >= 2:
                        conn.send(json.dumps({'error': 'Room is full'}).encode())
                        return

                    room['players'].append(conn)
                    player_id = 1
                    room['game_state']['game_started'] = True

                conn.send(json.dumps({
                    'status': 'joined',
                    'room_code': room_code,
                    'player_id': player_id,
                    'message': 'Joined game! Starting...',
                    'game_state': room['game_state']  # Send initial game state immediately
                }).encode())
                print(f"Player joined room {room_code} from {addr}")

                # Notify player 1 that game is starting
                try:
                    self.rooms[room_code]['players'][0].send((json.dumps({
                        'status': 'opponent_joined',
                        'message': 'Opponent joined! Game starting...'
                    }) + '\n').encode())
                except:
                    pass
            else:
                conn.send(json.dumps({'error': 'Invalid command'}).encode())
                return

            # Main game loop for this client
            while self.running and room_code in self.rooms:
                try:
                    conn.settimeout(0.1)
                    data = conn.recv(4096).decode()
                    if not data:
                        break

                    msg = json.loads(data)

                    if 'paddle_y' in msg:
                        with self.rooms[room_code]['lock']:
                            if player_id == 0:
                                self.rooms[room_code]['game_state']['paddle1_y'] = msg['paddle_y']
                            else:
                                self.rooms[room_code]['game_state']['paddle2_y'] = msg['paddle_y']

                    # Handle power shot attempt
                    if msg.get('power_shot'):
                        with self.rooms[room_code]['lock']:
                            state = self.rooms[room_code]['game_state']
                            ball_x = state['ball_x']
                            paddle_y = state['paddle1_y'] if player_id == 0 else state['paddle2_y']

                            # Check if ball is near the player's paddle
                            if player_id == 0:  # Left paddle
                                near_paddle = ball_x <= 80 and ball_x >= 40
                            else:  # Right paddle
                                near_paddle = ball_x >= self.WIDTH - 80 and ball_x <= self.WIDTH - 40

                            # Check if ball is at paddle height
                            ball_at_paddle = paddle_y - 20 <= state['ball_y'] <= paddle_y + self.PADDLE_HEIGHT + 20

                            if near_paddle and ball_at_paddle and not state['power_shot']:
                                # Activate power shot!
                                state['power_shot'] = True
                                state['ball_vx'] *= 2.5
                                state['ball_vy'] *= 1.5

                    # Handle restart vote
                    if msg.get('restart_game'):
                        with self.rooms[room_code]['lock']:
                            state = self.rooms[room_code]['game_state']
                            state['restart_votes'][player_id] = True

                            # If both players voted to restart, reset the game
                            if state['restart_votes'][0] and state['restart_votes'][1]:
                                # Reset game state but keep players
                                state['paddle1_y'] = self.HEIGHT // 2 - 50
                                state['paddle2_y'] = self.HEIGHT // 2 - 50
                                state['ball_x'] = self.WIDTH // 2
                                state['ball_y'] = self.HEIGHT // 2
                                state['ball_vx'] = 7 * random.choice([-1, 1])
                                state['ball_vy'] = 4 * random.choice([-1, 1])
                                state['score1'] = 0
                                state['score2'] = 0
                                state['winner'] = None
                                state['power_shot'] = False
                                state['restart_votes'] = [False, False]

                                # Notify both players
                                for p in self.rooms[room_code]['players']:
                                    try:
                                        p.send((json.dumps({'status': 'game_restarted'}) + '\n').encode())
                                    except:
                                        pass

                except socket.timeout:
                    continue
                except json.JSONDecodeError:
                    continue
                except Exception as e:
                    print(f"Client {addr} error: {e}")
                    break

        except Exception as e:
            print(f"Handler error for {addr}: {e}")
        finally:
            # Clean up
            print(f"Client {addr} disconnected")
            if room_code and room_code in self.rooms:
                with self.lock:
                    room = self.rooms.get(room_code)
                    if room and conn in room['players']:
                        room['players'].remove(conn)
                        if len(room['players']) == 0:
                            del self.rooms[room_code]
                            print(f"Room {room_code} closed")
                        else:
                            # Notify remaining player
                            for p in room['players']:
                                try:
                                    p.send((json.dumps({'status': 'opponent_left'}) + '\n').encode())
                                except:
                                    pass
            conn.close()

    def game_update_loop(self):
        """Update game physics for all rooms"""
        while self.running:
            with self.lock:
                room_codes = list(self.rooms.keys())

            for room_code in room_codes:
                if room_code not in self.rooms:
                    continue

                room = self.rooms[room_code]
                with room['lock']:
                    state = room['game_state']

                    if not state['game_started'] or state['winner']:
                        continue

                    if len(room['players']) < 2:
                        continue

                    # Update ball position
                    state['ball_x'] += state['ball_vx']
                    state['ball_y'] += state['ball_vy']

                    # Wall collision (top/bottom)
                    if state['ball_y'] <= 0:
                        state['ball_y'] = 0
                        state['ball_vy'] = abs(state['ball_vy'])
                    elif state['ball_y'] >= self.HEIGHT - self.BALL_SIZE:
                        state['ball_y'] = self.HEIGHT - self.BALL_SIZE
                        state['ball_vy'] = -abs(state['ball_vy'])

                    # Left paddle collision
                    if (state['ball_x'] <= 50 + self.PADDLE_WIDTH and
                        state['ball_x'] >= 50 and
                        state['paddle1_y'] <= state['ball_y'] + self.BALL_SIZE and
                        state['ball_y'] <= state['paddle1_y'] + self.PADDLE_HEIGHT):
                        state['ball_x'] = 50 + self.PADDLE_WIDTH
                        # Deactivate power shot on collision
                        was_power_shot = state['power_shot']
                        state['power_shot'] = False
                        # Faster speed increase
                        speed_mult = 1.08 if not was_power_shot else 0.6  # Slow down after power shot
                        state['ball_vx'] = abs(state['ball_vx']) * speed_mult
                        # More aggressive angle based on hit position
                        hit_pos = (state['ball_y'] - state['paddle1_y']) / self.PADDLE_HEIGHT
                        state['ball_vy'] = (hit_pos - 0.5) * 14

                    # Right paddle collision
                    if (state['ball_x'] >= self.WIDTH - 50 - self.PADDLE_WIDTH - self.BALL_SIZE and
                        state['ball_x'] <= self.WIDTH - 50 - self.PADDLE_WIDTH + self.BALL_SIZE and
                        state['paddle2_y'] <= state['ball_y'] + self.BALL_SIZE and
                        state['ball_y'] <= state['paddle2_y'] + self.PADDLE_HEIGHT):
                        state['ball_x'] = self.WIDTH - 50 - self.PADDLE_WIDTH - self.BALL_SIZE
                        # Deactivate power shot on collision
                        was_power_shot = state['power_shot']
                        state['power_shot'] = False
                        # Faster speed increase
                        speed_mult = 1.08 if not was_power_shot else 0.6  # Slow down after power shot
                        state['ball_vx'] = -abs(state['ball_vx']) * speed_mult
                        hit_pos = (state['ball_y'] - state['paddle2_y']) / self.PADDLE_HEIGHT
                        state['ball_vy'] = (hit_pos - 0.5) * 14

                    # Cap ball speed (higher cap for power shots)
                    max_speed = 25 if state['power_shot'] else 18
                    if abs(state['ball_vx']) > max_speed:
                        state['ball_vx'] = max_speed * (1 if state['ball_vx'] > 0 else -1)
                    if abs(state['ball_vy']) > max_speed:
                        state['ball_vy'] = max_speed * (1 if state['ball_vy'] > 0 else -1)

                    # Scoring
                    if state['ball_x'] <= 0:
                        state['score2'] += 1
                        self.reset_ball(state, direction=1)
                    elif state['ball_x'] >= self.WIDTH:
                        state['score1'] += 1
                        self.reset_ball(state, direction=-1)

                    # Check for winner
                    if state['score1'] >= 11:
                        state['winner'] = 1
                    elif state['score2'] >= 11:
                        state['winner'] = 2

                    # Broadcast state to all players
                    state_json = json.dumps({'game_state': state}) + '\n'
                    for player in room['players']:
                        try:
                            player.send(state_json.encode())
                        except:
                            pass

            time.sleep(1/60)

    def reset_ball(self, state, direction=1):
        state['ball_x'] = self.WIDTH // 2
        state['ball_y'] = self.HEIGHT // 2
        state['ball_vx'] = 7 * direction
        state['ball_vy'] = random.uniform(-4, 4)
        state['power_shot'] = False

    def stop(self):
        self.running = False
        if self.server:
            self.server.close()


class PongClient:
    """Client GUI for playing Pong"""
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Online Pong")
        self.window.resizable(False, False)
        self.window.configure(bg="#1a1a2e")

        # Network
        self.client = None
        self.connected = False
        self.player_id = None
        self.room_code = None

        # Game constants
        self.WIDTH = 800
        self.HEIGHT = 500
        self.PADDLE_HEIGHT = 100
        self.PADDLE_WIDTH = 15
        self.BALL_SIZE = 15

        # Game state
        self.game_state = None
        self.paddle_y = self.HEIGHT // 2 - 50
        self.running = True
        self.canvas = None  # Will be created when game starts

        # Smooth paddle movement
        self.keys_pressed = {'up': False, 'down': False}
        self.paddle_speed = 8  # Pixels per frame

        # Server reference (if hosting)
        self.server = None
        self.server_thread = None

        # Build UI
        self.build_menu_ui()

        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        self.window.mainloop()

    def build_menu_ui(self):
        """Build the main menu"""
        self.clear_window()

        # Title
        title_frame = tk.Frame(self.window, bg="#1a1a2e")
        title_frame.pack(pady=40)

        tk.Label(
            title_frame,
            text="🏓 ONLINE PONG 🏓",
            font=("Arial", 36, "bold"),
            fg="#00f5ff",
            bg="#1a1a2e"
        ).pack()

        tk.Label(
            title_frame,
            text="Multiplayer Edition",
            font=("Arial", 14),
            fg="#888888",
            bg="#1a1a2e"
        ).pack(pady=(5, 0))

        # Main menu frame
        menu_frame = tk.Frame(self.window, bg="#1a1a2e")
        menu_frame.pack(pady=30)

        # Host game section
        host_frame = tk.LabelFrame(
            menu_frame,
            text=" HOST A GAME ",
            font=("Arial", 12, "bold"),
            fg="#00ff00",
            bg="#1a1a2e",
            padx=20,
            pady=15
        )
        host_frame.pack(pady=15, fill="x", padx=20)

        tk.Label(
            host_frame,
            text="Room Code (optional):",
            font=("Arial", 11),
            fg="white",
            bg="#1a1a2e"
        ).pack(anchor="w")

        self.host_code_entry = tk.Entry(
            host_frame,
            font=("Arial", 14),
            width=15,
            justify="center"
        )
        self.host_code_entry.pack(pady=5)
        self.host_code_entry.insert(0, "")

        tk.Label(
            host_frame,
            text="Server Port:",
            font=("Arial", 11),
            fg="white",
            bg="#1a1a2e"
        ).pack(anchor="w", pady=(10, 0))

        self.port_entry = tk.Entry(
            host_frame,
            font=("Arial", 14),
            width=15,
            justify="center"
        )
        self.port_entry.pack(pady=5)
        self.port_entry.insert(0, "5555")

        tk.Button(
            host_frame,
            text="🎮 CREATE GAME",
            font=("Arial", 12, "bold"),
            bg="#00aa00",
            fg="white",
            width=20,
            command=self.host_game
        ).pack(pady=10)

        # Join game section
        join_frame = tk.LabelFrame(
            menu_frame,
            text=" JOIN A GAME ",
            font=("Arial", 12, "bold"),
            fg="#ffaa00",
            bg="#1a1a2e",
            padx=20,
            pady=15
        )
        join_frame.pack(pady=15, fill="x", padx=20)

        tk.Label(
            join_frame,
            text="Server Address:",
            font=("Arial", 11),
            fg="white",
            bg="#1a1a2e"
        ).pack(anchor="w")

        self.server_entry = tk.Entry(
            join_frame,
            font=("Arial", 14),
            width=20,
            justify="center"
        )
        self.server_entry.pack(pady=5)
        self.server_entry.insert(0, "localhost:5555")

        tk.Label(
            join_frame,
            text="Room Code:",
            font=("Arial", 11),
            fg="white",
            bg="#1a1a2e"
        ).pack(anchor="w", pady=(10, 0))

        self.join_code_entry = tk.Entry(
            join_frame,
            font=("Arial", 14),
            width=15,
            justify="center"
        )
        self.join_code_entry.pack(pady=5)

        tk.Button(
            join_frame,
            text="🎯 JOIN GAME",
            font=("Arial", 12, "bold"),
            bg="#aa6600",
            fg="white",
            width=20,
            command=self.join_game
        ).pack(pady=10)

        # Instructions
        instr_frame = tk.Frame(self.window, bg="#1a1a2e")
        instr_frame.pack(pady=20)

        tk.Label(
            instr_frame,
            text="HOW TO PLAY",
            font=("Arial", 12, "bold"),
            fg="#00f5ff",
            bg="#1a1a2e"
        ).pack()

        instructions = [
            "1. Host creates a game and shares the room code",
            "2. Second player joins using the code",
            "3. Use W/S or ↑/↓ to move your paddle",
            "4. First to 11 points wins!",
            "",
            "For online play: Host needs to port forward (default: 5555)"
        ]

        for line in instructions:
            tk.Label(
                instr_frame,
                text=line,
                font=("Arial", 10),
                fg="#888888",
                bg="#1a1a2e"
            ).pack()

        # Status label
        self.status_label = tk.Label(
            self.window,
            text="",
            font=("Arial", 11),
            fg="#ff6666",
            bg="#1a1a2e"
        )
        self.status_label.pack(pady=10)

    def clear_window(self):
        for widget in self.window.winfo_children():
            widget.destroy()

    def host_game(self):
        """Start server and connect as host"""
        try:
            port = int(self.port_entry.get())
        except ValueError:
            self.status_label.config(text="Invalid port number")
            return

        room_code = self.host_code_entry.get().strip().upper()
        if room_code and len(room_code) < 4:
            self.status_label.config(text="Room code must be at least 4 characters")
            return

        self.status_label.config(text="Starting server...", fg="#ffff00")
        self.window.update()

        # Try to start server, with fallback ports if needed
        ports_to_try = [port, port + 1, port + 2] if port == 5555 else [port]

        for try_port in ports_to_try:
            # Clean up any previous server attempt
            if self.server:
                self.server.stop()
                self.server = None
                time.sleep(0.2)

            self.status_label.config(text=f"Trying port {try_port}...", fg="#ffff00")
            self.window.update()

            # Start server in background
            self.server = PongServer(port=try_port)
            self.server_thread = threading.Thread(target=self.server.start, daemon=True)
            self.server_thread.start()

            # Wait for server to be ready (up to 2 seconds per port)
            wait_time = 0
            while not self.server.ready and not self.server.start_error and wait_time < 2.0:
                time.sleep(0.1)
                wait_time += 0.1
                self.window.update()

            # Check if successful
            if self.server.ready:
                # Update port entry to show actual port used
                self.port_entry.delete(0, tk.END)
                self.port_entry.insert(0, str(try_port))
                # Connect as player 1
                self.connect_to_server('localhost', try_port, 'create', room_code)
                return

            # If there was an error, try next port
            if self.server.start_error:
                print(f"Port {try_port} failed: {self.server.start_error}")
                continue

        # All ports failed
        error_msg = self.server.start_error if self.server and self.server.start_error else "Server failed to start"
        self.status_label.config(text=error_msg, fg="#ff6666")
        if self.server:
            self.server.stop()
            self.server = None

    def join_game(self):
        """Connect to existing game"""
        server_addr = self.server_entry.get().strip()
        room_code = self.join_code_entry.get().strip().upper()

        if not room_code:
            self.status_label.config(text="Please enter a room code")
            return

        try:
            if ':' in server_addr:
                host, port = server_addr.split(':')
                port = int(port)
            else:
                host = server_addr
                port = 5555
        except ValueError:
            self.status_label.config(text="Invalid server address")
            return

        self.status_label.config(text="Connecting...", fg="#ffff00")
        self.window.update()

        self.connect_to_server(host, port, 'join', room_code)

    def connect_to_server(self, host, port, command, room_code):
        """Connect to the game server"""
        try:
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.settimeout(5)
            self.client.connect((host, port))

            # Send command
            msg = {'command': command, 'room_code': room_code}
            self.client.send(json.dumps(msg).encode())

            # Wait for response
            response = json.loads(self.client.recv(4096).decode())

            if 'error' in response:
                self.status_label.config(text=response['error'], fg="#ff6666")
                self.client.close()
                self.client = None
                return

            self.player_id = response['player_id']
            self.room_code = response['room_code']
            self.connected = True

            # Get initial game state if provided (for player 2)
            if 'game_state' in response:
                self.game_state = response['game_state']

            # If joining (player 2), go directly to game UI since game is starting
            # If hosting (player 1), show waiting screen until opponent joins
            if response.get('status') == 'joined':
                # Player 2 - start game UI first, then start receiving updates
                self.start_game_ui()
                threading.Thread(target=self.receive_updates, daemon=True).start()
            else:
                # Player 1 - show waiting screen while receiving updates
                threading.Thread(target=self.receive_updates, daemon=True).start()
                self.show_waiting_screen(response.get('message', ''))

        except socket.timeout:
            self.status_label.config(text="Connection timed out. Check the server address.", fg="#ff6666")
            if self.client:
                self.client.close()
                self.client = None
        except ConnectionRefusedError:
            self.status_label.config(text="Could not connect. Make sure the host has started a game.", fg="#ff6666")
            if self.client:
                self.client.close()
                self.client = None
        except socket.gaierror:
            self.status_label.config(text="Invalid server address. Check the hostname.", fg="#ff6666")
            if self.client:
                self.client.close()
                self.client = None
        except Exception as e:
            self.status_label.config(text=f"Connection error: {str(e)}", fg="#ff6666")
            if self.client:
                self.client.close()
                self.client = None

    def show_waiting_screen(self, message):
        """Show waiting for opponent screen"""
        self.clear_window()

        frame = tk.Frame(self.window, bg="#1a1a2e")
        frame.pack(expand=True, fill="both", padx=50, pady=50)

        tk.Label(
            frame,
            text="🏓 ONLINE PONG 🏓",
            font=("Arial", 28, "bold"),
            fg="#00f5ff",
            bg="#1a1a2e"
        ).pack(pady=20)

        tk.Label(
            frame,
            text=f"Room Code:",
            font=("Arial", 14),
            fg="white",
            bg="#1a1a2e"
        ).pack(pady=(30, 5))

        code_frame = tk.Frame(frame, bg="#003366", padx=20, pady=10)
        code_frame.pack()

        tk.Label(
            code_frame,
            text=self.room_code,
            font=("Arial", 36, "bold"),
            fg="#00ff00",
            bg="#003366"
        ).pack()

        tk.Label(
            frame,
            text="Share this code with your opponent!",
            font=("Arial", 12),
            fg="#888888",
            bg="#1a1a2e"
        ).pack(pady=10)

        # Show connection info for the other player
        if self.server:  # Host is showing this screen
            local_ip = self.get_local_ip()
            port = self.server.port

            tk.Label(
                frame,
                text="Other player should connect to:",
                font=("Arial", 11),
                fg="#ffaa00",
                bg="#1a1a2e"
            ).pack(pady=(15, 5))

            # Connection info box
            conn_frame = tk.Frame(frame, bg="#1a1a2e")
            conn_frame.pack()

            # For same computer
            tk.Label(
                conn_frame,
                text=f"Same computer: localhost:{port}",
                font=("Arial", 10),
                fg="#aaaaaa",
                bg="#1a1a2e"
            ).pack()

            # For LAN
            tk.Label(
                conn_frame,
                text=f"Same network (LAN): {local_ip}:{port}",
                font=("Arial", 10),
                fg="#aaaaaa",
                bg="#1a1a2e"
            ).pack()

        self.waiting_label = tk.Label(
            frame,
            text=message,
            font=("Arial", 14),
            fg="#ffff00",
            bg="#1a1a2e"
        )
        self.waiting_label.pack(pady=30)

        tk.Label(
            frame,
            text=f"You are Player {self.player_id + 1} ({'Left' if self.player_id == 0 else 'Right'} Paddle)",
            font=("Arial", 12),
            fg="#00f5ff",
            bg="#1a1a2e"
        ).pack(pady=10)

        tk.Button(
            frame,
            text="Cancel",
            font=("Arial", 11),
            bg="#aa0000",
            fg="white",
            command=self.cancel_game
        ).pack(pady=20)

    def get_local_ip(self):
        """Get the local IP address for LAN play"""
        try:
            # Create a socket to determine local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"

    def cancel_game(self):
        """Cancel and return to menu"""
        self.connected = False
        if self.client:
            self.client.close()
            self.client = None
        if self.server:
            self.server.stop()
            self.server = None
        self.build_menu_ui()

    def receive_updates(self):
        """Receive game state updates from server"""
        buffer = ""
        while self.connected and self.running:
            try:
                self.client.settimeout(0.1)
                data = self.client.recv(4096).decode()
                if not data:
                    break

                # Add received data to buffer
                buffer += data

                # Process all complete lines (messages end with newline)
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    line = line.strip()
                    if not line:
                        continue

                    try:
                        msg = json.loads(line)

                        # Process the message
                        if msg.get('status') == 'opponent_joined':
                            self.window.after(0, self.start_game_ui)
                        elif msg.get('status') == 'opponent_left':
                            self.window.after(0, lambda: self.show_message("Opponent disconnected!"))
                        elif msg.get('status') == 'game_restarted':
                            # Game was restarted, update UI
                            self.window.after(0, self.on_game_restarted)
                        elif 'game_state' in msg:
                            self.game_state = msg['game_state']
                    except json.JSONDecodeError as e:
                        print(f"JSON decode error: {e}")
                        continue

            except socket.timeout:
                continue
            except Exception as e:
                print(f"Receive error: {e}")
                break

        if self.connected:
            self.connected = False
            self.window.after(0, lambda: self.show_message("Disconnected from server"))

    def show_message(self, msg):
        """Show message and return to menu"""
        messagebox.showinfo("Pong", msg)
        self.cancel_game()

    def on_game_restarted(self):
        """Called when game is restarted"""
        # Reset local state
        self.paddle_y = self.HEIGHT // 2 - 50
        self.keys_pressed = {'up': False, 'down': False}
        # The game state will be updated from server

    def start_game_ui(self):
        """Start the actual game UI"""
        self.clear_window()

        # Reset keys pressed state
        self.keys_pressed = {'up': False, 'down': False}

        # Reset paddle position
        self.paddle_y = self.HEIGHT // 2 - 50

        # Create game canvas
        self.canvas = tk.Canvas(
            self.window,
            width=self.WIDTH,
            height=self.HEIGHT,
            bg="#000000",
            highlightthickness=0
        )
        self.canvas.pack()

        # Info bar
        info_frame = tk.Frame(self.window, bg="#1a1a2e")
        info_frame.pack(fill="x", pady=5)

        tk.Label(
            info_frame,
            text=f"Room: {self.room_code} | You are Player {self.player_id + 1}",
            font=("Arial", 11),
            fg="#00f5ff",
            bg="#1a1a2e"
        ).pack(side="left", padx=20)

        tk.Label(
            info_frame,
            text="First to 11 wins! | W/S or ↑/↓ to move",
            font=("Arial", 11),
            fg="#888888",
            bg="#1a1a2e"
        ).pack(side="right", padx=20)

        # Bind controls - track key press and release for smooth movement
        self.window.bind("<KeyPress-Up>", lambda e: self.set_key('up', True))
        self.window.bind("<KeyRelease-Up>", lambda e: self.set_key('up', False))
        self.window.bind("<KeyPress-Down>", lambda e: self.set_key('down', True))
        self.window.bind("<KeyRelease-Down>", lambda e: self.set_key('down', False))
        self.window.bind("<KeyPress-w>", lambda e: self.set_key('up', True))
        self.window.bind("<KeyRelease-w>", lambda e: self.set_key('up', False))
        self.window.bind("<KeyPress-W>", lambda e: self.set_key('up', True))
        self.window.bind("<KeyRelease-W>", lambda e: self.set_key('up', False))
        self.window.bind("<KeyPress-s>", lambda e: self.set_key('down', True))
        self.window.bind("<KeyRelease-s>", lambda e: self.set_key('down', False))
        self.window.bind("<KeyPress-S>", lambda e: self.set_key('down', True))
        self.window.bind("<KeyRelease-S>", lambda e: self.set_key('down', False))
        self.window.bind("<KeyPress-space>", lambda e: self.try_power_shot())

        # Start draw loop
        self.draw_loop()

    def set_key(self, key, pressed):
        """Track key press state for smooth movement"""
        self.keys_pressed[key] = pressed

    def try_power_shot(self):
        """Attempt a power shot"""
        if not self.connected or not self.game_state:
            return
        try:
            self.client.send(json.dumps({'power_shot': True}).encode())
        except:
            pass

    def request_restart(self):
        """Request game restart"""
        if not self.connected:
            return
        try:
            self.client.send(json.dumps({'restart_game': True}).encode())
        except:
            pass

    def go_home(self):
        """Return to home screen and close connection"""
        self.cancel_game()

    def move_paddle(self, dy):
        """Move paddle and send update to server"""
        if not self.connected:
            return

        new_y = max(0, min(self.HEIGHT - self.PADDLE_HEIGHT, self.paddle_y + dy))

        # Only send update if position changed
        if new_y != self.paddle_y:
            self.paddle_y = new_y
            try:
                self.client.send(json.dumps({'paddle_y': self.paddle_y}).encode())
            except:
                pass

    def update_paddle(self):
        """Update paddle position based on held keys"""
        if self.keys_pressed['up']:
            self.move_paddle(-self.paddle_speed)
        if self.keys_pressed['down']:
            self.move_paddle(self.paddle_speed)

    def draw_loop(self):
        """Main drawing loop"""
        if not self.running:
            return

        # Make sure canvas exists
        if not hasattr(self, 'canvas') or self.canvas is None:
            if self.connected:
                self.window.after(100, self.draw_loop)
            return

        # Update paddle position based on held keys
        self.update_paddle()

        self.canvas.delete("all")

        if self.game_state:
            state = self.game_state
            is_power_shot = state.get('power_shot', False)

            # Draw background gradient effect
            for i in range(10):
                shade = i * 3
                # Tint background red/orange during power shot
                if is_power_shot:
                    self.canvas.create_rectangle(
                        0, i * 50, self.WIDTH, (i + 1) * 50,
                        fill=f"#{shade + 20:02x}{shade + 5:02x}{shade:02x}",
                        outline=""
                    )
                else:
                    self.canvas.create_rectangle(
                        0, i * 50, self.WIDTH, (i + 1) * 50,
                        fill=f"#{shade:02x}{shade:02x}{shade + 10:02x}",
                        outline=""
                    )

            # Draw center line
            for y in range(0, self.HEIGHT, 30):
                self.canvas.create_rectangle(
                    self.WIDTH // 2 - 2, y,
                    self.WIDTH // 2 + 2, y + 15,
                    fill="#333333", outline=""
                )

            # Draw paddles - no borders, soft rounded look
            # Left paddle (Player 1)
            p1_color = "#00ff00" if self.player_id == 0 else "#ffffff"
            # Main paddle - soft glow effect
            self.canvas.create_rectangle(
                48, state['paddle1_y'] - 2,
                52 + self.PADDLE_WIDTH, state['paddle1_y'] + self.PADDLE_HEIGHT + 2,
                fill=p1_color, outline="", stipple="gray50"
            )
            self.canvas.create_rectangle(
                50, state['paddle1_y'],
                50 + self.PADDLE_WIDTH, state['paddle1_y'] + self.PADDLE_HEIGHT,
                fill=p1_color, outline=""
            )

            # Right paddle (Player 2)
            p2_color = "#00ff00" if self.player_id == 1 else "#ffffff"
            # Main paddle - soft glow effect
            self.canvas.create_rectangle(
                self.WIDTH - 52 - self.PADDLE_WIDTH, state['paddle2_y'] - 2,
                self.WIDTH - 48, state['paddle2_y'] + self.PADDLE_HEIGHT + 2,
                fill=p2_color, outline="", stipple="gray50"
            )
            self.canvas.create_rectangle(
                self.WIDTH - 50 - self.PADDLE_WIDTH, state['paddle2_y'],
                self.WIDTH - 50, state['paddle2_y'] + self.PADDLE_HEIGHT,
                fill=p2_color, outline=""
            )

            # Draw ball - different color and trail for power shot
            if is_power_shot:
                # Power shot trail effect
                trail_len = 4
                for i in range(trail_len):
                    alpha = (trail_len - i) / trail_len
                    offset_x = -state['ball_vx'] * i * 0.3
                    offset_y = -state['ball_vy'] * i * 0.3
                    size_mod = i * 2
                    trail_color = f"#{int(255*alpha):02x}{int(100*alpha):02x}{0:02x}"
                    self.canvas.create_oval(
                        state['ball_x'] + offset_x - size_mod,
                        state['ball_y'] + offset_y - size_mod,
                        state['ball_x'] + self.BALL_SIZE + offset_x + size_mod,
                        state['ball_y'] + self.BALL_SIZE + offset_y + size_mod,
                        fill=trail_color, outline=""
                    )
                # Power shot ball - fiery orange/red
                self.canvas.create_oval(
                    state['ball_x'] - 3, state['ball_y'] - 3,
                    state['ball_x'] + self.BALL_SIZE + 3, state['ball_y'] + self.BALL_SIZE + 3,
                    fill="#ff6600", outline=""
                )
                self.canvas.create_oval(
                    state['ball_x'], state['ball_y'],
                    state['ball_x'] + self.BALL_SIZE, state['ball_y'] + self.BALL_SIZE,
                    fill="#ffff00", outline=""
                )
            else:
                # Normal ball - soft glow, no hard border
                self.canvas.create_oval(
                    state['ball_x'] - 4, state['ball_y'] - 4,
                    state['ball_x'] + self.BALL_SIZE + 4, state['ball_y'] + self.BALL_SIZE + 4,
                    fill="#ff6600", outline="", stipple="gray50"
                )
                self.canvas.create_oval(
                    state['ball_x'], state['ball_y'],
                    state['ball_x'] + self.BALL_SIZE, state['ball_y'] + self.BALL_SIZE,
                    fill="#ffffff", outline=""
                )

            # Draw scores
            self.canvas.create_text(
                self.WIDTH // 4, 50,
                text=str(state['score1']),
                font=("Arial", 64, "bold"),
                fill="#00ff00" if self.player_id == 0 else "#444444"
            )
            self.canvas.create_text(
                3 * self.WIDTH // 4, 50,
                text=str(state['score2']),
                font=("Arial", 64, "bold"),
                fill="#00ff00" if self.player_id == 1 else "#444444"
            )

            # Player labels
            self.canvas.create_text(
                self.WIDTH // 4, 100,
                text="P1" + (" (You)" if self.player_id == 0 else ""),
                font=("Arial", 14),
                fill="#888888"
            )
            self.canvas.create_text(
                3 * self.WIDTH // 4, 100,
                text="P2" + (" (You)" if self.player_id == 1 else ""),
                font=("Arial", 14),
                fill="#888888"
            )

            # Power shot hint
            self.canvas.create_text(
                self.WIDTH // 2, self.HEIGHT - 15,
                text="SPACE = Power Shot (time it with the ball!)",
                font=("Arial", 10),
                fill="#555555"
            )

            # Check for winner
            if state.get('winner'):
                winner = state['winner']
                is_you = (winner == 1 and self.player_id == 0) or (winner == 2 and self.player_id == 1)

                # Overlay
                self.canvas.create_rectangle(
                    0, 0, self.WIDTH, self.HEIGHT,
                    fill="black", stipple="gray50"
                )

                # Winner message
                self.canvas.create_text(
                    self.WIDTH // 2, self.HEIGHT // 2 - 60,
                    text="🎉 YOU WIN! 🎉" if is_you else "Game Over",
                    font=("Arial", 36, "bold"),
                    fill="#00ff00" if is_you else "#ff0000"
                )

                self.canvas.create_text(
                    self.WIDTH // 2, self.HEIGHT // 2 - 10,
                    text=f"Final Score: {state['score1']} - {state['score2']}",
                    font=("Arial", 20),
                    fill="white"
                )

                # Check if waiting for other player's restart vote
                my_vote = state.get('restart_votes', [False, False])[self.player_id]
                other_vote = state.get('restart_votes', [False, False])[1 - self.player_id]

                if my_vote and not other_vote:
                    self.canvas.create_text(
                        self.WIDTH // 2, self.HEIGHT // 2 + 30,
                        text="Waiting for opponent to restart...",
                        font=("Arial", 14),
                        fill="#ffff00"
                    )
                elif not my_vote:
                    # Draw buttons using canvas (since we can't add tk buttons easily here)
                    # Restart button
                    self.canvas.create_rectangle(
                        self.WIDTH // 2 - 150, self.HEIGHT // 2 + 40,
                        self.WIDTH // 2 - 10, self.HEIGHT // 2 + 80,
                        fill="#00aa00", outline="#00ff00", width=2, tags="restart_btn"
                    )
                    self.canvas.create_text(
                        self.WIDTH // 2 - 80, self.HEIGHT // 2 + 60,
                        text="🔄 Rematch",
                        font=("Arial", 14, "bold"),
                        fill="white", tags="restart_btn"
                    )

                    # Home button
                    self.canvas.create_rectangle(
                        self.WIDTH // 2 + 10, self.HEIGHT // 2 + 40,
                        self.WIDTH // 2 + 150, self.HEIGHT // 2 + 80,
                        fill="#aa0000", outline="#ff0000", width=2, tags="home_btn"
                    )
                    self.canvas.create_text(
                        self.WIDTH // 2 + 80, self.HEIGHT // 2 + 60,
                        text="🏠 Home",
                        font=("Arial", 14, "bold"),
                        fill="white", tags="home_btn"
                    )

                    # Bind click events
                    self.canvas.tag_bind("restart_btn", "<Button-1>", lambda e: self.request_restart())
                    self.canvas.tag_bind("home_btn", "<Button-1>", lambda e: self.go_home())
        else:
            # Waiting for game state
            self.canvas.create_text(
                self.WIDTH // 2, self.HEIGHT // 2,
                text="Waiting for game to start...",
                font=("Arial", 24),
                fill="white"
            )

        if self.connected:
            self.window.after(16, self.draw_loop)

    def on_close(self):
        """Handle window close"""
        self.running = False
        self.connected = False
        if self.client:
            try:
                self.client.close()
            except:
                pass
        if self.server:
            self.server.stop()
        self.window.destroy()


def main():
    """Main entry point for the game."""
    PongClient()


if __name__ == "__main__":
    main()


