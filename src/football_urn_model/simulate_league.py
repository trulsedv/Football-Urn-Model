"""Simulate a league of made-up teams whose skill changes over time, and store it in SQLite.

The matches are played by the rules of chapter 4, with simulate_match from simulate.py. Each team's red balls follow
its own sine curve over the rounds (section 4.1: skill changes only between matches). The database holds the same
matches and shots tables that real data will go into, plus the true red balls, which only simulated data has.
"""

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from football_urn_model.simulate import load_parameters, simulate_match


def main() -> None:
    """Play five seasons and store them."""
    settings = load_parameters("example")
    teams = [f"Team {number:02d}" for number in range(1, 21)]
    seasons = 5
    rng = np.random.default_rng(1)
    database = Path("output/simulated_league.sqlite")

    schedule = round_robin(teams, seasons)
    true_skill = skill_curves(teams, schedule["round"].max() + 1, settings, rng)
    matches, shots = play_schedule(schedule, true_skill, settings, rng)
    write_database(database, matches, shots, true_skill)

    goals_per_match = (matches["home_goals"] + matches["away_goals"]).mean()
    print(f"{len(matches)} matches, {len(shots) / len(matches):.2f} shots and {goals_per_match:.2f} goals per match")
    print(f"Written to {database}")


def round_robin(teams: list[str], seasons: int) -> pd.DataFrame:
    """Make a double round-robin per season by the circle method: every team plays once in every round.

    The first team stays put and the others rotate one place per round. The second half of a season repeats the
    first with home and away swapped. Rounds are numbered from 0 across all seasons.

    Parameters
    ----------
    teams : list
        The teams, an even number.
    seasons : int
        The number of seasons.

    Returns
    -------
    pd.DataFrame
        One row per match: game_id, round, home_team, away_team.

    """
    half_season = len(teams) - 1
    rows = []
    for season in range(seasons):
        for half in range(2):
            rotating = teams[1:]
            for round_in_half in range(half_season):
                lineup = [teams[0], *rotating]
                pairs = [(lineup[i], lineup[-1 - i]) for i in range(len(teams) // 2)]
                round_number = season * 2 * half_season + half * half_season + round_in_half
                rows.extend((round_number, *(pair if half == 0 else pair[::-1])) for pair in pairs)
                rotating = rotating[-1:] + rotating[:-1]
    schedule = pd.DataFrame(rows, columns=["round", "home_team", "away_team"])
    schedule.insert(0, "game_id", range(len(schedule)))
    return schedule


def skill_curves(teams: list[str], rounds: int, settings: dict[str, int], rng: np.random.Generator) -> pd.DataFrame:
    """Give each team red balls that follow its own sine curve over the rounds, rounded to whole balls.

    The centre of each curve is spread between red_min and red_max of the settings. The amplitude, period and phase
    are drawn per team.

    Parameters
    ----------
    teams : list
        The teams.
    rounds : int
        The number of rounds in all seasons.
    settings : dict
        The model parameters.
    rng : np.random.Generator
        The source of the curves.

    Returns
    -------
    pd.DataFrame
        One row per team and round: team, round, red_balls.

    """
    min_amplitude, max_amplitude = 1, 4  # red balls
    min_period, max_period = 38, 4 * 38  # rounds: from one season to four
    t = np.arange(rounds)
    rows = []
    for team in teams:
        centre = rng.uniform(settings["red_min"], settings["red_max"])
        amplitude = rng.uniform(min_amplitude, max_amplitude)
        period = rng.uniform(min_period, max_period)
        phase = rng.uniform(0, 2 * np.pi)
        red_balls = np.round(centre + amplitude * np.sin(2 * np.pi * t / period + phase)).astype(int)
        rows.append(pd.DataFrame({"team": team, "round": t, "red_balls": red_balls}))
    return pd.concat(rows, ignore_index=True)


def play_schedule(
    schedule: pd.DataFrame,
    true_skill: pd.DataFrame,
    settings: dict[str, int],
    rng: np.random.Generator,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Play every match with both teams' red balls in that round.

    Parameters
    ----------
    schedule : pd.DataFrame
        The matches: game_id, round, home_team, away_team.
    true_skill : pd.DataFrame
        One row per team and round: team, round, red_balls.
    settings : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    tuple
        The schedule with home_goals and away_goals, and one row per shot with the values of `simulate_match`.

    """
    red_balls = true_skill.set_index(["team", "round"])["red_balls"]
    rows = []
    for game_id, round_number, home_team, away_team in schedule.itertuples(index=False):
        home_red, away_red = red_balls[home_team, round_number], red_balls[away_team, round_number]
        match_shots = simulate_match(int(home_red), int(away_red), settings, rng)
        rows.extend({"game_id": game_id, **shot} for shot in match_shots)

    shots = pd.DataFrame(rows)
    goals = shots[shots["is_goal"]].groupby(["game_id", "is_home"]).size()
    matches = schedule.copy()
    matches["home_goals"] = [goals.get((game_id, True), 0) for game_id in matches["game_id"]]
    matches["away_goals"] = [goals.get((game_id, False), 0) for game_id in matches["game_id"]]
    return matches, shots


def write_database(path: Path, matches: pd.DataFrame, shots: pd.DataFrame, true_skill: pd.DataFrame) -> None:
    """Write the three tables to a SQLite database, replacing any earlier ones at the same path.

    Parameters
    ----------
    path : Path
        The database.
    matches : pd.DataFrame
        The matches from `play_schedule`.
    shots : pd.DataFrame
        The shots from `play_schedule`.
    true_skill : pd.DataFrame
        The red balls from `skill_curves`.

    """
    path.parent.mkdir(exist_ok=True)
    with sqlite3.connect(path) as connection:
        matches.to_sql("matches", connection, if_exists="replace", index=False)
        shots.to_sql("shots", connection, if_exists="replace", index=False)
        true_skill.to_sql("true_skill", connection, if_exists="replace", index=False)


if __name__ == "__main__":
    main()
