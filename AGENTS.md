# AGENTS.md - Project Information for Coding Agents

## Project Overview

**Project Name:** Space Invaders Clone (invader-stepfun)  
**Description:** A retro-style Space Invaders arcade game built with Python and pygame-ce.  
**License:** See project LICENSE file (if applicable)  
**Repository:** `/home/ugo/tmp/invader-stepfun`  
**Python Version:** 3.14+  
**Build System:** Hatchling with uv package manager  

---

## Development History

### Initial State (Pre-Agent)
- Basic pygame-based Space Invaders clone
- Core game mechanics: player movement, shooting, invader grid, collision detection, scoring
- Sprite assets: player.png, green_alien.png, red_alien.png, yellow_alien.png, explosion.png
- Readme with basic instructions
- Build configuration (pyproject.toml) incomplete - only included assets, not Python source

### Agent Interventions Completed

#### 1. Project Build & Quality Fixes
- Fixed hatchling build configuration to include Python package files
- Changed from `include` only to proper `packages = ["invader_stepfun"]` configuration
- Added `pygame-ce` dependency correctly
- Verified build produces complete wheel with all assets

#### 2. Development Tooling Setup
- Installed dev dependencies: mypy (type checking), ruff (linting)
- Verified code quality: all checks pass
- Ensured proper uv workflow: `uv sync`, `uv run`, `uv build`

#### 3. Package Installation Fix
- Resolved issue with `uv run invaders` entry point
- Built wheel and installed with `uv pip install dist/*.whl`
- Verified entry point works correctly

#### 4. Sound Integration (Major Feature)
- Downloaded classic Space Invaders sound effects from ClassicGaming.cc
- Added sounds directory with 8 WAV files:
  * `shoot.wav` - player laser sound
  * `invaderkilled.wav` - alien destruction
  * `explosion.wav` - player death
  * `fastinvader1-4.wav` - invader movement sounds (different variations)
  * `ufo_highpitch.wav` - mystery ship sound
- Modified game code to load and play sounds using pygame.mixer
- Integrated sound playback at appropriate events:
  * Shooting triggers "shoot" sound
  * Invader killed triggers "invader_killed" sound
  * Player death triggers "explosion" sound
- Added fallback behavior if sounds fail to load (graceful degradation)
- Updated pyproject.toml to include `invader_stepfun/assets/sounds/*.wav` in wheel
- Updated README.md with sound attribution

---

## Current Status

### Working Features
✅ Full Space Invaders gameplay mechanics:
  - 5x10 invader grid with alternating alien sprites
  - Player ship movement (left/right) with smooth bounds checking
  - Bullet shooting with spacebar
  - Invader grid movement pattern (side-to-side, advancing downward)
  - Collision detection (bullets vs invaders, player vs invaders)
  - Explosion animation (12-frame sprite sheet)
  - Score tracking (10 points per invader)
  - Win/lose conditions (game over when player dies or invaders reach bottom)
  - Frame rate capped at 60 FPS

✅ Sound system:
  - Classic 1978 Taito Space Invaders arcade sounds
  - Proper pygame.mixer integration
  - Sound effects for shooting, kills, and explosions
  - All sound assets included in built package

✅ Quality Assurance:
  - Type hints complete (mypy: Success)
  - Linting passes (ruff: All checks passed)
  - Code compiles successfully
  - Build includes all assets (PNG sprites + WAV sounds)

✅ Distribution:
  - Proper Python package structure
  - uv workflow validated
  - `uv run invaders` works after installation
  - Wheel contains all necessary files

### Project Structure
```
invader-stepfun/
├── invader_stepfun/
│   ├── __init__.py
│   ├── main.py                     # Main game module with all game logic
│   └── assets/
│       ├── player.png              # Player ship sprite
│       ├── green_alien.png         # Alien sprite variants (3 colors)
│       ├── red_alien.png
│       ├── yellow_alien.png
│       ├── explosion.png           # 12-frame explosion sprite sheet
│       └── sounds/                 # Sound effects directory
│           ├── shoot.wav
│           ├── invaderkilled.wav
│           ├── explosion.wav
│           ├── fastinvader1.wav
│           ├── fastinvader2.wav
│           ├── fastinvader3.wav
│           ├── fastinvader4.wav
│           └── ufo_highpitch.wav
├── dist/                           # Built packages
│   ├── invader_stepfun-0.1.0-py3-none-any.whl
│   └── invader_stepfun-0.1.0.tar.gz
├── pyproject.toml                  # Project configuration (hatchling)
├── uv.lock                         # Dependency lock file
├── README.md                       # User documentation
├── run_game.py                     # Simple runner script
└── (AGENTS.md)                    # This file

```

---

## Technical Details

### Core Architecture
- **Pattern:** Single-class design with dataclasses for game entities
- **Main Class:** `Game` - encapsulates entire game state and loop
- **Entity Types (dataclasses):**
  * `Player` - ship controlled by user
  * `Invader` - individual alien enemy
  * `Bullet` - player projectiles
  * `Explosion` - animated explosion effects

### Game Loop
- Standard Pygame event-driven loop at 60 FPS
- Event handling: QUIT, KEYDOWN (ESC, SPACE)
- Continuous key state checking for smooth player movement
- Update sequence: bullets → invaders → collisions → draw
- Rendering: direct surface blitting with sprite or rectangle fallbacks

### Collision Detection
- AABB (axis-aligned bounding box) using `pygame.Rect.colliderect()`
- Double loop: bullets check against all invaders (could be optimized with spatial partitioning)
- Player vs invader collision triggers immediate game over
- Invader reaching bottom edge also triggers game over

