"""Enemy objects representing contribution graph data."""

from typing import TYPE_CHECKING

from PIL import ImageDraw

from .drawable import Drawable
from .explosion import Explosion

if TYPE_CHECKING:
    from ..game_state import GameState
    from ..render_context import RenderContext


class Enemy(Drawable):
    """Represents an enemy at a specific position."""

    def __init__(self, x: int, y: int, health: int, game_state: 'GameState'):
        """
        Initialize an enemy.

        Args:
            x: Week position in contribution grid (0-51)
            y: Day position in contribution grid (0-6, Sun-Sat)
            health: Initial health/lives (1-4)
            game_state: Reference to game state for self-removal when destroyed
        """
        self.x = x
        self.y = y
        self.health = health
        self.game_state = game_state

    def take_damage(self) -> None:
        """
        Enemy takes 1 damage and removes itself from game if destroyed.
        Creates a large explosion when destroyed.
        """
        self.health -= 1
        if self.health <= 0:
            # Create explosion at enemy position
            explosion = Explosion(self.x, self.y, is_large=True)
            self.game_state.add_explosion(explosion)
            # Remove this enemy from the game
            self.game_state.remove_enemy(self)

    def animate(self, delta_time: float) -> None:
        """Update enemy state for next frame (enemies don't animate currently)."""
        pass

    def draw(self, draw: ImageDraw.ImageDraw, context: 'RenderContext') -> None:
        """Draw the enemy at its position with rounded corners."""
        # Calculate pixel position from grid coordinates
        pixel_x = context.grid_offset_x + self.x * context.cell_size
        pixel_y = context.grid_offset_y + self.y * context.cell_size
        
        # Calculate cell dimensions (with small padding)
        padding = 2
        cell_size = context.cell_size - padding * 2
        
        # Define the bounding box
        x1 = pixel_x + padding
        y1 = pixel_y + padding
        x2 = x1 + cell_size
        y2 = y1 + cell_size
        
        # Draw rectangle with rounded corners
        # Color based on health (1-4 lives)
        health_colors = {
            1: (255, 100, 100),  # Red - critical
            2: (255, 200, 100),  # Orange - damaged
            3: (255, 255, 100),  # Yellow - moderate
            4: (100, 255, 100),  # Green - full health
        }
        fill_color = health_colors.get(self.health, (255, 255, 255))
        
        # Draw rounded rectangle
        draw.rounded_rectangle([x1, y1, x2, y2], radius=4, fill=fill_color, outline=(0, 0, 0))
