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

    def generate_actions(self, game_state: 'GameState') ->Iterator[Action]:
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
        # Process each day (row) from Sunday (0) to Saturday (6)
        for day in range(NUM_DAYS):
            # Get all enemies in this row/day
            enemies_in_row = game_state.get_enemies_in_row(day)
        
            # Sort enemies by column position for consistent processing
            enemies_in_row.sort(key=lambda e: e.column)
        
            # Process each enemy in this row
            for enemy in enemies_in_row:
                # Move ship to enemy's column position
                # First, get current ship position
                current_col = game_state.ship.column
                target_col = enemy.column
            
                # Move horizontally to reach the enemy's column
                if current_col < target_col:
                    for col in range(current_col, target_col):
                        yield self.action_factory.create_move_action(col + 1)
                elif current_col > target_col:
                    for col in range(current_col, target_col, -1):
                        yield self.action_factory.create_move_action(col - 1)
            
                # Shoot the enemy
                yield self.action_factory.create_shoot_action()
