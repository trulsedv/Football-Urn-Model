"""Appendix B.3: does the fit find the right parameters? Searches on simulated seasons, where the truth is known.

Writes to results/chapter7 every move of every search on ten seasons, searches.csv, the best fit to each of 18
other sets, other_sets.csv, the best fit when the level of the league is moved, levels.csv, and the rise of the error
around the truth, slices.csv. Takes from half an hour to an hour and a half:

    uv run python -m scripts.check_fit
"""

from concurrent.futures import ProcessPoolExecutor
from functools import partial

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from football_urn_model.fitting import Observations, gaps, limits, moved_by, observe, search
from scripts.shared.book import markdown_table, save_figure, save_results, write_between_markers
from scripts.shared.league import play_seasons, true_parameters
from scripts.shared.parameters import as_text, random_start, symbols


def main() -> None:
    """Run all the searches, and show in the book how close to the truth they come."""
    s = true_parameters()
    observed = observe(*play_seasons(s, 10, seed=1))
    # Starting point 7 leads to beliefs so wide that the computer runs out of memory, see appendix B.3.
    seeds = [*range(1, 7), *range(8, 21)]
    starts = {0: s} | {seed: random_start(s, seed) for seed in seeds}
    with ProcessPoolExecutor(max_workers=6) as pool:  # a search can need 10 GB of memory
        paths = list(pool.map(partial(numbered_search, observed), starts.keys(), starts.values()))
        save_results(pd.concat(paths), "searches", chapter=7)
        save_results(pd.DataFrame(pool.map(fit_other_set, range(300, 318))), "other_sets", chapter=7)
        levels = pool.map(partial(fit_at_level, observed), (-200, -100, 0, 100, 200))
        save_results(pd.DataFrame(levels), "levels", chapter=7)

        moves = steps_from_truth(s)
        errors = list(pool.map(partial(error_after_move, s, observed), moves))
    at_truth = (gaps(s, observed, 3) ** 2).sum()
    slices = pd.DataFrame(moves, columns=["parameter", "value"]).assign(rise=[error - at_truth for error in errors])
    save_results(slices, "slices", chapter=7)

    searches = pd.read_csv("results/chapter7/searches.csv")
    table = recovery_table(searches, pd.read_csv("results/chapter7/other_sets.csv"))
    write_between_markers([table], "docs/book/B-data-and-checks.md", "table B.3 parameters")
    draw_searches(searches)
    draw_slices(slices, pd.Series(s))


def steps_from_truth(s: dict[str, int]) -> list[tuple[str, int]]:
    """List values around the truth for one parameter at a time, up to 20% away from it.

    Parameters
    ----------
    s : dict
        The true parameters.

    Returns
    -------
    list
        Parameter and value.

    """
    moves = []
    for name in limits(s):
        step_size = max(0.05 * s[name], 1)
        steps = [round(step_size * away) for away in (-4, -3, -2, -1, 1, 2, 3, 4)]
        values = sorted({moved_by(s, {name: step})[name] for step in steps})  # some may stop at the same limit
        moves += [(name, value) for value in values if is_possible(s | {name: value})]
    return moves


def numbered_search(observed: Observations, number: int, start: dict[str, int]) -> pd.DataFrame:
    """Run one search.

    Parameters
    ----------
    observed : Observations
        The matches and shots.
    number : int
        The number of the search.
    start : dict
        The parameters to start from.

    Returns
    -------
    pd.DataFrame
        The result of `search`, with the number of the search and of each move.

    """
    path = search(start, observed, xg_weight=3)
    return path.assign(search=number, move=path.index)


def fit_other_set(seed: int) -> dict[str, float]:
    """Fit the model to another set of ten seasons, with the search starting from the true parameters.

    Parameters
    ----------
    seed : int
        Seeds the draws of the seasons.

    Returns
    -------
    dict
        The seed, the fitted parameters, the error, and how much lower it is than with the true parameters.

    """
    s = true_parameters()
    path = search(s, observe(*play_seasons(s, 10, seed=seed)), xg_weight=3)
    return {"seed": seed, **path.iloc[-1], "gain": path["error"].iloc[0] - path["error"].iloc[-1]}


