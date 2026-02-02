# 🎮 Arcade Collection

A collection of classic arcade games built with Python and Tkinter, featuring a unified launcher and leaderboard system.

## Games Included

| Game | Description | Leaderboard |
|------|-------------|-------------|
| 🐍 **Snake** | Eat food, grow longer, don't hit yourself! | ✅ |
| 🧱 **Tetris** | Stack blocks and clear lines! | ✅ |
| 🐦 **Flappy Bird** | Tap to flap through the pipes! | ✅ |
| 👾 **Space Invaders** | Defend Earth from alien invasion! | ✅ |
| 🚀 **Missile Command** | Protect your cities from missiles! | ✅ |
| 🏓 **Online Pong** | Classic 2-player pong over network! | ❌ |

## Features

- **Unified Launcher**: Beautiful home screen to select and launch any game
- **Leaderboard System**: Top 10 high scores tracked for each game (except Pong)
- **Persistent Scores**: Leaderboard data is saved locally and persists between sessions
- **Easy Navigation**: Press ESC in any game to return to the main menu
- **Single Executable**: Build into a standalone .exe file for easy distribution

## Requirements

- Python 3.8 or higher
- Tkinter (usually comes with Python)
- PyInstaller (for building the executable)

## Installation

### Running from Source

1. Clone or download this repository
2. Navigate to the project directory
3. Run the launcher:

```bash
python launcher.py
```

### Building the Executable

1. Install PyInstaller if you haven't already:

```bash
pip install pyinstaller
```

2. Build the executable using the provided spec file:

```bash
pyinstaller ArcadeCollection.spec
```

3. The executable will be created in the `dist` folder:
   - `dist/ArcadeCollection.exe` (Windows)

4. You can also build with a single command:

```bash
pyinstaller --onefile --noconsole --name ArcadeCollection launcher.py
```

## Usage

### From the Launcher

1. Run `ArcadeCollection.exe` or `python launcher.py`
2. Click on any game card to start playing
3. Press **ESC** at any time to return to the main menu
4. View all leaderboards by clicking the "📊 All Leaderboards" button

### Controls

#### Snake
- **Arrow Keys** or **WASD**: Move the snake
- **Space**: Restart after game over

#### Tetris
- **← →**: Move piece left/right
- **↓**: Soft drop
- **↑**: Rotate piece
- **Space**: Hard drop
- **C**: Hold piece
- **P**: Pause

#### Flappy Bird
- **Space** / **Up** / **Click**: Flap
- **Enter**: Restart after game over

#### Space Invaders
- **← →** or **A/D**: Move ship
- **Space**: Shoot
- **Enter**: Restart after game over

#### Missile Command
- **Left Click**: Fire missile from nearest battery
- **Right Click**: Fire from center battery
- **Enter/Space**: Start game

#### Online Pong
- **W/S** or **Up/Down**: Move paddle
- Create or join rooms to play with others over the network

## Leaderboard System

- Scores are automatically saved when a game ends
- If your score makes the **Top 10**, you'll be prompted to enter your name
- Leaderboards are displayed at the end of every game
- View all leaderboards from the main menu
- Data is stored in `%APPDATA%/ArcadeCollection/leaderboards.json` (Windows)

## Project Structure

```
PythonProject/
├── launcher.py           # Main launcher application
├── leaderboard.py        # Leaderboard management system
├── game_wrapper.py       # Game integration utilities
├── snake_game.py         # Snake game
├── tetris.py             # Tetris game
├── flappy_bird.py        # Flappy Bird game
├── space_invaders.py     # Space Invaders game
├── missile_command.py    # Missile Command game
├── online_pong.py        # Online Pong game
├── ArcadeCollection.spec # PyInstaller build configuration
└── README.md             # This file
```

## Troubleshooting

### Game won't start
- Make sure Python 3.8+ is installed
- Verify Tkinter is available: `python -c "import tkinter"`
- Check console for error messages

### Leaderboard not saving
- Ensure write permissions to the app data directory
- Check if the `ArcadeCollection` folder exists in `%APPDATA%`

### Build fails
- Update PyInstaller: `pip install --upgrade pyinstaller`
- Try building with console enabled for debugging:
  ```bash
  pyinstaller --onefile --console --name ArcadeCollection launcher.py
  ```

### Online Pong connection issues
- Make sure the port (default 5555) is not blocked by firewall
- Both players must be on the same network or have proper port forwarding

## Development

### Adding a New Game

1. Create your game file (e.g., `my_game.py`)
2. Add a `set_game_over_callback(callback)` method to integrate with leaderboards
3. Add the game configuration to `launcher.py` in the `self.games` list
4. Add a `_run_my_game()` method in the `ArcadeLauncher` class
5. Update the `_launch_game()` method to handle your new game

### Customizing Leaderboard

The leaderboard system can be customized in `leaderboard.py`:
- `MAX_ENTRIES`: Number of entries to keep per game (default: 10)
- `data_file`: Location of the leaderboard data file

## License

This project is provided for educational purposes. Feel free to modify and distribute.

## Credits

Built with Python and Tkinter. All games are original implementations of classic arcade concepts.

---

**Enjoy the games! 🎮**
