"""Draw the figures of section 4.8 (formulas against simulation) and appendix B.1 (rough fit against Premier League).

Reads what the chapter4 scripts wrote to results/chapter4, and writes the figures to docs/book/figures. Saving a PNG
needs Chrome or Chromium on the computer:

    uv run python -m scripts.chapter4_figure
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from scripts.chapter4_table import quantity_titles, read_columns


def main() -> None:
    """Draw the two figures."""
    columns = read_columns()
    simulation = {"simulation": "Simulated matches, with two standard errors to each side", "formulas": "Formula"}
    premier_league = {
        "premier_league": "Premier League, with two standard errors to each side",
        "rough_fit": "Rough fit",
    }
    draw_figure(columns, simulation, "4-formulas-and-simulation")
    draw_figure(columns, premier_league, "B1-rough-fit")


def draw_figure(columns: pd.DataFrame, sources: dict[str, str], name: str) -> None:
    """Draw one panel for each quantity and statistic, and save the figure.

    Parameters
    ----------
    columns : pd.DataFrame
        The result of `read_columns`.
    sources : dict
        The two columns to compare, each with its name in the legend. The first is drawn with its standard errors.
    name : str
        The file's name in docs/book/figures, without .png.

    """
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
            add_panel(figure, panel, sources, (row, col))
        figure.update_yaxes(title_text=title, row=row, col=1)
    style(figure)

    path = Path("docs/book/figures") / f"{name}.png"
    path.parent.mkdir(exist_ok=True)
    figure.write_image(path, width=1500, height=1500)
    print(f"Wrote {path}")


def add_panel(figure: go.Figure, panel: pd.DataFrame, sources: dict[str, str], place: tuple[int, int]) -> None:
    """Draw both values of one statistic for every matchup, with a gap between the levels of combined strength.

    Parameters
    ----------
    figure : go.Figure
        The figure to draw in.
    panel : pd.DataFrame
        The nine matchups' values of the statistic, in order.
    sources : dict
        The two columns to compare, each with its name in the legend.
    place : tuple
        The panel's row and column.

    """
    row, col = place
    positions = [0, 1, 2, 4, 5, 6, 8, 9, 10]
    (measured, measured_name), (model, model_name) = sources.items()
    measured_dots = go.Scatter(
        x=[position - 0.14 for position in positions],
        y=panel[measured],
        error_y={"array": 2 * panel[f"{measured}_error"], "thickness": 1.5, "width": 0},
        mode="markers",
        marker={"color": "#257de0", "size": 10},
        name=measured_name,
        showlegend=place == (1, 1),
    )
    model_dots = go.Scatter(
        x=[position + 0.14 for position in positions],
        y=panel[model],
        mode="markers",
        marker={"color": "#f47230", "size": 10, "symbol": "diamond"},
        name=model_name,
        showlegend=place == (1, 1),
    )
    figure.add_trace(measured_dots, row=row, col=col)
    figure.add_trace(model_dots, row=row, col=col)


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
