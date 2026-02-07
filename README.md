# Space Invaders Clone

A simple Space Invaders clone built with pygame-ce.

## How to Run

1. Install dependencies:
   ```bash
   uv sync
   ```

2. Run the game:
   ```bash
   uv run python -m invader_stepfun.main
   ```

Or after building the package:

```bash
uv build
uv add dist/invader_stepfun-0.1.0-py3-none-any.whl
uv run invaders
```

## Controls

- LEFT/RIGHT arrow keys: Move the player ship
- SPACE: Shoot
- ESC: Quit the game

## Game Rules

- Shoot all the invaders to win
- Avoid letting invaders reach the bottom
- If an invader collides with the player, game over
- Each invader destroyed gives 10 points

## Assets Attribution

### Player and Alien Sprites
- Created by Clear_code
- Licensed under CC-BY 4.0
- Source: [OpenGameArt.org](https://opengameart.org/content/assets-for-a-space-invader-like-game)

### Explosion Animation
- Created by JROB774
- Licensed under CC-BY 3.0
- Source: [OpenGameArt.org](https://opengameart.org/content/pixel-explosion-12-frames)

### Sound Effects
- Classic Space Invaders sounds from the 1978 Taito arcade game
- Source: [ClassicGaming.cc](https://classicgaming.cc/classics/space-invaders/sounds)
- Includes: shooting, invader killed, explosions, UFO sounds, and invader movement sounds
- Used with permission (free download for personal and commercial use)

The assets are included in the package under `invader_stepfun/assets/`. All assets are used with proper attribution and in accordance with their licenses.
