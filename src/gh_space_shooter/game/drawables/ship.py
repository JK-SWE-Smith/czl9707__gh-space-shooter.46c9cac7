"""Player ship object."""

from typing import TYPE_CHECKING

from PIL import ImageDraw

from ...constants import SHIP_POSITION_Y, SHIP_SPEED
from .drawable import Drawable

if TYPE_CHECKING:
    from ..game_state import GameState
    from ..render_context import RenderContext


class Ship(Drawable):
    """Represents the player's ship."""

    def __init__(self, game_state: 'GameState'):
        """Initialize the ship at starting position."""
        self.x = game_state.width // 2
        self.y = SHIP_POSITION_Y
        self.target_x = self.x
        self.shoot_cooldown = 0.3  # seconds between shots
        self.shoot_timer = 0.0  # time since last shot

    def move_to(self, x: int):
        """
        Move ship to a new x position.

        Args:
            x: Target x position
        """
        self.target_x = x

    def is_moving(self) -> bool:
        """Check if ship is moving to a new position."""
        return self.x != self.target_y

    def can_shoot(self) -> bool:
        """Check if ship can shoot (cooldown has finished)."""
        return self.shoot_timer <= 0.0

    def animate(self, delta_time: float) -> None:
        """Update ship position, moving toward target at constant speed.

        Args:
            delta_time: Time elapsed since last frame in seconds.
        """
        # Update shoot cooldown timer
        if self.shoot_timer > 0:
            self.shoot_timer -= delta_time
        
        # Move toward target
        if self.is_moving():
            distance = self.target_x - self.x
            move_amount = SHIP_SPEED * delta_time
            
            if abs(distance) <= move_amount:
                self.x = self.target_x
            else:
                self.x += move_amount if distance > 0 else -move_amount

    def draw(self, draw: ImageDraw.ImageDraw, context: 'RenderContext') -> None:
        """Draw a simple Galaga-style ship."""
        # Draw a simple triangular ship shape
        ship_width = 30
        ship_height = 20
        
        # Triangle points (pointing up)
        top = (self.x, self.y - ship_height // 2)
        bottom_left = (self.x - ship_width // 2, self.y + ship_height // 2)
        bottom_right = (self.x + ship_width // 2, self.y + ship_height // 2)
        
        # Draw filled triangle
        draw.polygon([top, bottom_left, bottom_right], fill='cyan', outline='white')
        
        # Draw cockpit detail
        cockpit_top = (self.x, self.y - ship_height // 4)
        cockpit_bottom = (self.x, self.y + ship_height // 4)
        draw.line([cockpit_top, cockpit_bottom], fill='blue', width=2)
