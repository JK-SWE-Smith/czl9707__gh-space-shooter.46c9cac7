"""Column-by-column strategy: Ship moves week by week (left to right)."""

from typing import TYPE_CHECKING, Iterator

from ...constants import NUM_WEEKS
from .base_strategy import Action, BaseStrategy

if TYPE_CHECKING:
    from ..game_state import GameState


class ColumnStrategy(BaseStrategy):
    """
    Ship moves column by column (week by week) from left to right.

    For each week, the ship shoots at all enemies in that column until destroyed,
    reacting to the actual game state rather than planning ahead.
    """

    def generate_actions(self, game_state: 'GameState') ->Iterator[Action]:
        """
        Generate actions moving week by week, reacting to living enemies.

        The ship moves through each week (column), shooting at enemies
        until all enemies in that week are destroyed, then moves to the next week.
        Uses actual game state to determine which enemies are still alive.

        Args:
            game_state: The current game state with living enemies

        Yields:
            Action objects representing ship movements and shots
        """
        for week in range(NUM_WEEKS):
            # Get the current ship position
            current_column = game_state.ship_column
            
            # Move to the target week if not already there
            if current_column != week:
                yield Action.move_to(week)
            
            # Keep shooting at enemies in this week until all are destroyed
            while True:
                enemies = game_state.get_enemies_in_week(week)
                living_enemies = [e for e in enemies if e.is_alive]
                
                if not living_enemies:
                    # No more living enemies in this week, move to next
                    break
                
                # Shoot at each living enemy
                for enemy in living_enemies:
                    yield Action.shoot(enemy)
