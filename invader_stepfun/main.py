"""Space Invaders clone using pygame-ce."""

import pygame
from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict
import os


@dataclass
class Player:
    """Player ship."""

    x: float
    y: float
    width: int = 50
    height: int = 30
    speed: float = 5.0
    color: Tuple[int, int, int] = (0, 255, 0)  # Green
    sprite: Optional[pygame.Surface] = None

    def move(self, dx: float, screen_width: int) -> None:
        """Move the player horizontally within screen bounds."""
        self.x += dx * self.speed
        self.x = max(0, min(screen_width - self.width, self.x))

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the player ship."""
        if self.sprite:
            screen.blit(self.sprite, (int(self.x), int(self.y)))
        else:
            pygame.draw.rect(
                screen, self.color, (int(self.x), int(self.y), self.width, self.height)
            )

    def get_rect(self) -> pygame.Rect:
        """Get the player's rectangular collision area."""
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)


@dataclass
class Invader:
    """Individual alien invader."""

    x: float
    y: float
    width: int = 30
    height: int = 20
    speed: float = 2.0
    color: Tuple[int, int, int] = (255, 0, 0)  # Red
    sprite: Optional[pygame.Surface] = None

    def move(self, dx: float, dy: float) -> None:
        """Move the invader."""
        self.x += dx * self.speed
        self.y += dy * self.speed

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the invader."""
        if self.sprite:
            screen.blit(self.sprite, (int(self.x), int(self.y)))
        else:
            pygame.draw.rect(
                screen, self.color, (int(self.x), int(self.y), self.width, self.height)
            )

    def get_rect(self) -> pygame.Rect:
        """Get the invader's rectangular collision area."""
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)


@dataclass
class Bullet:
    """Player bullet."""

    x: float
    y: float
    width: int = 4
    height: int = 10
    speed: float = 8.0
    color: Tuple[int, int, int] = (255, 255, 0)  # Yellow

    def update(self) -> None:
        """Move the bullet upward."""
        self.y -= self.speed

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the bullet."""
        pygame.draw.rect(
            screen, self.color, (int(self.x), int(self.y), self.width, self.height)
        )

    def get_rect(self) -> pygame.Rect:
        """Get the bullet's rectangular collision area."""
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)


@dataclass
class Explosion:
    """Explosion animation."""

    x: float
    y: float
    frames: List[pygame.Surface]
    current_frame: int = 0
    frame_delay: int = 3  # frames to wait between animation frames
    frame_counter: int = 0
    width: int = 96
    height: int = 96

    def update(self) -> bool:
        """
        Update the explosion animation.

        Returns:
            True if the animation is still active, False if it's complete.
        """
        self.frame_counter += 1
        if self.frame_counter >= self.frame_delay:
            self.frame_counter = 0
            self.current_frame += 1
        return self.current_frame < len(self.frames)

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the current frame of the explosion."""
        if self.current_frame < len(self.frames):
            frame = self.frames[self.current_frame]
            screen.blit(frame, (int(self.x), int(self.y)))

    def get_rect(self) -> pygame.Rect:
        """Get the explosion's rectangular collision area."""
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)


