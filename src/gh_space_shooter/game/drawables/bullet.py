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

    def __init__(self, x: int, game_state: 'GameState'):
        """
        Initialize a bullet at ship's firing position.

        Args:
            x: Week position where bullet is fired (0-51)
            game_state: Reference to game state for collision detection and self-removal
        """
        # Convert week position to pixel position (assuming 52 weeks = screen width)
        # Get screen width from render context would be ideal, but we'll use a reasonable assumption
        # The bullet should be centered in its week column
        from ..game_state import GameState
        self.x = x
        self.game_state = game_state
        # Store position as (x, y) tuple for compatibility with Drawable
        self._position = (float(x), float(SHIP_POSITION_Y))
        self._to_remove = False

    def _check_collision(self) ->'Enemy | None':
        """Check if bullet has hit an enemy at its current position."""
        enemies = self.game_state.enemies
        bullet_x, bullet_y = self._position
        
        for enemy in enemies:
            enemy_pos = enemy.position
            # Check if bullet is at the same position as enemy
            # Assuming enemy position is also a tuple (x, y)
            if abs(bullet_x - enemy_pos[0]) < 1 and abs(bullet_y - enemy_pos[1]) < 1:
                return enemy
        return None

    def animate(self, delta_time: float) ->None:
        """Update bullet position, check for collisions, and remove on hit.

        Args:
            delta_time: Time elapsed since last frame in seconds.
        """
        # Move bullet upward (decreasing y)
        self._position = (self._position[0], self._position[1] - BULLET_SPEED * delta_time)
        
        # Check if bullet is off screen (above the top)
        if self._position[1] < 0:
            self._to_remove = True
            return
        
        # Check for collision with enemies
        hit_enemy = self._check_collision()
        if hit_enemy:
            # Create explosion at enemy position
            explosion = Explosion(hit_enemy.position, self.game_state)
            self.game_state.explosions.append(explosion)
            # Remove the enemy
            self.game_state.enemies.remove(hit_enemy)
            # Remove the bullet
            self._to_remove = True

    def draw(self, draw: ImageDraw.ImageDraw, context: 'RenderContext') ->None:
        """Draw the bullet with trailing tail effect."""
        bullet_x, bullet_y = self._position
        
        # Draw trailing segments
        for i in range(BULLET_TRAILING_LENGTH):
            offset = (i + 1) * BULLET_TRAIL_SPACING
            fade_factor = 1.0 - (i + 1) / (BULLET_TRAILING_LENGTH + 1)
            trail_position = (bullet_x, bullet_y + offset)
            self._draw_bullet(draw, context, trail_position, fade_factor, offset)
        
        # Draw main bullet at current position
        self._draw_bullet(draw, context, (bullet_x, bullet_y), 1.0, 0)

    def _draw_bullet(self, draw: ImageDraw.ImageDraw, context:
        'RenderContext', position: tuple[float, float], fade_factor: float=
        1, offset: float=0) ->None:
        """Draw a single bullet segment with optional fade."""
        # Get bullet dimensions from context or use defaults
        bullet_width = getattr(context, 'bullet_width', 2)
        bullet_height = getattr(context, 'bullet_height', 8)
        
        # Calculate color with fade factor
        # Assuming a bright bullet color that fades to transparent
        base_color = (255, 255, 200)  # Light yellow/white
        faded_color = tuple(int(c * fade_factor) for c in base_color)
        
        # Draw the bullet as a small rectangle/line
        x, y = position
        # Draw a vertical line for the bullet
        draw.line([
            (x, y - bullet_height // 2 + offset),
            (x, y + bullet_height // 2 + offset)
        ], fill=faded_color, width=bullet_width)
