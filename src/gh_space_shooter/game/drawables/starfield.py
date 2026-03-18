"""Animated starfield background."""

import random
from typing import TYPE_CHECKING, TypedDict

from PIL import ImageDraw

from ...constants import NUM_WEEKS, SHIP_POSITION_Y, STAR_SPEED_MIN, STAR_SPEED_MAX
from .drawable import Drawable

if TYPE_CHECKING:
    from ..render_context import RenderContext

class Star(TypedDict):
    x: float
    y: float
    brightness: float
    size: int
    speed: float


class Starfield(Drawable):
    """Animated starfield background with slowly moving stars."""

    def __init__(self) -> None:
        """Initialize the starfield with random stars."""
        self.stars: list[Star] = []
        
        # Create stars - using NUM_WEEKS as the number of stars
        for _ in range(NUM_WEEKS):
            star: Star = {
                'x': random.random(),
                'y': random.random(),
                'brightness': random.random(),
                'size': random.randint(1, 3),
                'speed': random.uniform(STAR_SPEED_MIN, STAR_SPEED_MAX)
            }
            self.stars.append(star)

    def animate(self, delta_time: float) -> None:
        """Move stars downward, wrapping around when they go off screen.

        Args:
            delta_time: Time elapsed since last frame in seconds.
        """
        for star in self.stars:
            # Move star down based on its speed
            star['y'] += star['speed'] * delta_time
            
            # Wrap around when star goes off screen
            if star['y'] > 1.0:
                star['y'] -= 1.0

    def draw(self, draw: ImageDraw.ImageDraw, context: 'RenderContext') -> None:
        """Draw all stars at their current positions."""
        width = context.width
        height = context.height
        
        for star in self.stars:
            # Convert normalized coordinates to pixel coordinates
            x = int(star['x'] * width)
            y = int(star['y'] * height)
            
            # Calculate color based on brightness
            brightness = int(star['brightness'] * 255)
            color = (brightness, brightness, brightness)
            
            # Draw star as ellipse
            size = star['size']
            draw.ellipse(
                [x - size, y - size, x + size, y + size],
                fill=color
            )
