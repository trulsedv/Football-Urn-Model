"""Appendix B.7: the xG of real shots against the fitted model, as histograms in the 27 cells by game state.

Uses the fitted model's average xG in every cell, from scripts.premier_league. Writes results/chapter8/xg_cells.csv:

    uv run python -m scripts.xg_histograms
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from football_urn_model.mechanics import xg_probabilities
from football_urn_model.simulate import load_parameters
from scripts.shared.book import save_figure, save_results
from scripts.shared.nine_groups import example_matchups, load_matches


def main() -> None:
    """Find how the shots are spread over the xG in every cell, and draw home and away shots."""
    _, shots = load_matches()
    real = real_shares(shots[~shots["is_own_goal"]])
    save_results(real.merge(model_shares(), on=[*cell_columns(), "low"]), "xg_cells", chapter=8)
    draw_histograms("xG of a home shot", "B7-home-xg")
    draw_histograms("xG of an away shot", "B7-away-xg")


def cell_columns() -> list[str]:
    """List the columns that say which cell a row belongs to.

    Returns
    -------
    list
        The names.

    """
    return ["quantity", "strength", "home_team", "game_state"]


def real_shares(shots: pd.DataFrame) -> pd.DataFrame:
    """Compute the share of the real shots in each twentieth of the xG scale.

    Parameters
    ----------
    shots : pd.DataFrame
        The shots of `load_matches`, without own goals.

    Returns
    -------
    pd.DataFrame
        One row per cell and range of xG: low, its lowest xG in hundredths, premier_league, the share, and shots, the
        number of shots in the cell.

    """
    states = {1: "Home team leads", 0: "Level", -1: "Away team leads"}
    cells = pd.DataFrame(
        {
            "quantity": np.where(shots["is_home"], "xG of a home shot", "xG of an away shot"),
            "strength": shots["strength"].astype(str),
            "home_team": shots["home_team_is"].astype(str),
            "game_state": np.sign(shots["lead"]).map(states),
        },
    )
    hundredths = (100 * shots["xg"]).round().astype(int)
    cells["low"] = pd.Categorical(hundredths // 5 * 5, categories=range(0, 100, 5))
    cells["count"] = 1
    counts = cells.groupby([*cell_columns(), "low"], observed=False)["count"].sum().reset_index()
    counts["shots"] = counts.groupby(cell_columns())["count"].transform("sum")
    counts["premier_league"] = counts["count"] / counts["shots"]
    return counts.drop(columns="count").astype({"low": int})


def model_shares() -> pd.DataFrame:
    """Compute the share of the fitted model's shots in each twentieth of the xG scale.

    A cell's average xG lies between those of an ordinary and a big chance, and shows how many shots are big chances.
    That share decides the whole distribution (section 4.7).

    Returns
    -------
    pd.DataFrame
        One row per cell and range of xG: low and fitted, the share.

    """
    s = load_parameters("fitted")
    size = s["shot_urn_size"]
    kinds = xg_probabilities(s)
    mean_ordinary, mean_big = kinds @ np.arange(1, size) / size
    in_ranges = np.add.reduceat(np.pad(kinds, ((0, 0), (1, 0))), np.arange(0, size, 5), axis=1)

    cells = pd.read_csv("results/chapter8/model_cells.csv")
    cells = cells[cells["model"].eq("fitted") & cells["quantity"].str.startswith("xG")]
    big = (cells["value"].to_numpy() - mean_ordinary) / (mean_big - mean_ordinary)
    shares = np.outer(1 - big, in_ranges[0]) + np.outer(big, in_ranges[1])
    lowest = list(range(0, size, 5))
    table = cells[cell_columns()].reset_index(drop=True)
    table[lowest] = shares
    return table.melt(id_vars=cell_columns(), var_name="low", value_name="fitted").astype({"low": int})


def draw_histograms(quantity: str, name: str) -> None:
    """Draw one histogram for each cell, with a row for each group of matches and a column for each game state.

    Parameters
    ----------
    quantity : str
        The quantity.
    name : str
        The figure's file name.

    """
    cells = pd.read_csv("results/chapter8/xg_cells.csv")
    cells = cells[cells["quantity"].eq(quantity)]
    states = ["Home team leads", "Level", "Away team leads"]
    rows = [f"<b>{strength}</b><br>{home_team}" for strength, home_team in example_matchups()]
    figure = make_subplots(
        rows=9,
        cols=3,
        shared_xaxes=True,
        shared_yaxes=True,
        column_titles=states,
        row_titles=rows,
        horizontal_spacing=0.02,
        vertical_spacing=0.012,
    )
    for row, (strength, home_team) in enumerate(example_matchups(), start=1):
        for col, state in enumerate(states, start=1):
            in_cell = cells["strength"].eq(strength) & cells["home_team"].eq(home_team) & cells["game_state"].eq(state)
            cell = cells[in_cell]
            middle = cell["low"] / 100 + 0.025
            is_first = row == col == 1
            real = go.Bar(
                x=middle,
                y=cell["premier_league"],
                marker_color="#257de0",
                name="Premier League",
                showlegend=is_first,
            )
            fitted = go.Scatter(
                x=middle,
                y=cell["fitted"],
                mode="lines+markers",
                line={"color": "#f47230", "width": 2},
                marker={"symbol": "diamond", "size": 6},
                name="Fitted model",
                showlegend=is_first,
            )
            figure.add_traces([real, fitted], rows=row, cols=col)
            figure.add_annotation(
                text=f"{cell['shots'].iloc[0]:,} shots",
                x=0.98,
                y=0.95,
                xref="x domain",
                yref="y domain",
                showarrow=False,
                row=row,
                col=col,
            )
    figure.update_layout(bargap=0.1)
    figure.update_xaxes(range=[0, 1])
    figure.update_xaxes(title_text=quantity, row=9)
    figure.update_yaxes(type="log", range=[-3, 0], tickvals=[0.001, 0.01, 0.1, 1], tickformat=".1~%")
    save_figure(figure, name, height=1700)


if __name__ == "__main__":
    main()
