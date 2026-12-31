"""Section 6.4: how uncertain a predicted result is when the teams' skill is not known exactly.

A made-up match is predicted twice, with the same mean skill but with wide and with narrow beliefs about the teams. Uses
the fitted parameters. Writes results/chapter6/result_distribution.csv, with the cells of the figure, and
result_summary.csv:

    uv run python -m scripts.result_distribution
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.colors import sample_colorscale
from plotly.subplots import make_subplots

from football_urn_model.inference import lookup_tables, summarise
from football_urn_model.prediction import result_table
from football_urn_model.simulate import load_parameters
from scripts.shared.book import save_figure, save_results, write_between_markers


def main() -> None:
    """Compute both distributions, and put the figure and what it shows into the book."""
    s = load_parameters("fitted")
    means = (615, 611)  # red balls of the home and the away team
    spreads = {"Wide beliefs about skill": 5, "Narrow beliefs about skill": 2}  # standard deviations in red balls
    cells_per_side = 20

    cells, summaries = [], []
    for name, spread in spreads.items():
        pairs = predict_pairs(means, spread, s)
        cells.append(fill_cells(pairs, cells_per_side).assign(beliefs=name))
        summaries.append({"beliefs": name, **summarise_results(pairs)})
    save_results(pd.concat(cells), "result_distribution", chapter=6)
    save_results(pd.DataFrame(summaries), "result_summary", chapter=6)

    draw_triangles(cells_per_side)
    write_between_markers([summary_sentence()], "docs/book/06-prediction.md", "distribution 6.4")


def predict_pairs(means: tuple[int, int], spread: float, s: dict[str, int]) -> pd.DataFrame:
    """Predict the result for every pair of skill pools.

    Parameters
    ----------
    means : tuple
        The mean of the belief about the home and the away team, in red balls.
    spread : float
        The standard deviation of both beliefs, in red balls.
    s : dict
        The model parameters.

    Returns
    -------
    pd.DataFrame
        One row per pair of skill pools: home_win, draw, away_win and the probability of the pair.

    """
    skills = np.arange(s["skill_pool_size"] + 1)
    distance = (skills - np.array(means)[:, np.newaxis]) / spread
    beliefs = np.exp(-(distance**2) / 2)
    beliefs /= beliefs.sum(axis=1, keepdims=True)

    tables = lookup_tables(s, beliefs)
    of_skills = tables.match_urns @ result_table(s, tables) @ tables.match_urns.T
    pairs = pd.DataFrame(of_skills.reshape(3, -1).T, columns=["home_win", "draw", "away_win"])
    pairs["probability"] = np.outer(*beliefs).ravel()
    unlikely = 1e-9  # the lookup tables leave out match urns that only such pairs could draw
    return pairs[pairs["probability"] > unlikely]


def fill_cells(pairs: pd.DataFrame, cells_per_side: int) -> pd.DataFrame:
    """Add up the probability of the pairs in each cell of the triangle.

    Parameters
    ----------
    pairs : pd.DataFrame
        The result of `predict_pairs`.
    cells_per_side : int
        Cells along each side of the triangle.

    Returns
    -------
    pd.DataFrame
        One row per cell with any pairs: home_win, draw and away_win, the steps along each side that the cell starts
        at, and its probability.

    """
    results = ["home_win", "draw", "away_win"]
    cells = np.floor(pairs[results] * cells_per_side).astype(int)
    cells["probability"] = pairs["probability"]
    return cells.groupby(results, as_index=False)["probability"].sum()


def summarise_results(pairs: pd.DataFrame) -> dict[str, float]:
    """Find the mean of each result probability, and the 80% interval of a home win.

    Parameters
    ----------
    pairs : pd.DataFrame
        The result of `predict_pairs`.

    Returns
    -------
    dict
        The three means, and the low and the high end of the interval.

    """
    results = ["home_win", "draw", "away_win"]
    means = pairs["probability"] @ pairs[results]
    ordered = pairs.sort_values("home_win")
    low, _, high = summarise(ordered[["probability"]].to_numpy().T)[0]
    ends = ordered["home_win"].iloc[[low, high]]
    return {**means, "home_win_low": ends.iloc[0], "home_win_high": ends.iloc[1]}


def draw_triangles(cells_per_side: int) -> None:
    """Draw the two distributions next to each other.

    Parameters
    ----------
    cells_per_side : int
        Cells along each side of the triangle.

    """
    cells = pd.read_csv("results/chapter6/result_distribution.csv")
    summaries = pd.read_csv("results/chapter6/result_summary.csv")
    titles = list(summaries["beliefs"])
    figure = make_subplots(cols=2, specs=[[{"type": "ternary"}] * 2], subplot_titles=titles, horizontal_spacing=0.14)
    figure.update_annotations(yshift=22)

    largest = cells["probability"].max()
    visible = cells[cells["probability"] > largest / 1000]
    for column, summary in enumerate(summaries.to_dict("records"), start=1):
        of_beliefs = visible[visible["beliefs"] == summary["beliefs"]]
        add_cells(figure, of_beliefs, cells_per_side, largest, column)
        mean = go.Scatterternary(
            a=[summary["draw"]],
            b=[summary["home_win"]],
            c=[summary["away_win"]],
            mode="markers",
            name="Mean, which is the prediction",
            showlegend=column == 1,
            marker={"size": 12, "color": "#e07b25", "line": {"color": "white", "width": 2}},
        )
        figure.add_trace(mean, row=1, col=column)

    axis = {"tickformat": ".0%", "tickvals": [0.2, 0.4, 0.6, 0.8], "gridcolor": "#e8e8e8", "linecolor": "#8a8a8a"}
    figure.update_ternaries(
        aaxis={"title": "Draw", **axis},
        baxis={"title": "Home win", **axis},
        caxis={"title": "Away win", **axis},
    )
    color_bar = {"title": "Probability<br>of the cell", "tickformat": ".0%", "len": 0.8, "x": 1.06}
    figure.update_layout(coloraxis={"colorscale": color_scale(), "cmin": 0, "cmax": largest, "colorbar": color_bar})
    save_figure(figure, "6-result-distribution", height=640)


def add_cells(figure: go.Figure, cells: pd.DataFrame, cells_per_side: int, largest: float, column: int) -> None:
    """Colour the cells of one triangle by their probability.

    Parameters
    ----------
    figure : go.Figure
        The figure to draw in.
    cells : pd.DataFrame
        The cells, from `fill_cells`.
    cells_per_side : int
        Cells along each side of the triangle.
    largest : float
        The probability with the darkest colour.
    column : int
        The panel.

    """
    starts = cells[["home_win", "draw", "away_win"]].to_numpy()
    colors = sample_colorscale(color_scale(), cells["probability"] / largest)
    for start, color in zip(starts, colors, strict=True):
        # Two kinds of cells fill the triangle: those that point up and, between them, those that point down.
        points_up = start.sum() == cells_per_side - 1
        corners = start + (np.eye(3) if points_up else 1 - np.eye(3))
        home_win, draw, away_win = corners.T / cells_per_side
        area = go.Scatterternary(
            a=draw,
            b=home_win,
            c=away_win,
            mode="lines",
            fill="toself",
            fillcolor=color,
            line={"color": color, "width": 0.5},
            showlegend=False,
        )
        figure.add_trace(area, row=1, col=column)

    # The areas have no colour bar of their own, so an invisible point brings it.
    point = go.Scatterternary(
        a=[1],
        b=[0],
        c=[0],
        mode="markers",
        marker={"color": [0], "coloraxis": "coloraxis", "opacity": 0},
        showlegend=False,
    )
    figure.add_trace(point, row=1, col=column)


def color_scale() -> list[str]:
    """List the colours from the least to the most probable cell.

    Returns
    -------
    list
        The colours.

    """
    return ["#e9f2fd", "#257de0", "#0b2f5c"]


def summary_sentence() -> str:
    """Say how uncertain the probability of a home win is.

    Returns
    -------
    str
        One sentence.

    """
    summaries = pd.read_csv("results/chapter6/result_summary.csv")
    low, high, mean = (
        [f"{value:.0%}" for value in summaries[column]] for column in ("home_win_low", "home_win_high", "home_win")
    )
    return (
        f"The middle 80% of the distribution goes from {low[0]} to {high[0]} for a home win in the left panel, and "
        f"from {low[1]} to {high[1]} in the right one. The mean is almost the same, {mean[0]} and {mean[1]}."
    )


if __name__ == "__main__":
    main()
