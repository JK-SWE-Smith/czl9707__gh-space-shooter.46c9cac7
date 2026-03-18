"""Animator for generating GIF animations from game strategies."""

from io import BytesIO
from typing import Iterator

from PIL import Image

from ..github_client import ContributionData
from .game_state import GameState
from .renderer import Renderer
from .strategies.base_strategy import BaseStrategy
from .render_context import RenderContext


class Animator:
    """Generates animated GIFs from game strategies."""

    def __init__(self, contribution_data: ContributionData, strategy:
        BaseStrategy, fps: int, watermark: bool=False):
        """
        Initialize animator.

        Args:
            contribution_data: The GitHub contribution data
            strategy: The strategy to use for clearing enemies
            fps: Frames per second for the animation
            watermark: Whether to add watermark to the GIF
        """
        self.contribution_data = contribution_data
        self.strategy = strategy
        self.fps = fps
        self.watermark = watermark

    def generate_frames(self, max_frames: (int | None)=None) ->Iterator[Image
        .Image]:
        """
        Generate all animation frames.

        Returns:
            Iterator of PIL Images representing animation frames
        """
        game_state = GameState(self.contribution_data)
        renderer = Renderer(self.strategy, self.watermark)
        
        frame_count = 0
        for frame in self._generate_frames(game_state, renderer):
            yield frame
            frame_count += 1
            if max_frames is not None and frame_count >= max_frames:
                break

    def _generate_frames(self, game_state: GameState, renderer: Renderer
        ) ->Iterator[Image.Image]:
        """
        Generate all animation frames.

        Args:
            game_state: The game state
            renderer: The renderer

        Returns:
            List of PIL Images representing animation frames
        """
        while not game_state.is_complete():
            action = self.strategy.get_action(game_state)
            game_state.apply_action(action)
            yield renderer.render(game_state)
