"""Two teams whose skill is known and constant play ten matches, and the inference estimates their skill.

Uses the rough-fit parameters. One series of matches shows the estimates with their uncertainty, and 1,000 series show
where the estimates go on average. Writes results/chapter5/tiny_case.csv:

    uv run python -m scripts.chapter5_tiny_case
"""

from concurrent.futures import ProcessPoolExecutor
from itertools import batched

import numpy as np
import pandas as pd

from football_urn_model.inference import follow_skill, lookup_tables, match_likelihoods, summarise
from football_urn_model.simulate import load_parameters, simulate_match
from scripts.book import save_results
from scripts.chapter5_estimates import even_belief


def main() -> None:
    """Play the series, and save the estimates after every match."""
    series = range(1_000)
    with ProcessPoolExecutor(max_workers=10) as pool:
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
    save_results(pd.DataFrame(rows, columns=columns), "tiny_case", chapter=5)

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
    belief = even_belief(s)
    tables = lookup_tables(s, belief[np.newaxis])
    red_balls = {"Weak team": s["red_min"], "Strong team": s["red_max"]}
    teams = list(red_balls)
    schedule = pd.DataFrame({"home_team": teams * 5, "away_team": teams[::-1] * 5})  # they take turns at home
    estimates = []
    for number in series:
        rng = np.random.default_rng(number)
        shots = pd.concat(
            pd.DataFrame(simulate_match(red_balls[home], red_balls[away], s, rng)).assign(match=match)
            for match, (home, away) in enumerate(schedule.to_numpy())
        )
        likelihoods = match_likelihoods(s, tables, shots)
        _, after = follow_skill(schedule, likelihoods, tables.match_urns, dict.fromkeys(teams, belief), sigma=0)
        after[1::2] = after[1::2, ::-1].copy()  # the weak team first, also when it plays away
        first = summarise(np.array([belief, belief]))
        estimates.append([first, *(summarise(beliefs) for beliefs in after)])
    return np.array(estimates)


if __name__ == "__main__":
    main()