class Game:
    """Main game class."""

    def __init__(self) -> None:
        """Initialize the game."""
        pygame.init()
        self.screen_width = 800
        self.screen_height = 600
        self.screen = pygame.display.set_mode(
            (self.screen_width, self.screen_height)
        )
        pygame.display.set_caption("Space Invaders")
        self.clock = pygame.time.Clock()
        self.running = True
        self.font = pygame.font.Font(None, 36)

        # Sprite attributes (will be loaded)
        self.player_sprite: Optional[pygame.Surface] = None
        self.alien_sprites: List[Optional[pygame.Surface]] = []
        self.explosion_frames: List[pygame.Surface] = []

        # Sound attributes
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.sound_enabled = True
        self.music_enabled = False

        # Load assets (sprites and sounds)
        self._load_assets()

        # Game objects
        self.player = Player(
            x=self.screen_width // 2 - 25, y=self.screen_height - 60,
            sprite=self.player_sprite
        )
        self.bullets: List[Bullet] = []
        self.invaders: List[Invader] = []
        self.explosions: List[Explosion] = []
        self.invader_direction = 1  # 1 for right, -1 for left
        self.invader_move_down_after_edge = False
        self.invader_move_down_timer = 0

        # Game state
        self.score = 0
        self.game_over = False
        self.invaders_remaining = 0

        self._create_invader_grid()

    def _load_assets(self) -> None:
        """Load all sprite and sound assets."""
        # Get the path to the assets directory within the package
        assets_dir = os.path.join(os.path.dirname(__file__), "assets")

        # Load player sprite
        player_sprite_path = os.path.join(assets_dir, "player.png")
        if os.path.exists(player_sprite_path):
            self.player_sprite = pygame.image.load(player_sprite_path).convert_alpha()
        else:
            self.player_sprite = None

        # Load alien sprites (different colors)
        # self.alien_sprites is already initialized in __init__
        for filename in ["green_alien.png", "red_alien.png", "yellow_alien.png"]:
            path = os.path.join(assets_dir, filename)
            if os.path.exists(path):
                sprite = pygame.image.load(path).convert_alpha()
                self.alien_sprites.append(sprite)
            else:
                self.alien_sprites.append(None)

        # Load explosion sprite sheet
        explosion_sheet_path = os.path.join(assets_dir, "explosion.png")
        # self.explosion_frames is already initialized in __init__
        if os.path.exists(explosion_sheet_path):
            sheet = pygame.image.load(explosion_sheet_path).convert_alpha()
            # The explosion sprite sheet is 96x96 per frame, with 12 frames horizontally
            frame_width = 96
            frame_height = 96
            num_frames = 12
            for i in range(num_frames):
                frame = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                frame.blit(sheet, (0, 0), (i * frame_width, 0, frame_width, frame_height))
                self.explosion_frames.append(frame)

        # Load sounds
        sounds_dir = os.path.join(assets_dir, "sounds")
        if os.path.exists(sounds_dir) and self.sound_enabled:
            sound_files = {
                "shoot": "shoot.wav",
                "invader_killed": "invaderkilled.wav",
                "explosion": "explosion.wav",
                "fast_invader_1": "fastinvader1.wav",
                "fast_invader_2": "fastinvader2.wav",
                "fast_invader_3": "fastinvader3.wav",
                "fast_invader_4": "fastinvader4.wav",
                "ufo": "ufo_highpitch.wav",
            }
            for sound_name, filename in sound_files.items():
                sound_path = os.path.join(sounds_dir, filename)
                if os.path.exists(sound_path):
                    try:
                        self.sounds[sound_name] = pygame.mixer.Sound(sound_path)
                    except pygame.error as e:
                        print(f"Warning: Could not load sound {filename}: {e}")

    def _create_invader_grid(self) -> None:
        """Create a grid of invaders."""
        self.invaders.clear()
        cols = 10
        rows = 5
        spacing_x = 50
        spacing_y = 40
        start_x = 50
        start_y = 50

        for row in range(rows):
            # Cycle through alien sprites for different rows
            sprite = None
            if self.alien_sprites:
                sprite = self.alien_sprites[row % len(self.alien_sprites)]
            for col in range(cols):
                x = start_x + col * spacing_x
                y = start_y + row * spacing_y
                self.invaders.append(Invader(x=x, y=y, sprite=sprite))

        self.invaders_remaining = len(self.invaders)

    def _update_invaders(self) -> None:
        """Update invader positions and movement pattern."""
        if not self.invaders:
            return

        # Check if any invader hit the edge
        hit_edge = False
        for invader in self.invaders:
            if (invader.x + invader.width >= self.screen_width and self.invader_direction == 1) or \
               (invader.x <= 0 and self.invader_direction == -1):
                hit_edge = True
                break

        if hit_edge:
            self.invader_direction *= -1
            self.invader_move_down_after_edge = True
            self.invader_move_down_timer = 10  # frames to move down

        # Move invaders
        dx = self.invader_direction
        dy = 0
        if self.invader_move_down_after_edge and self.invader_move_down_timer > 0:
            dy = 5  # Move down
            self.invader_move_down_timer -= 1
            if self.invader_move_down_timer == 0:
                self.invader_move_down_after_edge = False

        for invader in self.invaders:
            invader.move(dx, dy)

    def _check_collisions(self) -> None:
        """Check collisions between bullets and invaders, and player with invaders."""
        # Bullet vs Invader collisions
        bullets_to_remove: List[Bullet] = []
        invaders_to_remove: List[Invader] = []
        explosions_to_add: List[Explosion] = []

        for bullet in self.bullets:
            bullet_rect = bullet.get_rect()
            for invader in self.invaders:
                if invader.get_rect().colliderect(bullet_rect):
                    bullets_to_remove.append(bullet)
                    invaders_to_remove.append(invader)
                    self.score += 10
                    # Play invader killed sound
                    if "invader_killed" in self.sounds:
                        self.sounds["invader_killed"].play()
                    # Create explosion at invader position
                    if self.explosion_frames:
                        explosion = Explosion(
                            x=invader.x + invader.width // 2 - 48,  # Center the explosion
                            y=invader.y + invader.height // 2 - 48,
                            frames=self.explosion_frames
                        )
                        explosions_to_add.append(explosion)
                    break  # bullet hits only one invader

        # Remove hit objects
        for bullet in bullets_to_remove:
            if bullet in self.bullets:
                self.bullets.remove(bullet)

        for invader in invaders_to_remove:
            if invader in self.invaders:
                self.invaders.remove(invader)

        # Add explosions
        self.explosions.extend(explosions_to_add)

        self.invaders_remaining = len(self.invaders)

        # Player vs Invader collisions
        player_rect = self.player.get_rect()
        for invader in self.invaders:
            if invader.get_rect().colliderect(player_rect):
                # Play explosion sound for player death
                if "explosion" in self.sounds:
                    self.sounds["explosion"].play()
                self.game_over = True
                break

        # Invaders reaching bottom
        for invader in self.invaders:
            if invader.y + invader.height >= self.player.y:
                # Play explosion sound for player death
                if "explosion" in self.sounds:
                    self.sounds["explosion"].play()
                self.game_over = True
                break

    def _draw(self) -> None:
        """Draw all game objects."""
        self.screen.fill((0, 0, 0))  # Black background

        # Draw player
        self.player.draw(self.screen)

        # Draw bullets
        for bullet in self.bullets:
            bullet.draw(self.screen)

        # Draw invaders
        for invader in self.invaders:
            invader.draw(self.screen)

        # Draw explosions (update and draw)
        explosions_to_remove: List[Explosion] = []
        for explosion in self.explosions:
            if not explosion.update():
                explosions_to_remove.append(explosion)
            explosion.draw(self.screen)

        # Remove finished explosions
        for explosion in explosions_to_remove:
            if explosion in self.explosions:
                self.explosions.remove(explosion)

        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (10, 10))

        # Draw remaining invaders
        invaders_text = self.font.render(f"Invaders: {self.invaders_remaining}", True, (255, 255, 0))
        self.screen.blit(invaders_text, (10, 50))

        if self.game_over:
            game_over_text = self.font.render("GAME OVER", True, (255, 0, 0))
            text_rect = game_over_text.get_rect(
                center=(self.screen_width // 2, self.screen_height // 2)
            )
            self.screen.blit(game_over_text, text_rect)

        pygame.display.flip()

    def run(self) -> None:
        """Main game loop."""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif event.key == pygame.K_SPACE and not self.game_over:
                        # Shoot bullet
                        bullet_x = self.player.x + self.player.width // 2 - 1
                        bullet_y = self.player.y
                        self.bullets.append(Bullet(x=bullet_x, y=bullet_y))
                        # Play shoot sound
                        if "shoot" in self.sounds:
                            self.sounds["shoot"].play()

            # Handle continuous key presses
            if not self.game_over:
                keys = pygame.key.get_pressed()
                if keys[pygame.K_LEFT]:
                    self.player.move(-1, self.screen_width)
                if keys[pygame.K_RIGHT]:
                    self.player.move(1, self.screen_width)

                # Update bullets
                for bullet in self.bullets[:]:
                    bullet.update()
                    # Remove bullets that are off-screen
                    if bullet.y < 0:
                        self.bullets.remove(bullet)

                # Update invaders
                self._update_invaders()

                # Check collisions
                self._check_collisions()

                # Check win condition
                if self.invaders_remaining == 0:
                    self.game_over = True

            self._draw()
            self.clock.tick(60)

        pygame.quit()


def main() -> None:
    """Main entry point for the game."""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
