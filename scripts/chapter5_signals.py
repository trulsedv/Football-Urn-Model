"""Appendix B.5: one team plays ten seasons, and its points and expected points are compared with its true skill.

Every team's skill is constant through the first season. Through the next nine, the first team's skill rises and falls
twice, and the other teams' follow the season simulator's curves. Uses the rough-fit parameters. Writes the first team's
estimates and points to results/chapter5/signals.csv, and its place in every season's league to
results/chapter5/places.csv:

    uv run python -m scripts.chapter5_signals
"""

import numpy as np
import pandas as pd

from football_urn_model.simulate import load_parameters
from football_urn_model.simulate_league import play_schedule, round_robin, skill_curves
from scripts.chapter5_inference import lookup_table, match_likelihood, save_results
from scripts.chapter5_points import points_from_shots, points_per_team
from scripts.chapter5_season import follow_skill


def main() -> None:
    """Play the seasons, estimate every team's skill, and save the first team's results."""
    s = load_parameters("rough_fit")
    table = lookup_table(s)
    rng = np.random.default_rng(1)
    teams = [f"Team {number:02d}" for number in range(1, 21)]
    schedule = round_robin(teams, 10)

    true_skill = ten_seasons_of_skill(teams, s, rng)
    matches, shots = play_schedule(schedule, true_skill, s, rng)
    likelihoods = [
        match_likelihood(match["is_home"].to_numpy(), match["xg"].to_numpy(), table)
        for _, match in shots.groupby("game_id")
    ]
    estimates = follow_skill(schedule, likelihoods, s, table["match_urns"], 0.002)

    points = points_per_team(matches, true_skill, table["match_urns"], s)
    shot_points = points_from_shots(estimates, matches, shots, table["match_urns"], s)
    signals = estimates.merge(points, on=["team", "matches"], how="left")  # no points before the first match
    signals = signals.merge(shot_points, on=["team", "matches"], how="left")
    signals["round"] = (signals["matches"] - 1).clip(lower=0)
    signals = signals.merge(true_skill, on=["team", "round"]).rename(columns={"red_balls": "true"})

    save_results(signals[signals["team"].eq("Team 01")].drop(columns="round"), "signals")
    save_results(league_places(signals), "places")


def ten_seasons_of_skill(teams: list[str], s: dict[str, int], rng: np.random.Generator) -> pd.DataFrame:
    """Keep every team's skill constant through the first season, and let it change through the next nine.

    Parameters
    ----------
    teams : list
        The teams.
    s : dict
        The model parameters.
    rng : np.random.Generator
        The source of the other teams' curves.

    Returns
    -------
    pd.DataFrame
        One row per team and round: team, round, red_balls.

    """
    season, changing = 38, 9 * 38  # rounds
    curves = skill_curves(teams, changing, s, rng)

    # The first team goes between 1024 and 948 red balls, about 3rd and 17th place among the other teams.
    share_of_change = np.arange(1, changing + 1) / changing
    first_team = np.round(986 + 38 * np.sin(2 * 2 * np.pi * share_of_change)).astype(int)
    curves.loc[curves["team"].eq(teams[0]), "red_balls"] = first_team

    start = curves[curves["round"].eq(0)].copy()
    start.loc[start["team"].eq(teams[0]), "red_balls"] = 986
    first_season = [start.assign(round=round_number) for round_number in range(season)]
    curves["round"] += season
    return pd.concat([*first_season, curves], ignore_index=True)


def league_places(signals: pd.DataFrame) -> pd.DataFrame:
    """Find the first team's place in every season, by its points and by its true skill.

    Parameters
    ----------
    signals : pd.DataFrame
        Every team's points and true skill after each match.

    Returns
    -------
    pd.DataFrame
        One row per season: the points, the points the true skill would give on average, and the two places.

    """
    played = signals[signals["matches"] > 0]
    season = ((played["matches"] - 1) // 38 + 1).rename("season")
    by_season = played.groupby([season, "team"])
    totals = by_season.agg(points=("points", "sum"), skill_points=("skill_points", "sum"), true=("true", "mean"))
    places = totals.groupby("season")[["points", "true"]].rank(ascending=False, method="min").astype(int)
    totals[["place_by_points", "place_by_skill"]] = places
    return totals.xs("Team 01", level="team").drop(columns="true").reset_index()


if __name__ == "__main__":
    main()
