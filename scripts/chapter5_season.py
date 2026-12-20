"""M2B: twenty teams whose skill changes play a season, and the inference follows their skill from the shots alone.

Uses the rough-fit parameters. In 100 seasons the skill follows the season simulator's curves, and in 100 it changes
exactly as the inference assumes. Writes every season's share of true skills inside the 80% interval to
results/chapter5/coverage.csv, and the first season's estimates to results/chapter5/season.csv:

    uv run python -m scripts.chapter5_season
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from football_urn_model.simulate import load_parameters
from football_urn_model.simulate_league import play_schedule, round_robin, skill_curves
from scripts.chapter5_inference import (
    drift_matrix,
    even_belief,
    lookup_table,
    match_likelihood,
    save_results,
    summarise,
    update,
)


def main() -> None:
    """Play the seasons, and save the first one's estimates and how good all the estimates are."""
    with ProcessPoolExecutor(max_workers=8) as pool:  # more workers only wait for each other's use of the memory
        seasons = list(pool.map(play_season, range(100)))
    estimates = pd.concat(seasons, ignore_index=True)

    in_figure = estimates["season"].eq(0) & estimates["skill"].eq("Curves") & estimates["sigma"].eq(0.002)
    save_results(estimates[in_figure], "season")

    estimates["inside"] = estimates["true"].between(estimates["low"], estimates["high"])
    estimates["width"] = estimates["high"] - estimates["low"]
    estimates["miss"] = (estimates["middle"] - estimates["true"]).abs()
    coverage = estimates.groupby(["skill", "sigma", "matches"])[["inside", "width", "miss"]].mean().reset_index()
    save_results(coverage, "coverage")


def play_season(season: int) -> pd.DataFrame:
    """Play one season with each way for skill to change, and estimate the skill with different assumed drifts.

    Parameters
    ----------
    season : int
        The season's number, which seeds the draws.

    Returns
    -------
    pd.DataFrame
        The results of `follow_skill`, with the season, how skill changes and the assumed drift.

    """
    s = load_parameters("rough_fit")
    table = lookup_table(s)
    rng = np.random.default_rng(season)
    teams = [f"Team {number:02d}" for number in range(1, 21)]
    schedule = round_robin(teams, 1)
    rounds = schedule["round"].max() + 1
    cases = [
        ("Curves", skill_curves(teams, rounds, s, rng), [0.001, 0.002, 0.003]),
        ("As assumed", skill_as_assumed(teams, rounds, s, 0.002, rng), [0.002]),
    ]
    results = []
    for skill, true_skill, sigmas in cases:
        _, shots = play_schedule(schedule, true_skill, s, rng)
        likelihoods = [
            match_likelihood(match["is_home"].to_numpy(), match["xg"].to_numpy(), table)
            for _, match in shots.groupby("game_id")
        ]
        for sigma in sigmas:
            estimates = follow_skill(schedule, likelihoods, s, table["match_urns"], sigma)
            estimates = estimates.merge(true_skill, on=["team", "round"])
            results.append(estimates.assign(season=season, skill=skill, sigma=sigma))
    result = pd.concat(results).rename(columns={"red_balls": "true"})
    result["matches"] = result["round"] + 1
    return result[["season", "skill", "sigma", "team", "matches", "true", "low", "middle", "high"]]


def skill_as_assumed(
    teams: list[str],
    rounds: int,
    s: dict[str, int],
    sigma: float,
    rng: np.random.Generator,
) -> pd.DataFrame:
    """Draw each team's skill from the starting belief, and change it between matches by the drift of section 5.7.

    Parameters
    ----------
    teams : list
        The teams.
    rounds : int
        Rounds in the season.
    s : dict
        The model parameters.
    sigma : float
        The standard deviation of the change between matches, as a share of the skill pool.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    pd.DataFrame
        One row per team and round: team, round, red_balls.

    """
    levels = s["skill_pool_size"] + 1
    drift = drift_matrix(s["skill_pool_size"], sigma)
    rows = []
    for team in teams:
        red_balls = rng.choice(levels, p=even_belief(s))
        for round_number in range(rounds):
            rows.append([team, round_number, red_balls])
            red_balls = rng.choice(levels, p=drift[red_balls])
    return pd.DataFrame(rows, columns=["team", "round", "red_balls"])


def follow_skill(
    schedule: pd.DataFrame,
    likelihoods: list[np.ndarray],
    s: dict[str, int],
    match_urns: np.ndarray,
    sigma: float,
) -> pd.DataFrame:
    """Estimate every team's skill after each of its matches.

    Parameters
    ----------
    schedule : pd.DataFrame
        The matches, in the order they are played.
    likelihoods : list
        The result of `match_likelihood` for every match.
    s : dict
        The model parameters.
    match_urns : np.ndarray
        The probability of each m_u for each m_s, from `lookup_table`.
    sigma : float
        The assumed drift between matches, as a share of the skill pool.

    Returns
    -------
    pd.DataFrame
        One row per team and round: the middle and the 80% interval of the estimate.

    """
    teams = sorted(schedule["home_team"].unique())
    drift = drift_matrix(s["skill_pool_size"], sigma)
    beliefs = np.array([even_belief(s)] * len(teams))
    results = []
    for round_number in range(schedule["round"].max() + 1):
        matches = schedule[schedule["round"] == round_number]
        for match, home_team, away_team in zip(matches.index, matches["home_team"], matches["away_team"], strict=True):
            home, away = teams.index(home_team), teams.index(away_team)
            beliefs[[home, away]] = update(beliefs[home], beliefs[away], likelihoods[match], match_urns)
        estimates = pd.DataFrame(summarise(beliefs), columns=["low", "middle", "high"])
        results.append(estimates.assign(team=teams, round=round_number))
        beliefs @= drift
    return pd.concat(results)


if __name__ == "__main__":
    main()
