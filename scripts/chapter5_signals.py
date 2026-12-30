"""Appendix B.5: one team plays ten seasons, and its points and expected points are compared with its true skill.

Every team's skill is constant through the first season. Through the next nine, the first team's skill rises and falls
twice, and the other teams' follow the season simulator's curves. Uses the rough-fit parameters. Writes the first team's
estimates and points to results/chapter5/signals.csv, and its place in every season's league to
results/chapter5/places.csv, and the points that two levels of skill give, points_of_skill.csv:

    uv run python -m scripts.chapter5_signals
"""

import numpy as np
import pandas as pd

from football_urn_model.inference import lookup_tables, match_likelihoods
from football_urn_model.simulate import load_parameters
from football_urn_model.simulate_league import play_schedule, round_robin, skill_curves
from scripts.book import save_results
from scripts.chapter5_estimates import even_belief
from scripts.chapter5_points import points_from_shots, points_of_skill, points_per_team
from scripts.chapter5_season import estimate_skill


def main() -> None:
    """Play the seasons, estimate every team's skill, and save the first team's results."""
    s = load_parameters("rough_fit")
    rng = np.random.default_rng(1)
    teams = [f"Team {number:02d}" for number in range(1, 21)]
    schedule = round_robin(teams, 10)

    true_skill = ten_seasons_of_skill(teams, s, rng)
    matches, shots = play_schedule(schedule, true_skill, s, rng)
    estimates = estimate_from_shots(matches, shots, s)

    points = points_per_team(matches, true_skill, s)
    signals = estimates.merge(points, on=["team", "matches"], how="left")  # no points before the first match
    signals["round"] = (signals["matches"] - 1).clip(lower=0)
    signals = signals.merge(true_skill, on=["team", "round"]).rename(columns={"red_balls": "true"})
    save_results(league_places(signals), "places", chapter=5)

    of_first = signals[signals["team"].eq(teams[0])].drop(columns="round")
    shot_points = first_team_points_from_shots(matches, shots, estimates, s)
    save_results(of_first.merge(shot_points, on="matches", how="left"), "signals", chapter=5)

    save_results(points_of_two_levels(s), "points_of_skill", chapter=5)


def estimate_from_shots(matches: pd.DataFrame, shots: pd.DataFrame, s: dict[str, int]) -> pd.DataFrame:
    """Estimate every team's skill after each match.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches from `play_schedule`.
    shots : pd.DataFrame
        The shots from `play_schedule`.
    s : dict
        The model parameters.

    Returns
    -------
    pd.DataFrame
        The result of `estimate_skill`, without the match urns.

    """
    belief = even_belief(s)
    tables = lookup_tables(s, belief[np.newaxis])
    likelihoods = match_likelihoods(s, tables, shots.rename(columns={"game_id": "match"}))
    return estimate_skill(matches, likelihoods, tables, belief, 0.001).drop(columns="urn_red")


def points_of_two_levels(s: dict[str, int]) -> pd.DataFrame:
    """Compute the points per match that two levels of skill give against an average team, home and away.

    Parameters
    ----------
    s : dict
        The model parameters.

    Returns
    -------
    pd.DataFrame
        One row per level: red_balls and points.

    """
    middle = (s["red_min"] + s["red_max"]) // 2
    levels = np.array([middle - 40, middle + 40])
    average_team = np.full(2, middle)
    at_home, _ = points_of_skill(levels, average_team, s)
    _, away = points_of_skill(average_team, levels, s)
    return pd.DataFrame({"red_balls": levels, "points": (at_home + away) / 2})


def first_team_points_from_shots(
    matches: pd.DataFrame,
    shots: pd.DataFrame,
    estimates: pd.DataFrame,
    s: dict[str, int],
) -> pd.DataFrame:
    """Compute the points the first team could expect from the shots of its matches and the estimates before them.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches from `play_schedule`.
    shots : pd.DataFrame
        The shots from `play_schedule`.
    estimates : pd.DataFrame
        The result of `estimate_skill`.
    s : dict
        The model parameters.

    Returns
    -------
    pd.DataFrame
        One row per match: matches (how many the team has played, this one included) and shot_points.

    """
    is_home = matches["home_team"].eq("Team 01")
    played = matches[is_home | matches["away_team"].eq("Team 01")].copy()
    estimate = estimates.set_index(["team", "matches"])["middle"]
    for side in ("home", "away"):
        before_match = pd.MultiIndex.from_frame(played[[f"{side}_team", "round"]])
        played[f"{side}_estimate"] = estimate[before_match].to_numpy()
    of_home, of_away = points_from_shots(played, shots, s).T
    shot_points = np.where(is_home[played.index], of_home, of_away)
    return pd.DataFrame({"matches": played["round"] + 1, "shot_points": shot_points})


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

    # The first team goes from the middle almost to the ends of the range, and back again.
    middle, reach = (s["red_min"] + s["red_max"]) // 2, 0.4 * (s["red_max"] - s["red_min"])
    share_of_change = np.arange(1, changing + 1) / changing
    first_team = np.round(middle + reach * np.sin(2 * 2 * np.pi * share_of_change)).astype(int)
    curves.loc[curves["team"].eq(teams[0]), "red_balls"] = first_team

    start = curves[curves["round"].eq(0)].copy()
    start.loc[start["team"].eq(teams[0]), "red_balls"] = middle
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
