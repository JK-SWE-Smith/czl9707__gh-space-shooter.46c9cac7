"""Console output formatting and display functions."""

from rich.console import Console
from rich.text import Text

from .github_client import ContributionData

console = Console()


class ContributionConsolePrinter:
    """Prints GitHub contribution data to the console with formatting.

    Displays contribution statistics and renders a GitHub-style contribution
    graph using colored blocks via the Rich library.
    """

    def display_stats(self, data: ContributionData) ->None:
        """Display contribution statistics in a one-liner."""
        console.print(f"Total contributions: {data.total_contributions}")

    def display_contribution_graph(self, data: ContributionData) ->None:
        """Display a GitHub-style contribution graph."""
        for week in data.contributions:
            for day in week:
                self._print_block(day)
            console.print()
    COLOR_MAP = {(0): '', (1): 'on rgb(0,109,50)', (2): 'on rgb(38,166,65)',
        (3): 'on rgb(57,211,83)', (4): 'on rgb(87,242,135)'}

    def _print_block(self, level: int) ->None:
        """Print a colored block based on contribution level."""
        color = self.COLOR_MAP.get(level, 'on rgb(240,240,240)')
        if color:
            console.print(Text('  ', style=color), end='')
        else:
            console.print(Text('  ', style='on rgb(240,240,240)'), end='')