def fit_at_level(observed: Observations, change: int) -> dict[str, float]:
    """Fit the model when all teams start with more or fewer red balls than the truth.

    Parameters
    ----------
    observed : Observations
        The matches and shots.
    change : int
        The number of red balls that the starting beliefs are moved by.

    Returns
    -------
    dict
        The change, the fitted parameters and the error.

    """
    s = true_parameters()
    moved = s | {"first_mean": s["first_mean"] + change, "promoted_mean": s["promoted_mean"] + change}
    return {"change": change, **search(moved, observed, xg_weight=3).iloc[-1]}


def is_possible(s: dict[str, int]) -> bool:
    """Check that no parameter is outside its limits, which depend on the other parameters.

    Parameters
    ----------
    s : dict
        The parameters.

    Returns
    -------
    bool
        Whether a match can be played with them.

    """
    return all(low <= s[name] <= high for name, (low, high) in limits(s).items())


def error_after_move(s: dict[str, int], observed: Observations, move: tuple[str, int]) -> float:
    """Compute the error after one parameter has been moved.

    Parameters
    ----------
    s : dict
        The parameters.
    observed : Observations
        The matches and shots.
    move : tuple
        The parameter and its new value.

    Returns
    -------
    float
        The error.

    """
    name, value = move
    return (gaps(s | {name: value}, observed, 3) ** 2).sum()


def last_moves(searches: pd.DataFrame) -> pd.DataFrame:
    """Find where the searches from random starting points ended, with the lowest error first.

    Parameters
    ----------
    searches : pd.DataFrame
        The moves of `numbered_search`.

    Returns
    -------
    pd.DataFrame
        One row per search.

    """
    ends = searches.sort_values("move").groupby("search").tail(1)
    return ends[ends["search"].gt(0)].sort_values("error")


def recovery_table(searches: pd.DataFrame, other_sets: pd.DataFrame) -> str:
    """Lay out the true parameters next to the fitted ones.

    Parameters
    ----------
    searches : pd.DataFrame
        The moves of `numbered_search`.
    other_sets : pd.DataFrame
        The best fit to each of the other sets of seasons, from `fit_other_set`.

    Returns
    -------
    str
        The table as Markdown.

    """
    ends = last_moves(searches)
    best = ends.iloc[0]
    near = ends[ends["error"] < 1.01 * best["error"]]
    true = searches[searches["search"].eq(0)].iloc[0]
    rows = []
    for name, symbol in symbols().items():
        ranges = [
            f"{as_text(name, values.min())} to {as_text(name, values.max())}"
            for values in (near[name], other_sets[name])
        ]
        rows.append([f"${symbol}$", as_text(name, true[name]), as_text(name, best[name]), *ranges])
    header = [
        "Parameter",
        "True",
        "Best search",
        f"{len(near)} of the {len(ends)} searches",
        f"{len(other_sets)} other sets of seasons",
    ]
    return markdown_table("True and fitted parameters in ten simulated seasons", header, rows)


def draw_searches(searches: pd.DataFrame) -> None:
    """Draw how the error falls with each move, as the distance to the lowest error found.

    Parameters
    ----------
    searches : pd.DataFrame
        The moves of `numbered_search`.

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
    save_figure(figure, "B3-searches", height=560)


def draw_slices(slices: pd.DataFrame, true_values: pd.Series) -> None:
    """Draw how the error rises when one parameter at a time is moved away from its true value.

    Parameters
    ----------
    slices : pd.DataFrame
        The rise of the error for the values of `steps_from_truth`.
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
    figure.update_xaxes(exponentformat="none")
    figure.update_yaxes(title_text="Rise of the error", col=1)
    save_figure(figure, "B3-slices", height=820)


if __name__ == "__main__":
    main()
