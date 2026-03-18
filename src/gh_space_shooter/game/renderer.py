"""Renderer for drawing game frames using Pillow."""

from PIL import Image, ImageDraw, ImageFont

from ..constants import NUM_WEEKS, SHIP_POSITION_Y
from .game_state import GameState
from .render_context import RenderContext

WATERMARK_TEXT = "by czl9707/gh-space-shooter"


class Renderer:
    """Renders game state as PIL Images."""

    def __init__(self, game_state: GameState, render_context: RenderContext,
        watermark: bool=False):
        """
        Initialize renderer.

        Args:
            game_state: The game state to render
            render_context: Rendering configuration and theming
            watermark: Whether to add watermark to frames
        """
        self.game_state = game_state
        self.render_context = render_context
        self.watermark = watermark

    def render_frame(self) -> Image.Image:
        """
        Render the current game state as an image.

        Returns:
            PIL Image of the current frame
        """
        # Get dimensions from render context
        width = self.render_context.width
        height = self.render_context.height
        
        # Create image with background color
        image = Image.new('RGB', (width, height), self.render_context.background_color)
        draw = ImageDraw.Draw(image)
        
        # Draw game elements based on game state
        # Draw player ship
        player = self.game_state.player
        if player and player.alive:
            player_color = self.render_context.player_color
            draw.rectangle(
                [player.x - player.width // 2, 
                 player.y - player.height // 2,
                 player.x + player.width // 2, 
                 player.y + player.height // 2],
                fill=player_color
            )
        
        # Draw enemies
        for enemy in self.game_state.enemies:
            enemy_color = self.render_context.enemy_color
            draw.rectangle(
                [enemy.x - enemy.width // 2, 
                 enemy.y - enemy.height // 2,
                 enemy.x + enemy.width // 2, 
                 enemy.y + enemy.height // 2],
                fill=enemy_color
            )
        
        # Draw bullets
        for bullet in self.game_state.bullets:
            bullet_color = self.render_context.bullet_color
            draw.rectangle(
                [bullet.x - bullet.width // 2, 
                 bullet.y - bullet.height // 2,
                 bullet.x + bullet.width // 2, 
                 bullet.y + bullet.height // 2],
                fill=bullet_color
            )
        
        # Add watermark if enabled
        if self.watermark:
            self._draw_watermark(draw)
        
        return image

    def _draw_watermark(self, draw: ImageDraw.ImageDraw) -> None:
        """Draw watermark text in the bottom-right corner."""
        # Get image dimensions
        width, height = self.render_context.width, self.render_context.height
        
        # Try to load a font, fall back to default if not available
        try:
            font = ImageFont.truetype("arial.ttf", 16)
        except IOError:
            font = ImageFont.load_default()
        
        # Get text size
        bbox = draw.textbbox((0, 0), WATERMARK_TEXT, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Position in bottom-right corner with padding
        padding = 10
        x = width - text_width - padding
        y = height - text_height - padding
        
        # Draw text
        draw.text((x, y), WATERMARK_TEXT, fill=self.render_context.watermark_color, font=font)
