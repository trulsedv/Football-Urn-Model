"""Twenty teams play two seasons, and the inference follows their skill from the shots alone.

Uses the rough-fit parameters. In one case the skill is constant through the first season and follows the season
simulator's curves through the second. In the other it changes exactly as the inference assumes. Each case is played
100 times. Writes the share of true skills inside the 80% interval to results/chapter5/coverage.csv, and the estimates
and match urns of the first time to results/chapter5/season.csv:

    uv run python -m scripts.chapter5_season
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from football_urn_model.inference import Tables, drift, follow_skill, lookup_tables, match_likelihoods, summarise
from football_urn_model.simulate import load_parameters
from football_urn_model.simulate_league import play_schedule, round_robin, skill_curves
from scripts.book import save_results
from scripts.chapter5_estimates import even_belief


def main() -> None:
    """Play the seasons, and save the first estimates and how good all the estimates are."""
    with ProcessPoolExecutor(max_workers=10) as pool:
        played = list(pool.map(play_seasons, range(100)))
    estimates = pd.concat(played, ignore_index=True)

    in_figure = estimates["time"].eq(0) & estimates["skill"].eq("Curves") & estimates["sigma"].eq(0.001)
    save_results(estimates[in_figure], "season", chapter=5)

    save_results(coverage(estimates), "coverage", chapter=5)


def coverage(estimates: pd.DataFrame) -> pd.DataFrame:
    """Find how often the 80% interval holds the true skill, how wide it is, and how large the errors are.

    Parameters
    ----------
    estimates : pd.DataFrame
        The results of `play_seasons`.

    Returns
    -------
    pd.DataFrame
        One row per way for skill to change, assumed drift and number of matches played. inside is for the number of red
        balls, and inside_league for skill against the league average, where the average error of the league is taken
        away from every estimate. That error is shared_error.

    """
    estimates["inside"] = estimates["true"].between(estimates["low"], estimates["high"])
    estimates["error"] = estimates["middle"] - estimates["true"]
    shared = estimates.groupby(["time", "skill", "sigma", "matches"])["error"].transform("mean")
    estimates["inside_league"] = estimates["true"].between(estimates["low"] - shared, estimates["high"] - shared)
    estimates["shared_error"] = shared.abs()
    estimates["width"] = estimates["high"] - estimates["low"]
    values = ["inside", "inside_league", "width", "error", "shared_error"]
    return estimates.groupby(["skill", "sigma", "matches"])[values].mean().reset_index()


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
    rng = np.random.default_rng(time)
    teams = [f"Team {number:02d}" for number in range(1, 21)]
    schedule = round_robin(teams, 2)
    rounds = schedule["round"].max() + 1
    cases = [
        ("Curves", constant_then_curves(teams, rounds // 2, s, rng), [0.0005, 0.001, 0.0015]),
        ("As assumed", skill_as_assumed(teams, rounds, even_belief(s), 0.001, rng), [0.001]),
    ]
    results = []
    for skill, true_skill, sigmas in cases:
        matches, shots = play_schedule(schedule, true_skill, s, rng)
        tables = lookup_tables(s, even_belief(s)[np.newaxis])
        likelihoods = match_likelihoods(s, tables, shots.rename(columns={"game_id": "match"}))
        for sigma in sigmas:
            estimates = estimate_skill(matches, likelihoods, tables, even_belief(s), sigma)
            results.append(add_truth(estimates, true_skill).assign(time=time, skill=skill, sigma=sigma))
    return pd.concat(results)[["time", "skill", "sigma", "team", "matches", "true", "urn_red", "low", "middle", "high"]]


def add_truth(estimates: pd.DataFrame, true_skill: pd.DataFrame) -> pd.DataFrame:
    """Put the true skill next to each estimate.

    Parameters
    ----------
    estimates : pd.DataFrame
        The result of `estimate_skill`.
    true_skill : pd.DataFrame
        One row per team and round: team, round, red_balls.

    Returns
    -------
    pd.DataFrame
        The estimates with the column true, the red balls in the match the estimate follows. Before the first match, it
        is the red balls in the first.

    """
    estimates = estimates.assign(round=(estimates["matches"] - 1).clip(lower=0))
    return estimates.merge(true_skill, on=["team", "round"]).rename(columns={"red_balls": "true"})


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
    belief: np.ndarray,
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
    belief : np.ndarray
        The starting belief about every team, the probability of each m_s.
    sigma : float
        The standard deviation of the change between matches, as a share of the skill pool.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    pd.DataFrame
        One row per team and round: team, round, red_balls.

    """
    levels = len(belief)
    is_level = np.eye(levels)
    rows = []
    for team in teams:
        red_balls = rng.choice(levels, p=belief)
        for round_number in range(rounds):
            rows.append([team, round_number, red_balls])
            red_balls = rng.choice(levels, p=drift(is_level[red_balls], sigma))
    return pd.DataFrame(rows, columns=["team", "round", "red_balls"])


def estimate_skill(
    matches: pd.DataFrame,
    likelihoods: np.ndarray,
    tables: Tables,
    belief: np.ndarray,
    sigma: float,
) -> pd.DataFrame:
    """Estimate every team's skill before its first match and after each match.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches from `play_schedule`.
    likelihoods : np.ndarray
        The result of `match_likelihoods`.
    tables : Tables
        The result of `lookup_tables`.
    belief : np.ndarray
        The first belief about every team.
    sigma : float
        The assumed drift between matches, as a share of the skill pool.

    Returns
    -------
    pd.DataFrame
        One row per team and number of matches played: team, matches, the 80% interval (low, high) and middle of the
        estimate, and urn_red, the red balls in the last match urn.

    """
    teams = sorted(matches["home_team"].unique())
    _, after = follow_skill(matches, likelihoods, tables.match_urns, dict.fromkeys(teams, belief), sigma)

    columns = ["low", "middle", "high"]
    first = pd.DataFrame(summarise(np.array([belief] * len(teams))), columns=columns)
    first = first.assign(team=teams, matches=0)
    estimates = [first]
    for number, side in enumerate(("home", "away")):
        of_side = pd.DataFrame(summarise(after[:, number]), columns=columns)
        played = matches["round"] + 1
        estimates.append(
            of_side.assign(team=matches[f"{side}_team"], matches=played, urn_red=matches[f"{side}_urn_red"]),
        )
    return pd.concat(estimates, ignore_index=True).sort_values(["matches", "team"], ignore_index=True)


if __name__ == "__main__":
    main()
