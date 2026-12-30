"""What ten simulated seasons say about each parameter: its uncertainty, and the rise of the error around the truth.

Writes to results/chapter7 the uncertainties, precision.csv, and the errors, slices.csv:

    uv run python -m scripts.chapter7_precision
"""

from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np
import pandas as pd

from football_urn_model.fitting import Observations, gaps, limits, moved_by, observe
from scripts.book import save_results
from scripts.chapter7_league import play_seasons, true_parameters


def main() -> None:
    """Find the uncertainties at the true parameters, and move each parameter away from the truth."""
    s = true_parameters()
    observed = observe(*play_seasons(s, 10, seed=1))
    fitted = list(limits(s))
    with ProcessPoolExecutor(max_workers=10) as pool:
        now = gaps(s, observed, 0.3)
        slopes = np.array(list(pool.map(partial(slope, s, observed), [*fitted, "first_mean"])))
        precision = pd.DataFrame({"parameter": [*fitted, "first_mean"]})
        precision["true"] = precision["parameter"].map(s)
        precision["uncertainty_with_level"] = uncertainties(slopes, now)
        precision["uncertainty"] = np.append(uncertainties(slopes[:-1], now), np.nan)
        save_results(precision, "precision", chapter=7)

        moves = []
        for name, uncertainty in zip(fitted, precision["uncertainty"], strict=False):
            steps = [round(max(uncertainty, 1) * away) for away in (-6, -4, -2, -1, 1, 2, 4, 6)]
            values = sorted({moved_by(s, {name: step})[name] for step in steps})  # some may stop at the same limit
            moves += [(name, value) for value in values if is_possible(s | {name: value})]
        errors = np.array(list(pool.map(partial(error_after_move, s, observed), moves)))
    slices = pd.DataFrame(moves, columns=["parameter", "value"]).assign(rise=errors - (now**2).sum())
    save_results(slices, "slices", chapter=7)


def slope(s: dict[str, int], observed: Observations, name: str) -> np.ndarray:
    """Find how the gaps change per step of one parameter, from a step to each side.

    Parameters
    ----------
    s : dict
        The parameters.
    observed : Observations
        The matches and shots.
    name : str
        The parameter.

    Returns
    -------
    np.ndarray
        The change of each gap, with a row for each match.

    """
    steps = max(round(0.02 * s[name]), 1)
    above, below = (gaps(s | {name: s[name] + step}, observed, 0.3) for step in (steps, -steps))
    return (above - below) / (2 * steps)


def uncertainties(slopes: np.ndarray, now: np.ndarray) -> np.ndarray:
    """Find the standard error of each fitted parameter, when all of them are fitted together (appendix B.4).

    Parameters
    ----------
    slopes : np.ndarray
        The results of `slope`, by parameter, match and gap.
    now : np.ndarray
        The gaps at the parameters, by match and gap.

    Returns
    -------
    np.ndarray
        The standard errors, in steps.

    """
    curvature = np.einsum("imk,jmk->ij", slopes, slopes)
    pull_of_match = np.einsum("imk,mk->im", slopes, now)
    move_from_match = np.linalg.solve(curvature, pull_of_match)
    return np.sqrt((move_from_match**2).sum(axis=1))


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
    return (gaps(s | {name: value}, observed, 0.3) ** 2).sum()


if __name__ == "__main__":
    main()
