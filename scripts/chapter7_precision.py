"""How much the fit varies from one set of ten simulated seasons to another, and how the error rises around the truth.

Writes to results/chapter7 the best fit to each of 18 sets, other_sets.csv, the best fit when the level of the league is
moved, levels.csv, and the errors around the truth, slices.csv. Takes about 15 minutes:

    uv run python -m scripts.chapter7_precision
"""

from concurrent.futures import ProcessPoolExecutor
from functools import partial

import pandas as pd

from football_urn_model.fitting import Observations, gaps, limits, moved_by, observe, search
from scripts.book import save_results
from scripts.league import play_seasons, true_parameters


def main() -> None:
    """Fit the other sets and the other levels, and move each parameter away from the truth."""
    s = true_parameters()
    observed = observe(*play_seasons(s, 10, seed=1))
    with ProcessPoolExecutor(max_workers=10) as pool:
        save_results(pd.DataFrame(pool.map(fit_other_set, range(300, 318))), "other_sets", chapter=7)
        levels = pool.map(partial(fit_at_level, observed), (-200, -100, 0, 100, 200))
        save_results(pd.DataFrame(levels), "levels", chapter=7)

        moves = []
        for name in limits(s):
            step_size = max(0.05 * s[name], 1)
            steps = [round(step_size * away) for away in (-4, -3, -2, -1, 1, 2, 3, 4)]
            values = sorted({moved_by(s, {name: step})[name] for step in steps})  # some may stop at the same limit
            moves += [(name, value) for value in values if is_possible(s | {name: value})]
        errors = list(pool.map(partial(error_after_move, s, observed), moves))
    at_truth = (gaps(s, observed, 3) ** 2).sum()
    slices = pd.DataFrame(moves, columns=["parameter", "value"]).assign(rise=[error - at_truth for error in errors])
    save_results(slices, "slices", chapter=7)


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


if __name__ == "__main__":
    main()
