"""M2B: the league of the season figure plays its two seasons 100 times, and the estimates are averaged.

The true skills are the same every time, read from what chapter5_season wrote, but all the draws are new. The average
shows how the inference follows the true skill when form and luck even out. Writes
results/chapter5/season_average.csv:

    uv run python -m scripts.chapter5_season_average
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from football_urn_model.simulate import load_parameters
from football_urn_model.simulate_league import play_schedule, round_robin
from scripts.chapter5_inference import lookup_table, match_likelihood, save_results
from scripts.chapter5_season import follow_skill


def main() -> None:
    """Play the two seasons many times, and save each team's average estimate after each match."""
    with ProcessPoolExecutor(max_workers=8) as pool:  # more workers only wait for each other's use of the memory
        played = list(pool.map(estimate_again, range(100)))
    average = pd.concat(played).groupby(["team", "matches"])["middle"].mean().rename("average_middle").reset_index()

    season = pd.read_csv("results/chapter5/season.csv")
    save_results(average.merge(season[["team", "matches", "true"]], on=["team", "matches"]), "season_average")


def estimate_again(time: int) -> pd.DataFrame:
    """Play the two seasons with new draws, and estimate every team's skill after each match.

    Parameters
    ----------
    time : int
        The number of this time, which seeds the draws.

    Returns
    -------
    pd.DataFrame
        The result of `follow_skill`.

    """
    s = load_parameters("rough_fit")
    table = lookup_table(s)
    rng = np.random.default_rng([1, time])  # other draws than in chapter5_season

    season = pd.read_csv("results/chapter5/season.csv")
    true_skill = season[season["matches"] > 0].rename(columns={"true": "red_balls"})
    true_skill["round"] = true_skill["matches"] - 1

    schedule = round_robin(sorted(true_skill["team"].unique()), 2)
    _, shots = play_schedule(schedule, true_skill, s, rng)
    likelihoods = [
        match_likelihood(match["is_home"].to_numpy(), match["xg"].to_numpy(), table)
        for _, match in shots.groupby("game_id")
    ]
    return follow_skill(schedule, likelihoods, s, table["match_urns"], 0.002)


if __name__ == "__main__":
    main()
