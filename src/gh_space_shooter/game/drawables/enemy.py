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

    def __init__(self, x: int, y: int, health: int, game_state: "GameState"):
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
            # Create large explosion with green color (enemy color)
            explosion = Explosion(self.x, self.y, "large", self.game_state)
            self.game_state.explosions.append(explosion)
            self.game_state.enemies.remove(self)

    def animate(self, delta_time: float) -> None:
        """Update enemy state for next frame (enemies don't animate currently)."""
        pass

    def draw(self, draw: ImageDraw.ImageDraw, context: 'RenderContext') ->None:
        """Draw the enemy at its position with rounded corners."""
        # Get pixel position from grid coordinates
        x, y = context.get_position(self.x, self.y)
        cell_size = context.cell_size
    
        # Calculate padding and actual size
        padding = cell_size // 8
        size = cell_size - padding * 2
    
        # Color based on health (green = healthy, red = low health)
        health_colors = {
            4: (50, 200, 50),    # Green - full health
            3: (200, 200, 50),   # Yellow
            2: (200, 150, 50),   # Orange
            1: (200, 50, 50),    # Red - critical
        }
        color = health_colors.get(self.health, (50, 200, 50))
    
        # Draw rounded rectangle
        corner_radius = size // 3
        draw.rounded_rectangle(
            [x + padding, y + padding, x + padding + size, y + padding + size],
            radius=corner_radius,
            fill=color,
            outline=(0, 0, 0),
            width=1
        )
