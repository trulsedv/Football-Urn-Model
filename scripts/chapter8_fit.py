"""Fit the model to the ten training seasons, for several values of the weight lambda (section 7.5).

With lambda = 0.3, the search runs from twenty random starting points. With other weights, the
lowest point is not far away, so those searches start from the six best end points. Writes the end of every search to
results/chapter8/fits.csv. Takes about half an hour:

    uv run python -m scripts.chapter8_fit
"""

from concurrent.futures import ProcessPoolExecutor, as_completed

import pandas as pd

from football_urn_model.data import load_seasons
from football_urn_model.fitting import Observations, observe, search
from scripts.book import save_results
from scripts.chapter7_search import random_start


def main() -> None:
    """Run the searches and save where they end."""
    matches, shots = load_seasons(range(2014, 2024))
    observed = observe(matches, shots[~shots["is_own_goal"]])
    centre = middle_of_starts()

    starts = [(0.3, random_start(centre, seed)) for seed in range(1, 21)]
    first_ends = run_searches(starts, observed)
    save_results(first_ends, "fits", chapter=8)

    best = first_ends.drop_duplicates("error").nsmallest(6, "error")[list(centre)].to_dict("records")
    more_starts = [(xg_weight, start) for xg_weight in (0.03, 0.1, 1.0, 3.0) for start in best]
    more_ends = run_searches(more_starts, observed)
    save_results(pd.concat([first_ends, more_ends]), "fits", chapter=8)


def middle_of_starts() -> dict[str, int]:
    """List the parameters that the random starting points are spread around.

    Returns
    -------
    dict
        The parameters. They come from a rough fit that was made during the development of the model (appendix B.5).

    """
    return {
        "skill_pool_size": 1500,
        "rounds": 900,
        "tempo_urn_size": 9000,
        "tempo_urn_red": 254,
        "shot_urn_size": 100,
        "match_urn_size": 1227,
        "home_balls": 8,
        "who_shoots_draws": 432,
        "lead_fewer_draws": 9,
        "attacker_draws": 17,
        "defender_draws": 24,
        "lead_fewer_defender_draws": 2,
        "ordinary_urn_white": 48,
        "big_chance_urn_white": 4,
        "drift": 100,
        "first_mean": 616,
        "first_sd": 10,
        "promoted_mean": 605,
        "promoted_sd": 6,
    }


def run_searches(starts: list[tuple[float, dict[str, int]]], observed: Observations) -> pd.DataFrame:
    """Run many searches at the same time.

    Parameters
    ----------
    starts : list
        The weight lambda and the parameters to start from, for each search.
    observed : Observations
        The training matches and shots.

    Returns
    -------
    pd.DataFrame
        One row per search: xg_weight, the fitted parameters, the error and the number of moves.

    """
    ends = []
    with ProcessPoolExecutor(max_workers=11) as pool:
        searches = {pool.submit(search, start, observed, xg_weight): xg_weight for xg_weight, start in starts}
        for finished in as_completed(searches):
            path = finished.result()
            ends.append({"xg_weight": searches[finished], **path.iloc[-1], "moves": len(path) - 1})
            print(ends[-1], flush=True)
    whole_numbers = [name for name in ends[0] if name not in {"xg_weight", "error"}]
    return pd.DataFrame(ends).astype(dict.fromkeys(whole_numbers, int)).sort_values(["xg_weight", "error"])


if __name__ == "__main__":
    main()
