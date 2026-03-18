"""Bullet objects fired by the ship."""

from typing import TYPE_CHECKING

from PIL import ImageDraw

from ...constants import BULLET_SPEED, BULLET_TRAILING_LENGTH, BULLET_TRAIL_SPACING, SHIP_POSITION_Y
from .drawable import Drawable
from .explosion import Explosion

if TYPE_CHECKING:
    from .enemy import Enemy
    from ..game_state import GameState
    from ..render_context import RenderContext


class Bullet(Drawable):
    """Represents a bullet fired by the ship."""

    def __init__(self, x: int, game_state: "GameState"):
        """
        Initialize a bullet at ship's firing position.

        Args:
            x: Week position where bullet is fired (0-51)
            game_state: Reference to game state for collision detection and self-removal
        """
        self.x = x
        self.y: float = SHIP_POSITION_Y - 1
        self.game_state = game_state


    def _check_collision(self) -> "Enemy | None":
        """Check if bullet has hit an enemy at its current position."""
        for enemy in self.game_state.enemies:
            if enemy.x == self.x and enemy.y >= self.y:
                return enemy
        return None

    def animate(self, delta_time: float) -> None:
        """Update bullet position, check for collisions, and remove on hit.

        Args:
            delta_time: Time elapsed since last frame in seconds.
        """
        self.y -= BULLET_SPEED * delta_time
        hit_enemy = self._check_collision()
        if hit_enemy:
            explosion = Explosion(self.x, self.y, "small", self.game_state)
            self.game_state.explosions.append(explosion)
            hit_enemy.take_damage()
            self.game_state.bullets.remove(self)
        if self.y < -10:  # magic number to remove off-screen bullets
            self.game_state.bullets.remove(self)

    def draw(self, draw: ImageDraw.ImageDraw, context: "RenderContext") -> None:
        """Draw the bullet with trailing tail effect."""

        for i in range(BULLET_TRAILING_LENGTH):
            trail_y = self.y + (i + 1) * BULLET_TRAIL_SPACING
            fade_factor = (i + 1) / BULLET_TRAILING_LENGTH / 2
            self._draw_bullet(draw, context, (self.x, trail_y), fade_factor=fade_factor)

        self._draw_bullet(draw, context, (self.x, self.y), fade_factor=0.3, offset=.6)
        self._draw_bullet(draw, context, (self.x, self.y), fade_factor=0.4, offset=.4)
        self._draw_bullet(draw, context, (self.x, self.y), fade_factor=0.5, offset=.2)
        self._draw_bullet(draw, context, (self.x, self.y))

    def _draw_bullet(self, draw: ImageDraw.ImageDraw, context: 'RenderContext',
        position: tuple[float, float], fade_factor: float=1, offset: float=0
        ) ->None:
        """Draw a single bullet element at the given position with fade and offset effects."""
        x, y = position
    
        # Convert game coordinates to pixel coordinates
        pixel_x = x * context.cell_width
        pixel_y = y * context.cell_height
    
        # Calculate bullet size based on offset (higher offset = smaller bullet)
        # Base size is the cell dimensions, reduced by the offset factor
        bullet_width = context.cell_width * (1 - offset)
        bullet_height = context.cell_height * (1 - offset)
    
        # Calculate center offset to keep bullet centered
        x_offset = (context.cell_width - bullet_width) / 2
        y_offset = (context.cell_height - bullet_height) / 2
    
        # Create bounding box
        bbox = [
            pixel_x + x_offset,
            pixel_y + y_offset,
            pixel_x + x_offset + bullet_width,
            pixel_y + y_offset + bullet_height
        ]
    
        # Get bullet color with alpha based on fade_factor
        # Assuming context has a bullet_color attribute
        bullet_color = context.bullet_color
    
        # Apply fade factor to alpha channel
        if len(bullet_color) == 4:  # RGBA
            r, g, b, a = bullet_color
            alpha = int(a * fade_factor)
            color = (r, g, b, alpha)
        else:  # RGB, assume white/gray for bullet
            color = bullet_color
    
        # Draw the bullet as a rectangle
        draw.rectangle(bbox, fill=color)
