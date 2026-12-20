"""M2B: twenty teams play two seasons, and the inference follows their skill from the shots alone.

Uses the rough-fit parameters. In one case the skill is constant through the first season and follows the season
simulator's curves through the second. In the other it changes exactly as the inference assumes. Each case is played
100 times. Writes the share of true skills inside the 80% interval to results/chapter5/coverage.csv, and the estimates
and match urns of the first time to results/chapter5/season.csv:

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
    """Play the seasons, and save the first estimates and how good all the estimates are."""
    with ProcessPoolExecutor(max_workers=8) as pool:  # more workers only wait for each other's use of the memory
        played = list(pool.map(play_seasons, range(100)))
    estimates = pd.concat(played, ignore_index=True)

    in_figure = estimates["time"].eq(0) & estimates["skill"].eq("Curves") & estimates["sigma"].eq(0.002)
    save_results(estimates[in_figure], "season")

    estimates["inside"] = estimates["true"].between(estimates["low"], estimates["high"])
    estimates["width"] = estimates["high"] - estimates["low"]
    estimates["miss"] = (estimates["middle"] - estimates["true"]).abs()
    coverage = estimates.groupby(["skill", "sigma", "matches"])[["inside", "width", "miss"]].mean().reset_index()
    save_results(coverage, "coverage")


def play_seasons(time: int) -> pd.DataFrame:
    """Play two seasons with each way for skill to change, and estimate the skill with different assumed drifts.

    Parameters
    ----------
    time : int
        The number of this time, which seeds the draws.

    Returns
    -------
    pd.DataFrame
        The results of `follow_skill`, with the true skill, how it changes and the assumed drift.

    """
    s = load_parameters("rough_fit")
    table = lookup_table(s)
    rng = np.random.default_rng(time)
    teams = [f"Team {number:02d}" for number in range(1, 21)]
    schedule = round_robin(teams, 2)
    rounds = schedule["round"].max() + 1
    cases = [
        ("Curves", constant_then_curves(teams, rounds // 2, s, rng), [0.001, 0.002, 0.003]),
        ("As assumed", skill_as_assumed(teams, rounds, s, 0.002, rng), [0.002]),
    ]
    results = []
    for skill, true_skill, sigmas in cases:
        matches, shots = play_schedule(schedule, true_skill, s, rng)
        urns = match_urns_per_team(matches)
        likelihoods = [
            match_likelihood(match["is_home"].to_numpy(), match["xg"].to_numpy(), table)
            for _, match in shots.groupby("game_id")
        ]
        for sigma in sigmas:
            estimates = follow_skill(schedule, likelihoods, s, table["match_urns"], sigma)
            estimates["round"] = (estimates["matches"] - 1).clip(lower=0)
            estimates = estimates.merge(true_skill, on=["team", "round"])
            estimates = estimates.merge(urns, on=["team", "matches"], how="left")  # no match urn before the first match
            results.append(estimates.assign(time=time, skill=skill, sigma=sigma))
    result = pd.concat(results).rename(columns={"red_balls": "true"})
    return result[["time", "skill", "sigma", "team", "matches", "true", "urn_red", "low", "middle", "high"]]


def constant_then_curves(
    teams: list[str],
    season_rounds: int,
    s: dict[str, int],
    rng: np.random.Generator,
) -> pd.DataFrame:
    """Keep each team's skill constant through the first season, and let it follow a curve from there in the second.

    Parameters
    ----------
    teams : list
        The teams.
    season_rounds : int
        Rounds in one season.
    s : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    pd.DataFrame
        One row per team and round: team, round, red_balls.

    """
    second_season = skill_curves(teams, season_rounds, s, rng)
    start = second_season[second_season["round"] == 0]
    first_season = [start.assign(round=round_number) for round_number in range(season_rounds)]
    second_season["round"] += season_rounds
    return pd.concat([*first_season, second_season], ignore_index=True)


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
        Rounds in the two seasons.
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


def match_urns_per_team(matches: pd.DataFrame) -> pd.DataFrame:
    """List the red balls every team drew into its match urns.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches from `play_schedule`.

    Returns
    -------
    pd.DataFrame
        One row per team and match: team, matches (how many it has played, this one included) and urn_red.

    """
    home = matches[["round", "home_team", "home_urn_red"]].set_axis(["round", "team", "urn_red"], axis=1)
    away = matches[["round", "away_team", "away_urn_red"]].set_axis(["round", "team", "urn_red"], axis=1)
    urns = pd.concat([home, away])
    urns["matches"] = urns["round"] + 1
    return urns[["team", "matches", "urn_red"]]


def follow_skill(
    schedule: pd.DataFrame,
    likelihoods: list[np.ndarray],
    s: dict[str, int],
    match_urns: np.ndarray,
    sigma: float,
) -> pd.DataFrame:
    """Estimate every team's skill before its first match and after each match.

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
        One row per team and number of matches played: the middle and the 80% interval of the estimate.

    """
    teams = sorted(schedule["home_team"].unique())
    drift = drift_matrix(s["skill_pool_size"], sigma)
    beliefs = np.array([even_belief(s)] * len(teams))
    results = [summarise(beliefs)]
    for round_number in range(schedule["round"].max() + 1):
        matches = schedule[schedule["round"] == round_number]
        for match, home_team, away_team in zip(matches.index, matches["home_team"], matches["away_team"], strict=True):
            home, away = teams.index(home_team), teams.index(away_team)
            beliefs[[home, away]] = update(beliefs[home], beliefs[away], likelihoods[match], match_urns)
        results.append(summarise(beliefs))
        beliefs @= drift
    estimates = [
        pd.DataFrame(result, columns=["low", "middle", "high"]).assign(team=teams, matches=matches_played)
        for matches_played, result in enumerate(results)
    ]
    return pd.concat(estimates)


if __name__ == "__main__":
    main()
