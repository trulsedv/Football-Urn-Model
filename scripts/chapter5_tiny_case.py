"""M2A: two teams whose skill is known and constant play ten matches, and the inference estimates their skill.

Uses the rough-fit parameters. One series of matches shows the estimates with their uncertainty, and 1,000 series show
where the estimates go on average. Writes results/chapter5/tiny_case.csv:

    uv run python -m scripts.chapter5_tiny_case
"""

from concurrent.futures import ProcessPoolExecutor
from itertools import batched

import numpy as np
import pandas as pd

from football_urn_model.simulate import load_parameters, simulate_match
from scripts.chapter5_inference import even_belief, lookup_table, match_likelihood, save_results, summarise, update


def main() -> None:
    """Play the series, and save the estimates after every match."""
    series = range(1_000)
    with ProcessPoolExecutor(max_workers=8) as pool:  # more workers only wait for each other's use of the memory
        estimates = list(pool.map(play_batch, batched(series, 50)))
    estimates = np.concatenate(estimates)

    s = load_parameters("rough_fit")
    rows = []
    for team, (name, red_balls) in enumerate({"Weak team": s["red_min"], "Strong team": s["red_max"]}.items()):
        for match in range(estimates.shape[1]):
            low, middle, high = estimates[0, match, team]
            average = estimates[:, match, team, 1].mean()
            rows.append([name, match, red_balls, low, middle, high, average])
    columns = ["team", "matches", "true", "low", "middle", "high", "average_middle"]
    save_results(pd.DataFrame(rows, columns=columns), "tiny_case")

    strong_is_higher = (estimates[:, :, 1, 1] > estimates[:, :, 0, 1]).mean(axis=0)
    print("Share of the series with the strong team's estimate highest, after each match:", strong_is_higher)


def play_batch(series: tuple[int, ...]) -> np.ndarray:
    """Play some of the series, and estimate both teams' skill before the first match and after every match.

    Parameters
    ----------
    series : tuple
        The numbers of the series, which seed the draws.

    Returns
    -------
    np.ndarray
        The result of `summarise`, for every series, number of matches played and team (weak, strong).

    """
    s = load_parameters("rough_fit")
    table = lookup_table(s)
    red_balls = [s["red_min"], s["red_max"]]
    estimates = []
    for number in series:
        rng = np.random.default_rng(number)
        beliefs = np.array([even_belief(s)] * 2)
        of_series = [summarise(beliefs)]
        for match in range(10):
            home, away = match % 2, 1 - match % 2  # the teams take turns at home
            shots = pd.DataFrame(simulate_match(red_balls[home], red_balls[away], s, rng))
            likelihood = match_likelihood(shots["is_home"].to_numpy(), shots["xg"].to_numpy(), table)
            beliefs[[home, away]] = update(beliefs[home], beliefs[away], likelihood, table["match_urns"])
            of_series.append(summarise(beliefs))
        estimates.append(of_series)
    return np.array(estimates)


if __name__ == "__main__":
    main()
