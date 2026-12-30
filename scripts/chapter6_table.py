"""Write chapter 6's table into the book, and draw its figure.

Computes no model values itself: it only reads what chapter6_matchups and chapter5_league wrote to results/chapter6.
Saving the figure needs Chrome or Chromium on the computer:

    uv run python -m scripts.chapter6_table
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from scripts.book import markdown_table, save_figure, write_between_markers


def main() -> None:
    """Write the table and the figure."""
    matchups = pd.read_csv("results/chapter6/matchups.csv")
    chapter = "docs/book/06-prediction.md"
    write_between_markers([matchup_table(matchups)], chapter, "table 6.5")
    write_between_markers([score_sentence()], chapter, "score 6.6")
    write_between_markers([favourite_sentence()], chapter, "favourites 6.6")
    draw_calibration()


def matchup_table(matchups: pd.DataFrame) -> str:
    """Lay out the formulas next to the simulated matches.

    Parameters
    ----------
    matchups : pd.DataFrame
        The results of chapter6_matchups.

    Returns
    -------
    str
        The table as Markdown, and a sentence on how well the two agree.

    """
    names = matchups["matchup"].unique()
    rows = []
    for quantity in matchups["quantity"].unique():
        places = 2 if quantity.startswith("Shots") else 4
        of_quantity = matchups[matchups["quantity"].eq(quantity)].set_index("matchup")
        pairs = of_quantity.loc[names, ["formula", "simulation"]].to_numpy()
        rows.append([quantity, *(f"{value:.{places}f}" for value in pairs.ravel())])
    header = ["Quantity", *(f"{name}, {source}" for name in names for source in ("formula", "simulated"))]
    gaps = (matchups["simulation"] - matchups["formula"]).abs() / matchups["standard_error"]
    sentence = (
        f"The formula lies within two standard errors of the simulation for {gaps.lt(2).sum()} of the {len(gaps)} "
        f"values, and the largest gap is {gaps.max():.1f} standard errors."
    )
    return f"{markdown_table('Predictions from known skill, and simulated matches', header, rows)}\n\n{sentence}"


def score_sentence() -> str:
    """Say how much worse the predictions are than if the true skills were known.

    Returns
    -------
    str
        One paragraph.

    """
    scores = pd.read_csv("results/chapter6/calibration_scores.csv")
    scores = scores[scores["skill"].eq("As assumed")].set_index("source")["mean"]
    estimated, true = np.exp(scores["Estimated skill"]), np.exp(scores["True skill"])
    return (
        "The predictions are also nearly as sharp as they can be. The probability given to what really happened is "
        f"{estimated:.1%} on average, against {true:.1%} if the true skills had been known. These are geometric means, "
        "which fit probabilities because they punish a prediction that was almost sure and wrong."
    )


def favourite_sentence() -> str:
    """Say how often the most probable results happened.

    Returns
    -------
    str
        Two sentences.

    """
    bins = pd.read_csv("results/chapter6/calibration.csv")
    lowest = 14  # the bins hold 5 percentage points each, so this one starts at 70%
    probable = bins[bins["bin"].ge(lowest)]
    sums = probable[["predicted", "happened"]].mul(probable["matches"], axis=0).assign(matches=probable["matches"])
    totals = sums.groupby(probable["skill"]).sum()
    predicted, happened = totals["predicted"] / totals["matches"], totals["happened"] / totals["matches"]
    assumed, curves = "As assumed", "Curves"
    return (
        f"Results that were predicted with a probability of 70% or more happened in {happened[assumed]:.1%} of the "
        f"cases when skill changed as the inference assumes, and the average prediction was {predicted[assumed]:.1%}. "
        f"When skill followed the curves, they happened in {happened[curves]:.1%}, and the average prediction was "
        f"{predicted[curves]:.1%}."
    )


def draw_calibration() -> None:
    """Draw how often each result happened against how probable it was predicted, with a panel for each result."""
    bins = pd.read_csv("results/chapter6/calibration.csv")
    bins = bins[bins["skill"].eq("As assumed")]
    outcomes = ["Home win", "Draw", "Away win"]
    figure = make_subplots(cols=3, subplot_titles=outcomes, shared_yaxes=True, horizontal_spacing=0.03)
    for col, outcome in enumerate(outcomes, start=1):
        of_outcome = bins[bins["outcome"].eq(outcome) & bins["matches"].ge(100)]
        honest = go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            line={"color": "#8a8a8a", "dash": "dot", "width": 1.5},
            name="As often as predicted",
            showlegend=col == 1,
        )
        dots = go.Scatter(
            x=of_outcome["predicted"],
            y=of_outcome["happened"],
            error_y={"array": 2 * of_outcome["standard_error"], "thickness": 1.5, "width": 0},
            mode="markers",
            marker={"color": "#257de0", "size": 8},
            name="Simulated matches, with two standard errors to each side",
            showlegend=col == 1,
        )
        figure.add_traces([honest, dots], rows=1, cols=col)
    figure.update_xaxes(title_text="Predicted probability", range=[0, 1], tickformat=".0%")
    figure.update_xaxes(tickvals=[0, 0.2, 0.4, 0.6, 0.8])
    figure.update_yaxes(range=[0, 1], tickformat=".0%")
    figure.update_yaxes(title_text="Share that happened", col=1)
    save_figure(figure, "6-calibration", height=560)


if __name__ == "__main__":
    main()
