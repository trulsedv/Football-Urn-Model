"""Write the tables of appendix B.4 into the book, and draw its two figures.

Only reads what the other chapter7 scripts wrote to results/chapter7. Saving the figures needs Chrome or Chromium on the
computer:

    uv run python -m scripts.chapter7_table
"""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from scripts.chapter4_table import markdown_table, write_between_markers
from scripts.chapter5_figure import save


def main() -> None:
    """Write the tables and draw the figures."""
    searches = pd.read_csv("results/chapter7/searches.csv")
    precision = pd.read_csv("results/chapter7/precision.csv")
    validation = pd.read_csv("results/chapter7/validation.csv")
    appendix = "docs/book/B-data-and-checks.md"
    write_between_markers([recovery_table(searches, precision)], appendix, "table B.4 parameters")
    write_between_markers([validation_table(validation)], appendix, "table B.4 validation")
    draw_searches(searches)
    draw_slices(pd.read_csv("results/chapter7/slices.csv"), precision.set_index("parameter")["true"])


def symbols() -> dict[str, str]:
    """List the fitted parameters and their symbols in the book, without dollar signs.

    Returns
    -------
    dict
        Parameter to symbol.

    """
    return {
        "tempo_urn_red": "m_t",
        "match_urn_size": "M_u",
        "home_balls": "x_H",
        "who_shoots_draws": "K_s",
        "lead_fewer_draws": "K_L",
        "chance_urn_red": "m_c",
        "lead_extra_red": "x_L",
        "attacker_draws": "K_a",
        "defender_draws": "K_d",
        "ordinary_urn_size": "X_o",
        "ordinary_urn_red": "x_o",
        "big_chance_urn_size": "X_b",
        "big_chance_urn_red": "x_b",
        "drift": r"\sigma",
        "first_sd": r"\tau_1",
        "promoted_mean": r"\mu_2",
        "promoted_sd": r"\tau_2",
    }


def as_text(name: str, value: float) -> str:
    """Write a parameter's value as in the book, where the drift is a share of the skill pool.

    Parameters
    ----------
    name : str
        The parameter.
    value : float
        The value.

    Returns
    -------
    str
        The text.

    """
    if name == "drift":
        return f"{value / 100_000:.5f}"
    return f"{value:.0f}" if value == round(value) else f"{value:.3g}"


def last_moves(searches: pd.DataFrame) -> pd.DataFrame:
    """Find where the searches from random starting points ended, with the lowest error first.

    Parameters
    ----------
    searches : pd.DataFrame
        The results of chapter7_search.

    Returns
    -------
    pd.DataFrame
        One row per search.

    """
    ends = searches.sort_values("move").groupby("search").tail(1)
    return ends[ends["search"].gt(0)].sort_values("error")


def recovery_table(searches: pd.DataFrame, precision: pd.DataFrame) -> str:
    """Lay out the true parameters next to the fitted ones.

    Parameters
    ----------
    searches : pd.DataFrame
        The results of chapter7_search.
    precision : pd.DataFrame
        The uncertainties of chapter7_precision.

    Returns
    -------
    str
        The table as Markdown.

    """
    ends = last_moves(searches)
    best = ends[ends["error"] < ends["error"].min() + 5]
    of_parameter = precision.set_index("parameter")
    rows = []
    for name, symbol in symbols().items():
        true, uncertainty = of_parameter.loc[name, ["true", "uncertainty"]]
        ranges = [
            f"{as_text(name, values.min())} to {as_text(name, values.max())}" for values in (best[name], ends[name])
        ]
        rows.append([f"${symbol}$", as_text(name, true), as_text(name, uncertainty), *ranges])
    header = ["Parameter", "True", "Standard error", f"The {len(best)} best searches", f"All {len(ends)} searches"]
    return markdown_table("True and fitted parameters in ten simulated seasons", header, rows)


