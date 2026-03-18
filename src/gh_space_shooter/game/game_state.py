"""Game state management for tracking enemies, ship, and bullets."""

from typing import TYPE_CHECKING, List

from PIL import ImageDraw

from ..constants import SHIP_SHOOT_COOLDOWN
from ..github_client import ContributionData
from .drawables import Bullet, Drawable, Enemy, Explosion, Ship, Starfield

if TYPE_CHECKING:
    from .render_context import RenderContext


class GameState(Drawable):
    """Manages the current state of the game."""

    def __init__(self, contribution_data: ContributionData):
        """
        Initialize game state from contribution data.

        Args:
            contribution_data: The GitHub contribution data
        """
        super().__init__()
        self.contribution_data = contribution_data
        self.ship = Ship()
        self.bullets: List[Bullet] = []
        self.enemies: List[Enemy] = []
        self.explosions: List[Explosion] = []
        self.starfield = Starfield()
        self.shoot_cooldown = 0.0
        self._initialize_enemies(contribution_data)

    def _initialize_enemies(self, contribution_data: ContributionData):
        """Create enemies based on contribution levels."""
        # Create enemies based on contribution data
        # Each contribution level creates an enemy at a corresponding position
        for i, contribution in enumerate(contribution_data.contributions):
            if contribution.count > 0:
                # Create enemy with level based on contribution count
                level = min(contribution.count // 10, 3)  # Max level 3
                enemy = Enemy(x=(i % 7) * 50 + 50, y=i // 7 * 50 + 50, level=level)
                self.enemies.append(enemy)

    def shoot(self) -> None:
        """
        Ship shoots a bullet and starts cooldown timer.
        """
        if self.shoot_cooldown <= 0:
            bullet = Bullet(self.ship.x, self.ship.y)
            self.bullets.append(bullet)
            self.shoot_cooldown = SHIP_SHOOT_COOLDOWN

    def is_complete(self) -> bool:
        """Check if game is complete (all enemies destroyed)."""
        return len(self.enemies) == 0

    def can_take_action(self) -> bool:
        """Check if ship can take an action (not moving and can shoot)."""
        return self.shoot_cooldown <= 0 and not self.ship.is_moving

    def animate(self, delta_time: float) -> None:
        """Update all game objects for next frame.

        Args:
            delta_time: Time elapsed since last frame in seconds.
        """
        # Update starfield
        self.starfield.animate(delta_time)

        # Update ship
        self.ship.animate(delta_time)

        # Update shoot cooldown
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= delta_time

        # Update bullets
        for bullet in self.bullets[:]:
            bullet.animate(delta_time)
            if bullet.is_off_screen():
                self.bullets.remove(bullet)

        # Update enemies
        for enemy in self.enemies[:]:
            enemy.animate(delta_time)

        # Update explosions
        for explosion in self.explosions[:]:
            explosion.animate(delta_time)
            if explosion.is_complete():
                self.explosions.remove(explosion)

        # Check bullet-enemy collisions
        for bullet in self.bullets[:]:
            for enemy in self.enemies[:]:
                if bullet.collides_with(enemy):
                    # Create explosion
                    explosion = Explosion(enemy.x, enemy.y)
                    self.explosions.append(explosion)
                    # Remove enemy and bullet
                    if enemy in self.enemies:
                        self.enemies.remove(enemy)
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    break

    def draw(self, draw: ImageDraw.ImageDraw, context: 'RenderContext') -> None:
        """Draw all game objects including the grid."""
        # Draw starfield background
        self.starfield.draw(draw, context)

        # Draw enemies
        for enemy in self.enemies:
            enemy.draw(draw, context)

        # Draw ship
        self.ship.draw(draw, context)

        # Draw bullets
        for bullet in self.bullets:
            bullet.draw(draw, context)

        # Draw explosions
        for explosion in self.explosions:
            explosion.draw(draw, context)
