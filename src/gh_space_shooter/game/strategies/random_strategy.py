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

    def generate_actions(self, game_state: 'GameState') ->Iterator[Action]:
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
        ship_x = game_state.ship.position.x
    
        # Get columns that have living enemies
        columns_with_enemies = set()
        for enemy in game_state.enemies:
            columns_with_enemies.add(enemy.position.x)
    
        if not columns_with_enemies:
            # No enemies, yield no action or a default action
            return
    
        # Calculate distance from ship to each column
        distances = []
        for col in columns_with_enemies:
            dist = abs(col - ship_x)
            distances.append((col, dist))
    
        # Sort by distance and take the 8 closest
        distances.sort(key=lambda x: x[1])
        closest_columns = distances[:8]
    
        # Apply weights based on distance
        weighted_choices = []
        for col, dist in closest_columns:
            if dist == 0:
                weight = 3
            elif 1 <= dist <= 3:
                weight = 5
            else:  # dist >= 4
                weight = 1
        
            weighted_choices.extend([col] * weight)
    
        # Use weighted random selection
        if weighted_choices:
            target_column = random.choice(weighted_choices)
        
            # Generate action to move to target column and shoot
            # Move horizontally to the target column
            if target_column < ship_x:
                # Move left
                for x in range(ship_x, target_column, -1):
                    yield Action.move_to(x=x, y=game_state.ship.position.y)
            elif target_column > ship_x:
                # Move right
                for x in range(ship_x, target_column + 1):
                    if x != ship_x:  # Don't yield action for current position
                        yield Action.move_to(x=x, y=game_state.ship.position.y)
        
            # Shoot at the target column
            yield Action.shoot(x=target_column)
