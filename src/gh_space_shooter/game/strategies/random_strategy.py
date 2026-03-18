"""Random strategy: Pick random columns and shoot from bottom up."""

import random
from typing import TYPE_CHECKING, Iterator

from .base_strategy import Action, BaseStrategy

if TYPE_CHECKING:
    from ..game_state import GameState


class RandomStrategy(BaseStrategy):
    """
    Ship uses weighted random selection to pick columns based on distance.

    Takes the 8 closest columns and applies distance-based weights for selection,
    creating a balanced mix of efficiency and unpredictability.
    """

    def generate_actions(self, game_state: 'GameState') -> Iterator[Action]:
        """
        Generate actions using weighted random selection based on distance.

        Sorts columns by distance, takes the 8 closest, and applies weights:
        - Distance 0 (same position): weight 3
        - Distance 1-3: weight 5 (highest priority)
        - Distance 4+: weight 1 (lowest priority)

        Args:
            game_state: The current game state with living enemies

        Yields:
            Action objects representing ship movements and shots
        """
        # Get the ship's current position
        ship_x = game_state.ship_position
        
        # Get all unique columns that have living enemies
        columns_with_enemies = set()
        for enemy in game_state.living_enemies:
            columns_with_enemies.add(enemy.column)
        
        if not columns_with_enemies:
            return
        
        # Calculate distance from ship to each column
        column_distances = []
        for col in columns_with_enemies:
            dist = abs(col - ship_x)
            column_distances.append((col, dist))
        
        # Sort by distance and take the 8 closest
        column_distances.sort(key=lambda x: x[1])
        closest_columns = column_distances[:8]
        
        # Assign weights based on distance
        weights = []
        for col, dist in closest_columns:
            if dist == 0:
                weights.append(3)  # Same position
            elif 1 <= dist <= 3:
                weights.append(5)  # Highest priority
            else:  # dist >= 4
                weights.append(1)  # Lowest priority
        
        # Use weighted random selection to pick a column
        columns = [col for col, _ in closest_columns]
        selected_column = random.choices(columns, weights=weights)[0]
        
        # Generate action to move to the selected column and shoot
        yield self.create_action(move_x=selected_column - ship_x, shoot=True)
