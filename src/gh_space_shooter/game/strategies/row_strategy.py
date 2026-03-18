"""Row-by-row strategy: Process enemies row by row (day by day)."""

from typing import TYPE_CHECKING, Iterator

from ...constants import NUM_DAYS
from .base_strategy import Action, BaseStrategy

if TYPE_CHECKING:
    from ..game_state import GameState


class RowStrategy(BaseStrategy):
    """
    Ship processes enemies row by row (day by day) from top to bottom.

    For each row (day), the ship moves to each enemy position in that row
    and shoots until all enemies in the row are destroyed.
    """

    def generate_actions(self, game_state: 'GameState') -> Iterator[Action]:
        """
        Generate actions processing enemies row by row.

        The ship processes each day (row) from Sunday (0) to Saturday (6),
        moving horizontally to shoot at all enemies in that row before
        proceeding to the next row.

        Args:
            game_state: The current game state with living enemies

        Yields:
            Action objects representing ship movements and shots
        """
        # For each day (row) from Sunday (0) to Saturday (NUM_DAYS-1)
        for day in range(NUM_DAYS):
            # Get all enemies in this row
            enemies = game_state.get_enemies_in_row(day)
            
            # Process each enemy in this row
            for enemy in enemies:
                if not enemy.is_alive:
                    continue
                
                # Move to enemy's position
                yield Action.move(enemy.position.x, enemy.position.y)
                
                # Shoot until enemy is destroyed
                while enemy.is_alive:
                    yield Action.shoot(enemy)
