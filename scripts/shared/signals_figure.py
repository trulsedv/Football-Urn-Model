"""The figure of one team's estimated skill, its points and its expected points, in appendices B.4 and B.8."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from scripts.shared.book import add_band


def signals_figure(
    signals: pd.DataFrame,
    points: list[tuple[str, str, str]],
    skill: list[tuple[str, str, int, str]],
) -> go.Figure:
    """Draw the skill on the left axis and the points on the right, with equal skill at equal heights.

    Parameters
    ----------
    signals : pd.DataFrame
        One row per match: matches, low, high, and a column for each line.
    points : list
        The column, colour and name of each kind of points. Dots show each match, and a line the average of five.
    skill : list
        The column, colour, width and name of each line for the skill.

    Returns
    -------
    go.Figure
        The figure, without a text on the x-axis.

    """
    matches = signals["matches"]
    figure = make_subplots(specs=[[{"secondary_y": True}]])
    add_band(figure, signals, "#b9d4f5", (1, 1), name="Estimate, 80% interval")
    for column, color, name in points:
        each = go.Scatter(x=matches, y=signals[column], mode="markers", showlegend=False)
        each.marker = {"color": color, "size": 6, "opacity": 0.2}
        average = go.Scatter(x=matches, y=signals[column].rolling(5).mean(), mode="lines", name=name)
        average.line = {"color": color, "width": 1.5}
        figure.add_traces([each, average], secondary_ys=[True, True])
    for column, color, width, name in skill:
        line = go.Scatter(x=matches, y=signals[column], mode="lines", line={"color": color, "width": width}, name=name)
        figure.add_trace(line)

    # Equal heights mean equal skill: the points are those the red balls give against an average team.
    scale = pd.read_csv("results/chapter5/points_of_skill.csv")
    line = np.polynomial.Polynomial.fit(scale["points"], scale["red_balls"], deg=1)
    red_balls = [line(-0.12), line(3.12)]
    figure.update_yaxes(title_text="Red balls in the skill pool", range=red_balls, secondary_y=False)
    figure.update_yaxes(title_text="Points per match", range=[-0.12, 3.12], dtick=1, secondary_y=True)
    figure.update_yaxes(showgrid=False, secondary_y=True)
    figure.update_layout(legend_traceorder="reversed")
    return figure
