"""Write the tables of chapter 8 into the book, and draw its figures.

Only reads what the other chapter8 scripts wrote to results/chapter8, and the real values of chapter 4. Saving the
figures needs Chrome or Chromium on the computer:

    uv run python -m scripts.chapter8_table
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from scripts.book import markdown_table, save_figure, write_between_markers
from scripts.chapter4_figure import draw_figure
from scripts.chapter4_table import quantity_titles
from scripts.chapter7_table import as_text, symbols
from scripts.chapter8_compare import best_weight


def main() -> None:
    """Write the tables and draw the figures."""
    comparisons = pd.read_csv("results/chapter8/comparisons.csv")
    groups, cells = read_groups(), read_cells()
    chapter = "docs/book/08-fitting-to-real-data.md"
    write_between_markers([data_table()], chapter, "table 8.1")
    write_between_markers([weight_table(comparisons, groups, cells)], chapter, "table 8.2 weights")
    write_between_markers([parameter_table()], chapter, "table 8.2 parameters")
    write_between_markers([gap_table(groups, cells)], chapter, "table 8.3")
    write_between_markers([xg_table()], chapter, "table 8.3 xg")
    write_between_markers([comparison_table(comparisons)], chapter, "table 8.4")
    appendix = "docs/book/B-data-and-checks.md"
    write_between_markers([inference_table(), confidence_sentence()], appendix, "table B.6")
    write_between_markers([tempo_pool_table()], appendix, "table B.7 tempo pool")
    sources = {"premier_league": "Premier League, with two standard errors to each side", "fitted": "Fitted model"}
    draw_figure(groups, sources, "8-premier-league")
    draw_xg_evidence()
    draw_calibration()


def data_table() -> str:
    """Lay out the checks of the data.

    Returns
    -------
    str
        The table as Markdown.

    """
    checks = pd.read_csv("results/chapter8/data.csv")
    rows = []
    for season in checks.to_dict("records"):
        in_both = f"{season['equal_shots']:.0f} of {season['shots_in_both']:.0f}"
        row = [
            f"{season['season']:.0f}/{season['season'] % 100 + 1:02.0f}",
            f"{season['shots']:.0f}",
            "" if np.isnan(season["shots_in_both"]) else in_both,
            f"{season['matches_with_right_score']:.0f} of 380",
            f"{season['penalty_xg']:.3f}",
            f"{season['mean_xg']:.3f}",
            f"{season['relative_xg']:.2f}",
            f"{season['xg_per_goal']:.2f}",
        ]
        rows.append(row)
    header = [
        "Season",
        "Shots",
        "Equal in both copies",
        "Goals add up",
        "xG of a penalty",
        "Average xG",
        "xG against the same shots in all seasons",
        "xG per goal",
    ]
    return markdown_table("The seasons, and the checks of their data", header, rows)


def weight_table(comparisons: pd.DataFrame, groups: pd.DataFrame, cells: pd.DataFrame) -> str:
    """Lay out how well the fit with each weight predicts results and matches the Premier League.

    Parameters
    ----------
    comparisons : pd.DataFrame
        The results of chapter8_compare.
    groups : pd.DataFrame
        The result of `read_groups`.
    cells : pd.DataFrame
        The result of `read_cells`.

    Returns
    -------
    str
        The table as Markdown.

    """
    scores = comparisons.drop_duplicates(["seasons", "model"]).pivot_table(
        index="model",
        columns="seasons",
        values="score",
        sort=False,
    )
    validation = comparisons[comparisons["seasons"].eq("Validation")]
    behind = validation[validation["other"].eq(scores["Validation"].idxmax())].set_index("model")
    standard_errors = pd.read_csv("results/chapter8/predictions.csv").groupby("model")["score"].sem()
    share = groups[groups["quantity"].eq("S") & groups["statistic"].eq("Standard deviation")]
    rows = []
    for model, of_model in scores.iterrows():
        weight = str(model).removeprefix("Urn model, ")
        gap = "" if model not in behind.index else f"{behind['mean'][model]:.4f} ± {behind['accuracy'][model]:.4f}"
        score = f"{of_model['Validation']:.4f} ± {standard_errors[model]:.4f}"
        numbers = [score, gap, f"{of_model['Training']:.4f}"]
        distance = typical_gap(pd.concat([groups, cells]), f"weight {weight}")
        rows.append([weight, *numbers, distance, f"{share[f'weight {weight}'].mean():.3f}"])
    header = [
        "λ",
        "Score, validation season, with standard error",
        "Against the best, with accuracy d",
        "Score, training seasons",
        "Typical gap (section 8.3)",
        "SD of the home share of shots",
    ]
    table = markdown_table("The best fit with each weight", header, rows)
    return f"{table}\n\nIn the Premier League, the last column is {share['premier_league'].mean():.3f}."


def parameter_table() -> str:
    """Lay out the fitted parameters and their spread across the searches.

    Returns
    -------
    str
        The table as Markdown.

    """
    fits = pd.read_csv("results/chapter8/fits.csv")
    ends = fits[fits["xg_weight"].eq(best_weight())].sort_values("error")
    near = ends[ends["error"] < ends["error"].min() + 5]
    rows = []
    for name, symbol in symbols().items():
        ranges = [
            f"{as_text(name, values.min())} to {as_text(name, values.max())}" for values in (near[name], ends[name])
        ]
        rows.append([f"${symbol}$", as_text(name, ends[name].iloc[0]), *ranges])
    header = ["Parameter", "Best fit", f"The {len(near)} best searches", f"All {len(ends)} searches"]
    return markdown_table("The fitted parameters", header, rows)


def read_groups() -> pd.DataFrame:
    """Put the nine groups of matches side by side for the Premier League and the models.

    Returns
    -------
    pd.DataFrame
        One row per quantity, group and statistic: premier_league, premier_league_error, fitted, rough_fit
        and the best fit with each weight.

    """
    keys = ["quantity", "strength", "home_team", "statistic"]
    names = {"value": "premier_league", "standard_error": "premier_league_error"}
    real = pd.read_csv("results/chapter4/premier_league.csv").rename(columns=names)
    models = pd.read_csv("results/chapter8/model_groups.csv").pivot_table(index=keys, columns="model", values="value")
    return real.merge(models.reset_index(), on=keys)


def read_cells() -> pd.DataFrame:
    """Put the means of the 27 cells side by side for the Premier League and the models.

    Returns
    -------
    pd.DataFrame
        One row per quantity and cell, with the columns of `read_groups`.

    """
    keys = ["quantity", "strength", "home_team", "game_state"]
    names = {"value": "premier_league", "standard_error": "premier_league_error"}
    real = pd.read_csv("results/chapter4/game_state_cells.csv").rename(columns=names)
    models = pd.read_csv("results/chapter8/model_cells.csv").pivot_table(index=keys, columns="model", values="value")
    return real[real["statistic"].eq("Mean")].merge(models.reset_index(), on=keys)


def gap_table(groups: pd.DataFrame, cells: pd.DataFrame) -> str:
    """Lay out how far the two models are from the Premier League.

    Parameters
    ----------
    groups : pd.DataFrame
        The result of `read_groups`.
    cells : pd.DataFrame
        The result of `read_cells`.

    Returns
    -------
    str
        The table as Markdown.

    """
    parts = {}
    for quantity, title in quantity_titles().items():
        of_quantity = groups[groups["quantity"].eq(quantity)]
        for statistic in of_quantity["statistic"].unique():
            parts[title, statistic] = of_quantity[of_quantity["statistic"].eq(statistic)]
    for quantity in cells["quantity"].unique():
        parts[f"{quantity}, 27 cells", "Mean"] = cells[cells["quantity"].eq(quantity)]
    parts["All", ""] = pd.concat([groups, cells])
    rows = [[*names, typical_gap(part, "fitted"), typical_gap(part, "rough_fit")] for names, part in parts.items()]
    header = ["Quantity", "Statistic", "Fitted model", "Rough fit"]
    return markdown_table("Typical gap to the Premier League, in standard errors", header, rows)


def typical_gap(values: pd.DataFrame, model: str) -> str:
    """Find the root mean square gap between a model and the Premier League, in standard errors.

    Parameters
    ----------
    values : pd.DataFrame
        Some rows of `read_groups` or `read_cells`.
    model : str
        The model's column.

    Returns
    -------
    str
        The gap as text.

    """
    gaps = (values[model] - values["premier_league"]) / values["premier_league_error"]
    return f"{np.sqrt((gaps**2).mean()):.1f}"


def xg_table() -> str:
    """Lay out how the shots are spread over ranges of xG.

    Returns
    -------
    str
        The table as Markdown.

    """
    shares = pd.read_csv("results/chapter8/xg_shares.csv")
    ranges = pd.read_csv("results/chapter4/xg_ranges.csv")
    fitted = np.add.reduceat(shares["fitted"].to_numpy(), ranges["low"].to_numpy())
    rows = [
        [f"{low / 100:.2f} to {high / 100:.2f}", f"{real:.1%}", f"{model:.1%}"]
        for (low, high, real, _), model in zip(ranges.to_numpy(), fitted, strict=True)
    ]
    return markdown_table("Share of shots by xG", ["xG", "Premier League", "Fitted model"], rows)


def comparison_table(comparisons: pd.DataFrame) -> str:
    """Lay out the comparison of the chosen urn model with Elo and the fixed rates.

    Parameters
    ----------
    comparisons : pd.DataFrame
        The results of chapter8_compare.

    Returns
    -------
    str
        The table as Markdown.

    """
    chosen = comparisons[comparisons["model"].eq(f"Urn model, {best_weight():g}")]
    chosen = chosen[chosen["other"].isin(["Elo", "Fixed rates"])].sort_values("seasons", ascending=False)
    rows = []
    for row in chosen.to_dict("records"):
        better = "The urn model is better" if row["mean"] > 0 else "The other model is better"
        conclusion = better if abs(row["mean"]) > row["accuracy"] else "Cannot tell"
        numbers = [f"{row[name]:.4f}" for name in ("score", "other_score", "mean", "spread", "accuracy")]
        rows.append([row["seasons"], row["other"], *numbers, conclusion])
    header = [
        "Seasons",
        "Other model",
        "Score, urn",
        "Score, other",
        "Mean of Δ",
        "$s_\\Delta$",
        "Accuracy d",
        "Conclusion",
    ]
    return markdown_table("The urn model against Elo and fixed rates", header, rows)


def inference_table() -> str:
    """Lay out how often the true skill lies inside the 80% interval with the fitted parameters.

    Returns
    -------
    str
        The table as Markdown.

    """
    coverage = pd.read_csv("results/chapter8/coverage.csv").set_index(["skill", "matches"])
    names = {"As assumed": "As the inference assumes", "Curves": "Constant, then curves"}
    measures = {"inside_league": "Against the league average", "inside": "Number of red balls"}
    rows = [
        [measure, name, *(f"{coverage[column][skill, matches]:.0%}" for matches in (1, 10, 38, 48, 76))]
        for column, measure in measures.items()
        for skill, name in names.items()
    ]
    header = [
        "Skill measured as",
        "How skill changes",
        "1 match",
        "10 matches",
        "38 matches",
        "48 matches",
        "76 matches",
    ]
    return markdown_table("Share of true skills inside the 80% interval, with the fitted parameters", header, rows)


def confidence_sentence() -> str:
    """Say how often the most probable results happened with the fitted parameters.

    Returns
    -------
    str
        Two sentences.

    """
    bins = pd.read_csv("results/chapter8/simulated_calibration.csv")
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


def tempo_pool_table() -> str:
    """Lay out how the number of shots varies with a tempo pool, and how much better the results are predicted.

    Returns
    -------
    str
        The table as Markdown, and a sentence with the real variation.

    """
    pools = pd.read_csv("results/chapter8/tempo_pool.csv")
    rows = []
    for size, of_size in pools.groupby("tempo_urn_size", sort=False):
        gains = [f"{round(row['mean'], 4) + 0:.4f} ± {row['accuracy']:.4f}" for row in of_size.to_dict("records")]
        rows.append([str(size), f"{of_size['shots_spread'].iloc[0]:.1f}", *gains])
    header = [
        "Balls in the tempo urn",
        "SD of the number of shots",
        "Gain, training seasons",
        "Gain, validation season",
    ]
    table = markdown_table("What a tempo pool changes", header, rows)
    return f"{table}\n\nIn the Premier League, the second column is {pools['real_shots_spread'].iloc[0]:.1f}."


def draw_xg_evidence() -> None:
    """Draw how much stronger the shooting team is than its opponent, for shots with a low and a high xG."""
    evidence = pd.read_csv("results/chapter8/xg_evidence.csv")
    real, model = evidence[evidence["source"].eq("real")], evidence[evidence["source"].eq("model")]
    dots = go.Scatter(
        x=real["xg"],
        y=real["stronger"],
        error_y={"array": 2 * real["standard_error"], "thickness": 1.5, "width": 0},
        mode="markers",
        marker={"color": "#257de0", "size": 8},
        name="Premier League, with two standard errors to each side",
    )
    line = go.Scatter(
        x=model["xg"],
        y=model["stronger"],
        mode="lines+markers",
        line={"color": "#ee7130", "width": 2},
        marker={"symbol": "diamond", "size": 8},
        name="Fitted model",
    )
    figure = go.Figure([dots, line])
    figure.update_xaxes(title_text="xG of the shot", range=[0, 0.9])
    figure.update_yaxes(title_text="How much stronger the shooting team is,<br>in points per match", tickformat="+.2f")
    save_figure(figure, "8-xg-evidence", height=500)


def draw_calibration() -> None:
    """Draw how often outcomes happened in the validation season against how probable each model said they were."""
    predictions = pd.read_csv("results/chapter8/predictions.csv")
    models = {f"Urn model, {best_weight():g}": "Urn model", "Elo": "Elo", "Fixed rates": "Fixed rates"}
    figure = make_subplots(cols=3, subplot_titles=list(models.values()), shared_yaxes=True, horizontal_spacing=0.03)
    for col, model in enumerate(models, start=1):
        of_model = predictions[predictions["model"].eq(model)]
        predicted = of_model[["home_win", "draw", "away_win"]].to_numpy()
        happened = np.eye(3)[of_model["result"]]
        events = pd.DataFrame({"predicted": predicted.ravel(), "happened": happened.ravel()})
        bins = events.groupby((events["predicted"] * 10).astype(int)).agg(["mean", "size"])
        share, size = bins["happened"]["mean"], bins["happened"]["size"]
        error = 2 * np.sqrt(bins["predicted"]["mean"] * (1 - bins["predicted"]["mean"]) / size)
        honest = go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            line={"color": "#8a8a8a", "dash": "dot", "width": 1.5},
            name="As often as predicted",
            showlegend=col == 1,
        )
        dots = go.Scatter(
            x=bins["predicted"]["mean"],
            y=share,
            error_y={"array": error, "thickness": 1.5, "width": 0},
            mode="markers+text",
            text=size,
            textposition="bottom right",
            marker={"color": "#257de0", "size": 8},
            name="Outcomes in 2024/25 and their number, with two standard errors to each side",
            showlegend=col == 1,
        )
        figure.add_traces([honest, dots], rows=1, cols=col)
    figure.update_xaxes(title_text="Predicted probability", range=[0, 1], tickformat=".0%")
    figure.update_xaxes(tickvals=[0, 0.2, 0.4, 0.6, 0.8])
    figure.update_yaxes(range=[0, 1.05], tickformat=".0%")
    figure.update_yaxes(title_text="Share that happened", col=1)
    save_figure(figure, "8-calibration", height=560)


if __name__ == "__main__":
    main()
