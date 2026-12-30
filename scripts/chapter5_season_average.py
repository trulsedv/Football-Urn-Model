"""The league of the season figure plays its two seasons 100 times, and the results are averaged.

The true skills are the same every time, read from what chapter5_season wrote, but all the draws are new. The average
shows how the match urns and the inference follow the true skill when form and luck even out. Writes
results/chapter5/season_average.csv:

    uv run python -m scripts.chapter5_season_average
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from football_urn_model.inference import lookup_tables, match_likelihoods
from football_urn_model.simulate import load_parameters
from football_urn_model.simulate_league import play_schedule, round_robin
from scripts.book import save_results
from scripts.chapter5_estimates import even_belief
from scripts.chapter5_season import estimate_skill


def main() -> None:
    """Play the two seasons many times, and save each team's average match urn and estimate for each match."""
    with ProcessPoolExecutor(max_workers=10) as pool:
        played = list(pool.map(estimate_again, range(100)))
    average = pd.concat(played).groupby(["team", "matches"])[["middle", "urn_red"]].mean().reset_index()
    average = average.rename(columns={"middle": "average_middle", "urn_red": "average_urn_red"})

    season = pd.read_csv("results/chapter5/season.csv")
    average = average.merge(season[["team", "matches", "true"]], on=["team", "matches"])
    save_results(average, "season_average", chapter=5)


def estimate_again(time: int) -> pd.DataFrame:
    """Play the two seasons with new draws, and estimate every team's skill after each match.

    Parameters
    ----------
    time : int
        The number of this time, which seeds the draws.

    Returns
    -------
    pd.DataFrame
        The result of `estimate_skill`.

    """
    s = load_parameters("rough_fit")
    rng = np.random.default_rng([1, time])  # other draws than in chapter5_season

    season = pd.read_csv("results/chapter5/season.csv")
    true_skill = season[season["matches"] > 0].rename(columns={"true": "red_balls"})
    true_skill["round"] = true_skill["matches"] - 1

    schedule = round_robin(sorted(true_skill["team"].unique()), 2)
    matches, shots = play_schedule(schedule, true_skill, s, rng)
    belief = even_belief(s)
    tables = lookup_tables(s, belief[np.newaxis])
    likelihoods = match_likelihoods(s, tables, shots.rename(columns={"game_id": "match"}))
    return estimate_skill(matches, likelihoods, tables, belief, 0.001)


if __name__ == "__main__":
    main()
