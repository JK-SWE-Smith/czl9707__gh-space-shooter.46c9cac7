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

    def __init__(self, x: float, y: float, size: Literal['small', 'large'],
        game_state: 'GameState'):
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
        self.alive = True

        # Set parameters based on size
        if size == 'small':
            self.duration = EXPLOSION_DURATION_SMALL
            self.max_radius = EXPLOSION_MAX_RADIUS_SMALL
            self.particle_count = EXPLOSION_PARTICLE_COUNT_SMALL
        else:
            self.duration = EXPLOSION_DURATION_LARGE
            self.max_radius = EXPLOSION_MAX_RADIUS_LARGE
            self.particle_count = EXPLOSION_PARTICLE_COUNT_LARGE

        self.elapsed_time = 0.0

        # Create particles with random velocities
        self.particles = []
        for _ in range(self.particle_count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(0.5, 2.0)
            self.particles.append({
                'angle': angle,
                'speed': speed,
            })

    def animate(self, delta_time: float) -> None:
        """Progress the explosion animation and remove when complete.

        Args:
            delta_time: Time elapsed since last frame in seconds.
        """
        self.elapsed_time += delta_time

        if self.elapsed_time >= self.duration:
            self.alive = False
            self.game_state.remove_explosion(self)

    def draw(self, draw: ImageDraw.ImageDraw, context: 'RenderContext') -> None:
        """Draw expanding particle explosion with fade effect."""
        progress = self.elapsed_time / self.duration
        alpha = int(255 * (1 - progress))

        for particle in self.particles:
            # Calculate particle position based on elapsed time
            distance = particle['speed'] * self.elapsed_time * 50
            px = self.x + math.cos(particle['angle']) * distance
            py = self.y + math.sin(particle['angle']) * distance

            # Convert to screen coordinates
            screen_pos = context.grid_to_screen(px, py)

            # Draw particle with fading effect
            radius = self.max_radius * progress
            color = (255, 128, 0, alpha)  # Orange with alpha
            draw.ellipse([
                screen_pos[0] - radius,
                screen_pos[1] - radius,
                screen_pos[0] + radius,
                screen_pos[1] + radius
            ], fill=color)