def validation_table(validation: pd.DataFrame) -> str:
    """Lay out how the true urn model compares with other models in one season.

    Parameters
    ----------
    validation : pd.DataFrame
        The results of chapter7_validation.

    Returns
    -------
    str
        The table as Markdown.

    """
    rows = []
    names = {"drift": r"$\sigma$", "who_shoots_draws": "$K_s$", "home_balls": "$x_H$"}
    for other in validation["other"].unique():
        seasons = validation[validation["other"].eq(other)]
        size, _, parameter = other.partition(" ")
        label = f"{size} {names[parameter]}" if parameter in names else other
        better = seasons["mean"].gt(seasons["accuracy"]).sum()
        worse = seasons["mean"].lt(-seasons["accuracy"]).sum()
        means = [f"{value:.4f}" for value in seasons[["mean", "accuracy"]].mean()]
        rows.append([label, *means, str(better), str(len(seasons) - better - worse), str(worse)])
    header = ["Compared with", "Mean of Δ", "Accuracy d", "Above d", "Between", "Below -d"]
    title = "The true urn model against others, on average over twenty simulated seasons"
    return markdown_table(title, header, rows)


def draw_searches(searches: pd.DataFrame) -> None:
    """Draw how the error falls with each move, as the distance to the lowest error found.

    Parameters
    ----------
    searches : pd.DataFrame
        The results of chapter7_search.

    """
    lowest = searches["error"].min()
    figure = go.Figure()
    for number, path in searches[searches["search"].gt(0)].groupby("search"):
        line = go.Scatter(
            x=path["move"],
            y=path["error"] - lowest + 1,
            mode="lines+markers",
            line={"color": "#257de0", "width": 1.5},
            marker={"size": 5},
            opacity=0.6,
            name="A search from a random starting point",
            showlegend=number == 1,
        )
        figure.add_trace(line)
    true_error = searches.loc[searches["search"].eq(0) & searches["move"].eq(0), "error"].iloc[0]
    at_truth = go.Scatter(
        x=[0, searches["move"].max()],
        y=[true_error - lowest + 1] * 2,
        mode="lines",
        line={"color": "#8a8a8a", "dash": "dot", "width": 2},
        name="The true parameters",
    )
    figure.add_trace(at_truth)
    figure.update_xaxes(title_text="Move")
    figure.update_yaxes(title_text="Error above the lowest found, plus 1", type="log", dtick=1)
    save(figure, "B4-searches", height=560)


def draw_slices(slices: pd.DataFrame, true_values: pd.Series) -> None:
    """Draw how the error rises when one parameter at a time is moved away from its true value.

    Parameters
    ----------
    slices : pd.DataFrame
        The errors of chapter7_precision.
    true_values : pd.Series
        The true value of each parameter.

    """
    names = symbols()
    greek = {r"\sigma": "&#963;", r"\tau": "&#964;", r"\mu": "&#956;"}
    titles = []
    for symbol in names.values():
        letter, _, index = symbol.partition("_")
        titles.append(f"<i>{greek.get(letter, letter)}</i><sub>{index}</sub>")
    figure = make_subplots(rows=3, cols=6, subplot_titles=titles, vertical_spacing=0.12, horizontal_spacing=0.04)
    for place, name in enumerate(names):
        of_parameter = slices[slices["parameter"].eq(name)]
        true = true_values[name]
        at_truth = pd.DataFrame({"value": [true], "rise": [0.0]})
        curve = pd.concat([of_parameter, at_truth]).sort_values("value")
        scale = 100_000 if name == "drift" else 1
        line = go.Scatter(
            x=curve["value"] / scale,
            y=curve["rise"],
            mode="lines+markers",
            line={"color": "#257de0", "width": 2},
            marker={"size": 5},
            showlegend=False,
        )
        figure.add_trace(line, row=place // 6 + 1, col=place % 6 + 1)
        style = {"color": "#8a8a8a", "dash": "dot", "width": 1.5}
        figure.add_vline(true / scale, line=style, row=place // 6 + 1, col=place % 6 + 1)
    figure.update_yaxes(title_text="Rise of the error", col=1)
    save(figure, "B4-slices", height=820)


if __name__ == "__main__":
    main()
