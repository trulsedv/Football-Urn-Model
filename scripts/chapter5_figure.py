"""Draw the figures of chapter 5 and appendix B.5.

They show what an xG says (5.5), the tiny case (M2A), the season and its average (M2B) and the signals of skill (B.5).

Reads what the other chapter5 scripts wrote to results/chapter5, and writes the figures to docs/book/figures. Saving a
PNG needs Chrome or Chromium on the computer:

    uv run python -m scripts.chapter5_figure
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from football_urn_model.simulate import load_parameters


def main() -> None:
    """Draw the five figures."""
    draw_xg_evidence()
    draw_tiny_case()
    draw_season()
    draw_season_average()
    draw_signals()


def draw_xg_evidence() -> None:
    """Draw how much the xG of a shot says about the shooting team, by the rule of section 5.5 and without it."""
    evidence = pd.read_csv("results/chapter5/xg_evidence.csv")
    figure = go.Figure()
    lines = {
        "only_ordinary": ("If every shot were an ordinary chance", "#f47230"),
        "with_rule": ("The rule of this section", "#257de0"),
    }
    for column, (name, color) in lines.items():
        figure.add_scatter(x=evidence["xg"], y=evidence[column], mode="lines", line_color=color, name=name)
    figure.add_hline(y=1, line={"color": "#8a8a8a", "dash": "dot", "width": 1.5})
    figure.update_xaxes(title_text="xG of the shot", range=[0, 1])
    title = "Times more probable with<br>a good match urn than a bad one"
    figure.update_yaxes(title_text=title, type="log", tickvals=[0.5, 1, 2, 4, 8], range=[-0.31, 1])
    save(figure, "5-xg-evidence", height=480)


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
    """Draw every team's true skill, the red balls in its match urns and its estimate through the two seasons."""
    estimates = pd.read_csv("results/chapter5/season.csv")
    teams = estimates["team"].unique()
    figure = season_panels(teams)
    for number, team in enumerate(teams):
        place = (number // 4 + 1, number % 4 + 1)
        of_team = estimates[estimates["team"] == team]
        is_first = number == 0
        add_band(figure, of_team, "#d3e5f9", place, name="80% interval" if is_first else "")
        form = go.Scatter(
            x=of_team["matches"],
            y=of_team["urn_red"],
            mode="markers",
            marker={"color": "#1baf7a", "size": 5, "opacity": 0.3},
            name="Match urn, each match (right axis)",
            showlegend=is_first,
        )
        average_form = go.Scatter(
            x=of_team["matches"],
            y=of_team["urn_red"].rolling(5).mean(),
            mode="lines",
            line={"color": "#1baf7a", "width": 1.5},
            name="Match urn, average of five matches (right axis)",
            showlegend=is_first,
        )
        figure.add_traces([form, average_form], rows=place[0], cols=place[1], secondary_ys=[True, True])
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
    line_up_axes(figure)
    save(figure, "5-season", height=1600)


def draw_season_average() -> None:
    """Draw every team's true skill, average match urn and average estimate when the seasons are played many times."""
    estimates = pd.read_csv("results/chapter5/season_average.csv")
    teams = estimates["team"].unique()
    figure = season_panels(teams)
    for number, team in enumerate(teams):
        of_team = estimates[estimates["team"] == team]
        place = (number // 4 + 1, number % 4 + 1)
        average_urn = go.Scatter(
            x=of_team["matches"],
            y=of_team["average_urn_red"],
            mode="lines",
            line={"color": "#1baf7a", "width": 1.5},
            name="Average match urn (right axis)",
            showlegend=number == 0,
        )
        figure.add_trace(average_urn, *place, secondary_y=True)
        for column, color, name in (
            ("average_middle", "#257de0", "Average estimate"),
            ("true", "#f47230", "True skill"),
        ):
            line = go.Scatter(
                x=of_team["matches"],
                y=of_team[column],
                mode="lines",
                line={"color": color, "width": 2.5},
                name=name,
                showlegend=number == 0,
            )
            figure.add_trace(line, *place)
    line_up_axes(figure)
    save(figure, "5-season-average", height=1300)


def draw_signals() -> None:
    """Draw one team's true skill and estimate through ten seasons, with its points and expected points."""
    signals = pd.read_csv("results/chapter5/signals.csv")
    matches = signals["matches"]
    figure = make_subplots(specs=[[{"secondary_y": True}]])
    add_band(figure, signals, "#b9d4f5", (1, 1), name="Estimate, 80% interval")

    points = [
        ("points", "#404040", "Points"),
        ("shot_points", "#c2347a", "Expected points from shots and estimate"),
        ("urn_points", "#1baf7a", "Expected points from match urn"),
    ]
    for column, color, name in points:
        each = go.Scatter(x=matches, y=signals[column], mode="markers", showlegend=False)
        each.marker = {"color": color, "size": 6, "opacity": 0.2}
        average = go.Scatter(x=matches, y=signals[column].rolling(5).mean(), mode="lines", name=name)
        average.line = {"color": color, "width": 1.5}
        figure.add_traces([each, average], secondary_ys=[True, True])
    for column, color, width, name in (("middle", "#257de0", 4, "Estimate"), ("true", "#f47230", 5, "True skill")):
        line = go.Scatter(x=matches, y=signals[column], mode="lines", line={"color": color, "width": width}, name=name)
        figure.add_trace(line)

    for season in range(1, 10):
        figure.add_vline(x=38 * season, line={"color": "#8a8a8a", "dash": "dot", "width": 1})
    middle_of_season = [38 * season + 19 for season in range(10)]
    figure.update_xaxes(tickvals=middle_of_season, ticktext=list(range(1, 11)), range=[-2, 382])
    figure.update_xaxes(title_text="Season (dots: each match; thin lines: average of five matches)")

    # Equal heights mean equal skill: the points are those the red balls give against an average team.
    scale = pd.read_csv("results/chapter5/points_of_skill.csv")
    line = np.polynomial.Polynomial.fit(scale["points"], scale["red_balls"], deg=1)
    red_balls = [line(-0.12), line(3.12)]
    figure.update_yaxes(title_text="Red balls in the skill pool", range=red_balls, secondary_y=False)
    figure.update_yaxes(title_text="Points per match", range=[-0.12, 3.12], dtick=1, secondary_y=True)
    figure.update_yaxes(showgrid=False, secondary_y=True)
    figure.update_layout(legend_traceorder="reversed")
    save(figure, "B5-signals", height=850)


def season_panels(teams: np.ndarray) -> go.Figure:
    """Make one empty panel per team, with the matches of the two seasons along the x-axis.

    Parameters
    ----------
    teams : np.ndarray
        The names of the twenty teams.

    Returns
    -------
    go.Figure
        Five rows of four panels.

    """
    figure = make_subplots(
        rows=5,
        cols=4,
        subplot_titles=teams,
        specs=[[{"secondary_y": True}] * 4] * 5,
        shared_xaxes=True,
        shared_yaxes=True,
        vertical_spacing=0.035,
        horizontal_spacing=0.02,
    )
    between_seasons = {"color": "#8a8a8a", "dash": "dot", "width": 1.5}
    figure.add_vline(x=38, line=between_seasons, exclude_empty_subplots=False)
    figure.update_xaxes(tickvals=[0, 19, 38, 57, 76], range=[-1, 77])
    figure.update_xaxes(title_text="Matches played", row=5)
    figure.update_yaxes(title_text="Skill pool", secondary_y=False, col=1)
    return figure


def line_up_axes(figure: go.Figure) -> None:
    """Show the skill pool on the left axis and the match urn on the right, with equal shares of red at equal heights.

    Parameters
    ----------
    figure : go.Figure
        The panels from `season_panels`.

    """
    s = load_parameters("rough_fit")
    drawn = s["match_urn_size"] / s["skill_pool_size"]
    margin = 25
    lowest, highest = s["red_min"] - margin, s["red_max"] + margin
    figure.update_yaxes(range=[lowest, highest], secondary_y=False)
    figure.update_yaxes(range=[lowest * drawn, highest * drawn], dtick=20, secondary_y=True)
    figure.update_yaxes(showgrid=False, showticklabels=False, secondary_y=True)
    figure.update_yaxes(title_text="Match urn", showticklabels=True, secondary_y=True, col=4)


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
