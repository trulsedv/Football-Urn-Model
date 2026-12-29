"""Draw the histograms of the 27 cells, one figure for each quantity.

Reads what chapter4_game_state wrote to results/chapter4, and writes the figures to docs/book/figures. Saving a PNG
needs Chrome or Chromium on the computer:

    uv run python -m scripts.chapter4_game_state_figure
"""

from math import hypot
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.colors import sample_colorscale
from plotly.subplots import make_subplots


def main() -> None:
    """Draw the four figures."""
    keys = ["quantity", "strength", "home_team", "game_state"]
    histograms = pd.read_csv("results/chapter4/game_state_histograms.csv")
    cells = pd.read_csv("results/chapter4/game_state_cells.csv")
    means = cells[cells["statistic"] == "Mean"].set_index(keys)
    names = {
        "Shots per minute": ("shots-per-minute", "segments"),
        "Home share of shots": ("home-share", "segments"),
        "xG of a home shot": ("home-xg", "shots"),
        "xG of an away shot": ("away-xg", "shots"),
    }
    for quantity, (name, unit) in names.items():
        histogram = histograms[histograms["quantity"] == quantity]
        draw_figure(histogram, means.loc[quantity], unit, f"B2-{name}")


def draw_figure(histograms: pd.DataFrame, means: pd.DataFrame, unit: str, name: str) -> None:
    """Draw a row of panels for each group of matches, one panel for each game state, and save the figure.

    Parameters
    ----------
    histograms : pd.DataFrame
        One quantity's rows of game_state_histograms.csv.
    means : pd.DataFrame
        The quantity's means, by strength, home team and game state.
    unit : str
        What a histogram counts: "segments" or "shots".
    name : str
        The file's name in docs/book/figures, without .png.

    """
    groups = histograms[["strength", "home_team"]].drop_duplicates()
    game_states = ["Home team leads", "Level", "Away team leads"]
    figure = make_subplots(
        rows=len(groups),
        cols=3,
        column_titles=game_states,
        shared_xaxes=True,
        shared_yaxes=True,
        vertical_spacing=0.03,
        horizontal_spacing=0.05,
    )
    lowest, highest = means["value"].min(), means["value"].max()
    height = (means["value"] - lowest) / (highest - lowest)
    means = means.assign(color=sample_colorscale(["#ffffff", "#f7a878"], height))
    for row, (strength, home_team) in enumerate(groups.itertuples(index=False), start=1):
        in_group = histograms["strength"].eq(strength) & histograms["home_team"].eq(home_team)
        for col, game_state in enumerate(game_states, start=1):
            histogram = histograms[in_group & histograms["game_state"].eq(game_state)]
            mean = means.loc[strength, home_team, game_state]
            add_panel(figure, histogram, mean, unit, (row, col))
        figure.update_yaxes(title_text=f"<b>{strength}</b><br>{home_team}", row=row, col=1)
    add_arrows(figure, means)
    style(figure, histograms, unit)

    path = Path("docs/book/figures") / f"{name}.png"
    figure.write_image(path, width=1200, height=1700)
    print(f"Wrote {path}")


def add_panel(figure: go.Figure, histogram: pd.DataFrame, mean: pd.Series, unit: str, place: tuple[int, int]) -> None:
    """Draw one cell's histogram, with its mean as a line, in writing and as the background colour.

    Parameters
    ----------
    figure : go.Figure
        The figure to draw in.
    histogram : pd.DataFrame
        The cell's rows of the histogram.
    mean : pd.Series
        The cell's mean, standard error and background colour.
    unit : str
        What the histogram counts.
    place : tuple
        The panel's row and column.

    """
    row, col = place
    width = histogram["high"] - histogram["low"]
    bars = go.Bar(
        x=histogram["low"] + width / 2,
        y=histogram["share"],
        width=0.9 * width,
        marker_color="#257de0",
        showlegend=False,
    )
    figure.add_trace(bars, row=row, col=col)
    figure.add_shape(
        type="rect",
        xref="x domain",
        yref="y domain",
        x0=0,
        x1=1,
        y0=0,
        y1=1,
        fillcolor=mean["color"],
        line_width=0,
        layer="below",
        row=row,
        col=col,
    )
    figure.add_vline(x=mean["value"], line={"color": "#191919", "width": 2}, row=row, col=col)

    # The label goes on the side of the panel without the mean.
    middle = 0.5
    side, label_x = ("left", 0.02) if mean["value"] > middle else ("right", 0.98)
    figure.add_annotation(
        text=f"Mean {mean['value']:.3f} ± {mean['standard_error']:.3f}<br>{histogram['count'].sum():,} {unit}",
        x=label_x,
        y=0.95,
        xref="x domain",
        yref="y domain",
        xanchor=side,
        yanchor="top",
        align=side,
        showarrow=False,
        row=row,
        col=col,
    )


