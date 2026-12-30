"""The search of section 7.8 on ten simulated seasons, from the true parameters and from twenty random starting points.

Writes every move of every search to results/chapter7/searches.csv. Takes about 15 minutes:

    uv run python -m scripts.chapter7_search
"""

from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

from football_urn_model.fitting import Observations, limits, moved_by, observe, search
from scripts.chapter5_estimates import save_results
from scripts.chapter7_league import play_seasons, true_parameters


def main() -> None:
    """Run the searches and save them."""
    s = true_parameters()
    observed = observe(*play_seasons(s, 10, seed=1))
    starts = [s, *(random_start(s, seed) for seed in range(1, 21))]
    paths = []
    with ProcessPoolExecutor(max_workers=11) as pool:
        searches = [pool.submit(numbered_search, number, start, observed) for number, start in enumerate(starts)]
        for finished in as_completed(searches):
            paths.append(finished.result())
            save_results(pd.concat(paths).sort_values(["search", "move"]), "searches", chapter=7)


def random_start(s: dict[str, int], seed: int) -> dict[str, int]:
    """Draw a starting point where every fitted parameter is between 60% and 165% of its true value.

    Parameters
    ----------
    s : dict
        The true parameters.
    seed : int
        Seeds the draws.

    Returns
    -------
    dict
        The parameters to start from. The mean skill of promoted teams is up to 50 red balls from its true value.

    """
    rng = np.random.default_rng(seed)
    changes = {name: round(s[name] * (np.exp(rng.uniform(-0.5, 0.5)) - 1)) for name in limits(s)}
    changes["promoted_mean"] = int(rng.integers(-50, 51))
    return moved_by(s, changes)


def numbered_search(number: int, start: dict[str, int], observed: Observations) -> pd.DataFrame:
    """Run one search.

    Parameters
    ----------
    number : int
        The number of the search.
    start : dict
        The parameters to start from.
    observed : Observations
        The matches and shots.

    Returns
    -------
    pd.DataFrame
        The result of `search`, with the number of the search and of each move.

    """
    path = search(start, observed, xg_weight=0.3)
    return path.assign(search=number, move=path.index)


if __name__ == "__main__":
    main()
