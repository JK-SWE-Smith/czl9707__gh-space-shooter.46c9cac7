"""Explosion effects for bullet hits and enemy destruction."""

import math
import random
from typing import TYPE_CHECKING, Literal

from PIL import ImageDraw

from ...constants import (
    EXPLOSION_DURATION_LARGE,
    EXPLOSION_DURATION_SMALL,
    EXPLOSION_MAX_RADIUS_LARGE,
    EXPLOSION_MAX_RADIUS_SMALL,
    EXPLOSION_PARTICLE_COUNT_LARGE,
    EXPLOSION_PARTICLE_COUNT_SMALL,
)
from .drawable import Drawable

if TYPE_CHECKING:
    from ..game_state import GameState
    from ..render_context import RenderContext


class Explosion(Drawable):
    """Particle explosion effect that expands and fades out."""

    def __init__(self, x: float, y: float, size: Literal["small", "large"], game_state: "GameState"):
        """
        Initialize an explosion.

        Args:
            x: X position (week, 0-51)
            y: Y position (day, 0-6)
            size: "small" for bullet hits, "large" for enemy destruction
            game_state: Reference to game state for self-removal
        """
        self.x = x
        self.y = y
        self.game_state = game_state
        self.elapsed_time = 0.0  # Seconds elapsed since explosion started
        self.duration = EXPLOSION_DURATION_SMALL if size == "small" else EXPLOSION_DURATION_LARGE
        self.max_radius = EXPLOSION_MAX_RADIUS_SMALL if size == "small" else EXPLOSION_MAX_RADIUS_LARGE
        self.particle_count = EXPLOSION_PARTICLE_COUNT_SMALL if size == "small" else EXPLOSION_PARTICLE_COUNT_LARGE
        self.particle_angles = [random.uniform(0, 2 * math.pi) for _ in range(self.particle_count)]

    def animate(self, delta_time: float) -> None:
        """Progress the explosion animation and remove when complete.

        Args:
            delta_time: Time elapsed since last frame in seconds.
        """
        self.elapsed_time += delta_time
        if self.elapsed_time >= self.duration:
            self.game_state.explosions.remove(self)

    def draw(self, draw: ImageDraw.ImageDraw, context: 'RenderContext') ->None:
        """Draw expanding particle explosion with fade effect."""
        # Calculate progress (0.0 to 1.0)
        progress = self.elapsed_time / self.duration
    
        # Skip if animation is complete
        if progress >= 1.0:
            return
    
        # Calculate current radius with ease-out for natural explosion effect
        # Quadratic ease-out: starts fast, slows down
        current_radius = self.max_radius * (1 - (1 - progress) ** 2)
    
        # Calculate alpha for fade effect (fades out as time progresses)
        alpha = int(255 * (1 - progress))
    
        # Convert game coordinates to screen coordinates
        screen_x, screen_y = context.game_to_screen(self.x, self.y)
    
        # Draw each particle
        for angle in self.particle_angles:
            # Calculate particle position
            particle_x = screen_x + math.cos(angle) * current_radius
            particle_y = screen_y + math.sin(angle) * current_radius
        
            # Draw particle as a small circle/ellipse
            # Using a small radius that also shrinks as the explosion fades
            particle_radius = max(1, int(3 * (1 - progress)))
        
            # Draw the particle with the calculated alpha
            draw.ellipse(
                [
                    particle_x - particle_radius,
                    particle_y - particle_radius,
                    particle_x + particle_radius,
                    particle_y + particle_radius
                ],
                fill=(255, 128, 0, alpha)  # Orange color with alpha
            )