def add_arrows(figure: go.Figure, means: pd.DataFrame) -> None:
    """Draw an arrow between two neighbouring cells whose means differ, towards the higher mean.

    Two means differ if the gap between them is more than two standard errors of the gap. Cells above each other are
    only compared when the combined strength is the same. A line separates the levels of combined strength.

    Parameters
    ----------
    figure : go.Figure
        The figure with its panels.
    means : pd.DataFrame
        The quantity's means, by strength, home team and game state.

    """
    by_cell = means.reset_index().pivot_table(
        index=["strength", "home_team"],
        columns="game_state",
        values=["value", "standard_error"],
        sort=False,
    )
    game_states = ["Home team leads", "Level", "Away team leads"]
    values = by_cell["value"][game_states].to_numpy()
    errors = by_cell["standard_error"][game_states].to_numpy()

    beside = [((row, col), (row, col + 1)) for row in range(9) for col in range(2)]
    below = [((row, col), (row + 1, col)) for row in (0, 1, 3, 4, 6, 7) for col in range(3)]
    for first, second in beside + below:
        gap = values[second] - values[first]
        if gap > 2 * hypot(errors[first], errors[second]):
            draw_arrow(figure, first, second)
        if gap < -2 * hypot(errors[first], errors[second]):
            draw_arrow(figure, second, first)

    for row in (3, 6):
        lowest_above = figure.get_subplot(row, 1).yaxis.domain[0]
        highest_below = figure.get_subplot(row + 1, 1).yaxis.domain[1]
        y = (lowest_above + highest_below) / 2
        figure.add_shape(type="line", xref="paper", yref="paper", x0=-0.08, x1=1, y0=y, y1=y, line_color="#8c8c8c")


def draw_arrow(figure: go.Figure, start: tuple[int, int], end: tuple[int, int]) -> None:
    """Draw an arrow in the space between two neighbouring panels.

    Parameters
    ----------
    figure : go.Figure
        The figure to draw in.
    start : tuple
        The row and column, from 0, of the panel the arrow points from.
    end : tuple
        The row and column of the panel it points to.

    """
    panels = [figure.get_subplot(row + 1, col + 1) for row, col in (start, end)]
    middle_x = sum(sum(panel.xaxis.domain) for panel in panels) / 4
    middle_y = sum(sum(panel.yaxis.domain) for panel in panels) / 4
    right = 30 * (end[1] - start[1])
    down = 30 * (end[0] - start[0])
    figure.add_annotation(
        x=middle_x,
        y=middle_y,
        xref="paper",
        yref="paper",
        xshift=right / 2,
        yshift=-down / 2,
        ax=-right,
        ay=-down,
        text="",
        showarrow=True,
        arrowhead=2,
        arrowsize=1.2,
        arrowwidth=3,
        arrowcolor="#191919",
    )


def style(figure: go.Figure, histograms: pd.DataFrame, unit: str) -> None:
    """Set the axes and the fonts.

    Parameters
    ----------
    figure : go.Figure
        The finished panels.
    histograms : pd.DataFrame
        The figure's histograms.
    unit : str
        What the histograms count.

    """
    quantity = histograms["quantity"].iloc[0]
    highest = histograms["share"].max()
    figure.update_xaxes(range=[0, histograms["high"].max()], showgrid=False, zeroline=False, dtick=0.25)
    figure.update_yaxes(range=[0, 1.7 * highest], tickformat=".0%", nticks=4, gridcolor="#e8e8e8", zeroline=False)
    figure.update_xaxes(title_text=quantity, row=9)
    if quantity == "Shots per minute":
        figure.update_xaxes(tickvals=[0, 0.25, 0.5, 0.75, 1.025], ticktext=["0", "0.25", "0.5", "0.75", "1+"])
    title = (
        f"Share of the {unit}, by <b>combined strength</b> and home team. The line is the mean, ± one standard "
        "error.<br>A darker background is a higher mean. An arrow points to a mean that is higher by more than two "
        "standard errors"
    )
    figure.update_layout(
        template="plotly_white",
        font={"family": "Arial, sans-serif", "size": 14, "color": "#191919"},
        title={"text": title, "font_size": 16, "x": 0.01},
        margin={"l": 100, "r": 20, "t": 115, "b": 60},
    )


if __name__ == "__main__":
    main()
