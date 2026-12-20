"""Draw chapter 5's figures: the tiny case (M2A) and the season (M2B).

Reads what the other chapter5 scripts wrote to results/chapter5, and writes the figures to docs/book/figures. Saving a
PNG needs Chrome or Chromium on the computer:

    uv run python -m scripts.chapter5_figure
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def main() -> None:
    """Draw the two figures."""
    draw_tiny_case()
    draw_season()


def draw_tiny_case() -> None:
    """Draw the two teams' estimates after each match, in one series and on average."""
    estimates = pd.read_csv("results/chapter5/tiny_case.csv")
    titles = ["One series of matches", "Average of 1,000 series"]
    figure = make_subplots(cols=2, subplot_titles=titles, shared_yaxes=True, horizontal_spacing=0.04)
    for team, fill in (("Strong team", "#d3e5f9"), ("Weak team", "#fde3d5")):
        add_band(figure, estimates[estimates["team"] == team], fill, (1, 1), name=f"{team}, 80% interval")
    for team, color in (("Strong team", "#257de0"), ("Weak team", "#f47230")):
        of_team = estimates[estimates["team"] == team]
        matches = of_team["matches"]
        for col, column in ((1, "middle"), (2, "average_middle")):
            estimate = go.Scatter(
                x=matches,
                y=of_team[column],
                mode="lines+markers",
                line_color=color,
                name=f"{team}, estimate",
                showlegend=col == 1,
            )
            truth = go.Scatter(
                x=matches,
                y=of_team["true"],
                mode="lines",
                line={"color": color, "dash": "dash"},
                name=f"{team}, true skill",
                showlegend=col == 1,
            )
            figure.add_traces([estimate, truth], rows=1, cols=col)
    figure.update_xaxes(title_text="Matches played", dtick=2)
    figure.update_yaxes(title_text="Red balls in the skill pool", col=1)
    save(figure, "5-tiny-case", height=560)


def draw_season() -> None:
    """Draw every team's true skill and its estimate through the two seasons."""
    estimates = pd.read_csv("results/chapter5/season.csv")
    teams = estimates["team"].unique()
    figure = make_subplots(
        rows=5,
        cols=4,
        subplot_titles=teams,
        shared_xaxes=True,
        shared_yaxes=True,
        vertical_spacing=0.035,
        horizontal_spacing=0.02,
    )
    for number, team in enumerate(teams):
        place = (number // 4 + 1, number % 4 + 1)
        of_team = estimates[estimates["team"] == team]
        is_first = number == 0
        add_band(figure, of_team, "#d3e5f9", place, name="80% interval" if is_first else "")
        for column, color, name in (("middle", "#257de0", "Estimate"), ("true", "#f47230", "True skill")):
            line = go.Scatter(
                x=of_team["matches"],
                y=of_team[column],
                mode="lines",
                line={"color": color, "width": 2.5},
                name=name,
                showlegend=is_first,
            )
            figure.add_trace(line, *place)
    figure.add_vline(x=38, line={"color": "#8a8a8a", "dash": "dot", "width": 1.5})  # between the seasons
    figure.update_xaxes(tickvals=[0, 19, 38, 57, 76])
    figure.update_xaxes(title_text="Matches played", row=5)
    figure.update_yaxes(matches="y")
    figure.update_yaxes(title_text="Red balls", col=1)
    save(figure, "5-season", height=1300)


def add_band(figure: go.Figure, estimates: pd.DataFrame, color: str, place: tuple[int, int], name: str) -> None:
    """Fill the area between the low and the high end of the 80% interval.

    Parameters
    ----------
    figure : go.Figure
        The figure to draw in.
    estimates : pd.DataFrame
        One team's estimates, in the order of the matches.
    color : str
        The colour of the area.
    place : tuple
        The panel's row and column.
    name : str
        The name in the legend. An empty name is left out of it.

    """
    backwards = estimates[::-1]
    band = go.Scatter(
        x=pd.concat([estimates["matches"], backwards["matches"]]),
        y=pd.concat([estimates["high"], backwards["low"]]),
        fill="toself",
        fillcolor=color,
        opacity=0.7,
        line_width=0,
        mode="lines",
        name=name,
        showlegend=bool(name),
    )
    figure.add_trace(band, *place)


def save(figure: go.Figure, name: str, height: int) -> None:
    """Set the style and save the figure.

    Parameters
    ----------
    figure : go.Figure
        The finished panels.
    name : str
        The file's name in docs/book/figures, without .png.
    height : int
        The height in pixels.

    """
    figure.update_xaxes(showgrid=False, zeroline=False)
    figure.update_yaxes(gridcolor="#e8e8e8", zeroline=False)
    figure.update_layout(
        template="plotly_white",
        font={"family": "Arial, sans-serif", "size": 14, "color": "#191919"},
        legend={"orientation": "h", "x": 0, "y": 1 + 60 / height, "yanchor": "bottom", "font_size": 15},
        margin={"l": 80, "r": 20, "t": 130, "b": 70},
    )
    path = Path("docs/book/figures") / f"{name}.png"
    figure.write_image(path, width=1300, height=height)
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
