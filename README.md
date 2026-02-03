# Space Invaders Terminal Game

A classic Space Invaders game implemented in Python using the curses library for terminal graphics. 

## Requirements

- Python 3.6+
- Terminal with at least 80x24 characters
- Unix-like system (macOS, Linux) or Windows with curses support

## How to Run

```bash
python main.py
```

## Controls

| Key | Action |
|-----|--------|
| ← / A | Move left |
| → / D | Move right |
| Space | Fire bullet |
| P | Pause/Resume |
| Q | Quit |
| R | Restart (on game over) |
| N | Next level (on victory) |

## Gameplay

- Destroy all aliens before they reach the bottom of the screen
- You have 3 lives
- Different alien types give different points:
  - Squid (top row): 30 points
  - Crab (middle rows): 20 points
  - Octopus (bottom rows): 10 points
- Aliens speed up as you destroy more of them
- Each level increases the difficulty

## Running Tests

```bash
python -m unittest discover tests/ -v
```

## Project Structure

```
├── main.py              # Entry point and game loop
├── game/
│   ├── __init__.py
│   ├── constants.py     # Game settings and sprites
│   ├── entities.py      # Player, Enemy, Bullet classes
│   ├── game_state.py    # Game logic and state management
│   └── renderer.py      # Curses rendering
└── tests/
    ├── __init__.py
    ├── test_entities.py
    ├── test_game_state.py
    └── test_integration.py
```
