"""The nine matchups of appendix B.1 played many times by the simulator, with the example parameters.

Writes the Simulation column, results/chapter4/simulation.csv:

    uv run python -m scripts.chapter4_simulation
"""

from concurrent.futures import ProcessPoolExecutor
from itertools import batched

import numpy as np
import pandas as pd

from football_urn_model.mechanics import central_moments
from football_urn_model.simulate import load_parameters, simulate_match
from scripts.book import save_results
from scripts.chapter4_formulas import example_matchups, matchup_rows, result_rows


def main() -> None:
    """Play the matchups and save the Simulation column."""
    batches = 16  # batches of 2,500 matches for each matchup, 40,000 matches in all
    matchups = example_matchups()
    tasks = [(*red_balls, batch) for red_balls in matchups.values() for batch in range(batches)]
    with ProcessPoolExecutor() as pool:
        played = list(pool.map(play_batch, tasks))

    columns = []
    for (strength, home_team), matchup_batches in zip(matchups, batched(played, batches), strict=True):
        matches = np.concatenate(matchup_batches)
        moments = describe_matches(matches, strength, home_team)
        results = describe_results(matches, strength, home_team)
        columns.extend([moments, results])
    simulation = pd.concat(columns, ignore_index=True)

    save_results(simulation, "simulation", chapter=4)


def play_batch(task: tuple[int, int, int]) -> np.ndarray:
    """Play one matchup 2,500 times.

    Parameters
    ----------
    task : tuple
        The home and the away team's red balls, and the number of the batch. Together they seed the draws.

    Returns
    -------
    np.ndarray
        The sums of every match, from `match_sums`.

    """
    home_red, away_red, _ = task
    s = load_parameters("example")
    rng = np.random.default_rng(task)
    sums = []
    for _ in range(2_500):
        shots = simulate_match(home_red, away_red, s, rng)
        is_home = np.array([shot["is_home"] for shot in shots], dtype=bool)
        is_goal = np.array([shot["is_goal"] for shot in shots], dtype=bool)
        xg = np.array([shot["xg"] for shot in shots], dtype=float)
        home_goals = (is_goal & is_home).sum()
        away_goals = (is_goal & ~is_home).sum()
        sums.append(match_sums(is_home, xg, home_goals, away_goals))
    return np.array(sums)


def match_sums(is_home: np.ndarray, xg: np.ndarray, home_goals: int, away_goals: int) -> np.ndarray:
    """Sum up one match for every quantity of appendix B.1, so that matches can be pooled by adding their sums.

    Parameters
    ----------
    is_home : np.ndarray
        For each shot, whether the home team took it.
    xg : np.ndarray
        The xG of each shot.
    home_goals : int
        Goals of the home team.
    away_goals : int
        Goals of the away team.

    Returns
    -------
    np.ndarray
        One row per quantity (N, S, xG_H, xG_A, G_H, G_A): the number of values the match gives, and the sum of the
        values, of their squares and of their cubes. A match without shots gives no home share.

    """
    shots = len(xg)
    home_share = np.array([is_home.mean()]) if shots else np.array([])
    values = [np.array([shots]), home_share, xg[is_home], xg[~is_home], np.array([home_goals]), np.array([away_goals])]
    sums = [[len(v), v.sum(), (v**2).sum(), (v**3).sum()] for v in values]
    return np.array(sums, dtype=float)


def describe_matches(matches: np.ndarray, strength: str, home_team: str) -> pd.DataFrame:
    """Compute every quantity's mean, standard deviation and skewness over one matchup's matches, with standard errors.

    The standard error is how much the value varies when the matches are drawn again with replacement, 400 times.

    Parameters
    ----------
    matches : np.ndarray
        The result of `match_sums` for every match.
    strength : str
        The teams' combined strength: "Low", "Middle" or "High".
    home_team : str
        The home team against the away team: "Weaker", "Equal" or "Stronger".

    Returns
    -------
    pd.DataFrame
        One row per quantity and statistic, with its value and standard error.

    """
    rng = np.random.default_rng(1)
    redrawn = []
    for _ in range(400):
        drawn = rng.integers(len(matches), size=len(matches))
        times_drawn = np.bincount(drawn, minlength=len(matches))
        sums = np.tensordot(times_drawn, matches, axes=1)
        redrawn.append(pooled_moments(sums))
    standard_errors = np.std(redrawn, axis=0)
    values = pooled_moments(matches.sum(axis=0))

    quantities = ["N", "S", "xG_H", "xG_A", "G_H", "G_A"]
    rows = matchup_rows(dict(zip(quantities, values.T, strict=True)), strength, home_team)
    errors = matchup_rows(dict(zip(quantities, standard_errors.T, strict=True)), strength, home_team)
    rows["standard_error"] = errors["value"]
    return rows


def describe_results(matches: np.ndarray, strength: str, home_team: str) -> pd.DataFrame:
    """Compute how often one matchup's matches end in a home win, a draw and an away win, with standard errors.

    Parameters
    ----------
    matches : np.ndarray
        The result of `match_sums` for every match.
    strength : str
        The teams' combined strength: "Low", "Middle" or "High".
    home_team : str
        The home team against the away team: "Weaker", "Equal" or "Stronger".

    Returns
    -------
    pd.DataFrame
        One row per result, with its share of the matches and the standard error.

    """
    home_goals, away_goals = matches[:, 4, 1], matches[:, 5, 1]
    results = np.array([home_goals > away_goals, home_goals == away_goals, home_goals < away_goals])
    shares = results.mean(axis=1)
    rows = result_rows(shares, strength, home_team)
    rows["standard_error"] = np.sqrt(shares * (1 - shares) / len(matches))
    return rows


def pooled_moments(sums: np.ndarray) -> np.ndarray:
    """Compute the statistics of every quantity from sums over matches.

    Parameters
    ----------
    sums : np.ndarray
        One row per quantity, as in `match_sums`, added up over the matches.

    Returns
    -------
    np.ndarray
        Mean, standard deviation and skewness as rows, quantities as columns.

    """
    raw = sums[:, 1:] / sums[:, :1]
    return central_moments(raw.T)


if __name__ == "__main__":
    main()
