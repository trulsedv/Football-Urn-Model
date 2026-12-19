"""Draw the figure of appendix B.1: the rough fit against the Premier League for the nine groups of matches.

Reads what the chapter4 scripts wrote to results/chapter4, and writes docs/book/figures/B1-rough-fit.png. Saving a PNG
needs Chrome or Chromium on the computer:

    uv run python -m scripts.chapter4_figure
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from scripts.chapter4_table import quantity_titles, read_columns


def main() -> None:
    """Draw one panel for each quantity and statistic, and save the figure."""
    columns = read_columns()
    statistics = ["Mean", "Standard deviation", "Skewness"]
    titles = quantity_titles()
    figure = make_subplots(
        rows=len(titles),
        cols=len(statistics),
        column_titles=statistics,
        shared_xaxes=True,
        vertical_spacing=0.025,
        horizontal_spacing=0.05,
    )
    for row, (quantity, title) in enumerate(titles.items(), start=1):
        for col, statistic in enumerate(statistics, start=1):
            panel = columns[columns["quantity"].eq(quantity) & columns["statistic"].eq(statistic)]
            add_panel(figure, panel, row, col)
        figure.update_yaxes(title_text=title, row=row, col=1)
    style(figure)

    path = Path("docs/book/figures/B1-rough-fit.png")
    path.parent.mkdir(exist_ok=True)
    figure.write_image(path, width=1500, height=1500)
    print(f"Wrote {path}")


def add_panel(figure: go.Figure, panel: pd.DataFrame, row: int, col: int) -> None:
    """Draw the real and the fitted values of one statistic, with a gap between the levels of combined strength.

    Parameters
    ----------
    figure : go.Figure
        The figure to draw in.
    panel : pd.DataFrame
        The nine matchups' values of the statistic, in order.
    row : int
        The panel's row.
    col : int
        The panel's column.

    """
    positions = [0, 1, 2, 4, 5, 6, 8, 9, 10]
    is_first = row == 1 and col == 1
    real = go.Scatter(
        x=[position - 0.14 for position in positions],
        y=panel["premier_league"],
        error_y={"array": 2 * panel["premier_league_error"], "thickness": 1.5, "width": 0},
        mode="markers",
        marker={"color": "#257de0", "size": 10},
        name="Premier League, with two standard errors to each side",
        showlegend=is_first,
    )
    fit = go.Scatter(
        x=[position + 0.14 for position in positions],
        y=panel["rough_fit"],
        mode="markers",
        marker={"color": "#f47230", "size": 10, "symbol": "diamond"},
        name="Rough fit",
        showlegend=is_first,
    )
    figure.add_trace(real, row=row, col=col)
    figure.add_trace(fit, row=row, col=col)


def style(figure: go.Figure) -> None:
    """Set the axes, the legend and the fonts.

    Parameters
    ----------
    figure : go.Figure
        The finished panels.

    """
    home_teams = ["Weaker", "Equal", "Stronger"]
    labels = [*home_teams, *home_teams, *home_teams]
    labels[1] = "Equal<br><b>Low</b>"
    labels[4] = "Equal<br><b>Middle</b>"
    labels[7] = "Equal<br><b>High</b>"
    figure.update_xaxes(
        tickvals=[0, 1, 2, 4, 5, 6, 8, 9, 10],
        ticktext=labels,
        tickangle=0,
        tickfont_size=11,
        range=[-0.7, 10.7],
        showgrid=False,
        zeroline=False,
    )
    figure.update_xaxes(title_text="Home team, and <b>combined strength</b>", row=6)
    figure.update_yaxes(gridcolor="#e8e8e8", zeroline=False, title_standoff=8)
    figure.update_layout(
        template="plotly_white",
        font={"family": "Arial, sans-serif", "size": 14, "color": "#191919"},
        legend={"orientation": "h", "x": 0, "y": 1.06, "font_size": 15},
        margin={"l": 80, "r": 20, "t": 100, "b": 80},
    )


if __name__ == "__main__":
    main()