### Asset Loading
- Path resolution using `os.path.join(os.path.dirname(__file__), "assets")`
- Sprite loading with `.convert_alpha()` for transparency
- Sprite sheet parsing for explosion animation (12 frames from single image)
- Sound loading with `pygame.mixer.Sound()`, with error handling and fallbacks
- All assets included in wheel via hatchling `include` directive

### Sound System
- Uses `pygame.mixer` module (initialized with `pygame.init()`)
- Dictionary-based sound registry: `self.sounds: Dict[str, pygame.mixer.Sound]`
- Sound channels not explicitly managed (uses default channel allocation)
- Graceful degradation: missing sound files print warning but don't crash

### Build Configuration
**pyproject.toml highlights:**
```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["invader_stepfun"]
include = [
    "invader_stepfun/assets/*.png",
    "invader_stepfun/assets/sounds/*.wav",
]

[project.scripts]
invaders = "invader_stepfun.main:main"
```

---

## Development Guidelines for Future Agents

### Code Style & Standards
- Follow Python PEP8 with type hints on all function signatures
- Use dataclasses for simple data-holding classes
- Document all methods and classes with docstrings
- Use descriptive variable names; avoid magic numbers (hard-coded values should have comments explaining purpose)
- Error handling: use try/except for asset loading, provide fallbacks
- Keep methods small and focused (single responsibility)

### Package Management
- Use `uv` for all dependency management (never pip directly)
- Add dependencies with `uv add <package>`
- Dev dependencies: `mypy>=1.19.1`, `ruff>=0.15.0`
- Always run `uv sync` after modifying pyproject.toml
- Build with `uv build`
- Test with `uv run <module>` or after install: `uv run <entry-point>`

### Asset Handling
- Place all game assets in `invader_stepfun/assets/`
- Sprites in `assets/` root, sounds in `assets/sounds/`
- Use relative paths with `os.path.join(os.path.dirname(__file__), "assets", <filename>)`
- For Sprites: load with `.convert_alpha()` for PNG transparency
- For Sounds: load as `pygame.mixer.Sound`, handle `pygame.error` exceptions
- Update `pyproject.toml` `include` list for any new asset file types

### Pygame Best Practices
- Call `pygame.init()` once at start (already done in Game.__init__)
- Use `pygame.time.Clock().tick(60)` to cap framerate
- Always process all events in queue each frame to prevent window freezing
- Use `get_rect()` methods on entity classes for consistent collision detection
- Draw order matters: background → entities → UI overlay → `pygame.display.flip()`

### Testing & Validation
- Before committing changes, run:
  * `uv run ruff check invader_stepfun/`
  * `uv run mypy invader_stepfun/`
  * `uv build` (to ensure package builds correctly)
- Test game runs: `uv run python -m invader_stepfun.main` or `uv run invaders` (if installed)
- Verify new assets are accessible in distributed package by inspecting wheel contents

### Common Issues & Solutions
**Problem:** `uv run invaders` says "ModuleNotFoundError"  
**Solution:** Package must be installed into venv: `uv pip install dist/invader_stepfun-0.1.0-py3-none-any.whl` (not `uv add` due to self-dependency restrictions)

**Problem:** Sound not playing  
**Check:** 
- pygame.mixer initialized (it is via `pygame.init()`)
- Sound files exist at correct path
- No errors during sound loading (check warning messages)
- Sound playback triggered at correct event moments

**Problem:** Build missing assets  
**Solution:** Update `pyproject.toml` `include` list and rebuild with `uv build`

### Known Limitations & Technical Debt
- Collision detection: O(n*m) bullet-invader checks; could optimize with spatial partitioning or grid
- No sound channel management (could cause overlapping/cutoff if many sounds triggered simultaneously)
- Hard-coded screen dimensions (800x600) and game parameters; consider making configuration more flexible
- No volume control or mute option
- Invader movement uses simple timer; could be tuned for authentic feel (speed increases as invaders are killed)
- Sound effects currently loaded for all classic sounds but only 3 are used; fast invader sounds and UFO sound are reserved for future features

---

## Future Enhancement Ideas

### High Priority
- Volume control and mute toggle
- Intro/start screen with instructions
- High score persistence (save to file)
- Restart game functionality (without restarting program)
- Pause feature (P key)

### Medium Priority
- Mystery UFO ship (appears periodically, moves horizontally across top)
- Invader speed increase as count decreases (classic Space Invaders mechanic)
- Different invader sprites/behaviors per row (snaking movement patterns)
- Sprite animation for invaders (multiple frames)
- Player lives system (3 lives)
- Defensible barriers/shelters (destructible)

### Sound Integration Ready (Not Yet Used)
- Fast invader movement sounds triggered during edge-hitting movement
- UFO sound when mystery ship appears
- Possibly background music (there are 2 music tracks on ClassicGaming.cc)

### Polish
- Boot-up sequence with attribution/logo
- Game over screen with final score and restart prompt
- Wave/level progression
- Particle effects for explosions
- Screen shake on impacts
- Dynamic lighting/glow effects

---

## Asset Attribution & Licenses

### Sprites (Already in README.md)
- Player and Alien sprites: Clear_code (CC-BY 4.0, OpenGameArt.org)
- Explosion animation: JROB774 (CC-BY 3.0, OpenGameArt.org)

### Sound Effects (New)
- Source: ClassicGaming.cc - "Sound Effects and Music from Space Invaders"
- Content: Authentic audio from the 1978 Taito arcade game
- License: Free for personal and commercial use (per website's terms)
- Attribution: "Classic Space Invaders sounds from the 1978 Taito arcade game, available at classicgaming.cc"
- Files included: shoot, invaderkilled, explosion, fastinvader1-4, ufo_highpitch

---

## Contact & Support

For issues or enhancements, refer to project repository or contact maintainer.

**Last Updated:** 2025-02-07 (by agent during sound integration session)
