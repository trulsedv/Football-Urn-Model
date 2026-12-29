"""M1C: the quantities of appendix B.4 in three Premier League seasons, with the matches in nine groups.

Writes the Premier League column, results/chapter4/premier_league.csv, and what each group holds,
results/chapter4/groups.csv. How the shots are spread over ranges of xG goes to results/chapter4/xg_ranges.csv:

    uv run python -m scripts.chapter4_premier_league
"""

from collections.abc import Callable

import numpy as np
import pandas as pd

from football_urn_model.data import load_season
from scripts.chapter4_formulas import example_matchups, save_column
from scripts.chapter4_simulation import describe_matches, match_sums


def main() -> None:
    """Group the matches, and save the Premier League column and a description of the groups."""
    matches, shots = load_matches(("2023", "2024", "2025"))
    shots = shots[shots["result"] != "Own Goal"]
    columns, groups = [], []
    for strength, home_team in example_matchups():
        in_group = matches["strength"].eq(strength) & matches["home_team_is"].eq(home_team)
        group = matches[in_group]
        sums = real_match_sums(group, shots)
        columns.append(describe_matches(sums, strength, home_team))
        groups.append(describe_group(group, strength, home_team))

    save_column(pd.concat(columns, ignore_index=True), "premier_league")
    save_column(pd.DataFrame(groups), "groups")
    save_column(xg_ranges(shots), "xg_ranges")
    print_totals(matches, shots)


def load_matches(seasons: tuple[str, ...], load: Callable = load_season) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the matches of some seasons, and put them in nine groups by the teams' final points.

    Understat names a season by its first year. The matches are split in three by the two teams' summed points, and in
    three by the home team's points minus the away team's.

    Parameters
    ----------
    seasons : tuple
        The first year of every season.
    load : Callable
        The function that loads one season: `load_season`, or `load_archived_season` while Understat is down.

    Returns
    -------
    tuple
        All matches, with their group in the columns strength and home_team_is; and all shots, own goals included.

    """
    loaded = [load(season) for season in seasons]
    matches = pd.concat([schedule for schedule, _ in loaded], ignore_index=True)
    shots = pd.concat([season_shots for _, season_shots in loaded], ignore_index=True)
    matches["strength"] = pd.qcut(matches["points_sum"], 3, labels=["Low", "Middle", "High"])
    matches["home_team_is"] = pd.qcut(matches["d"], 3, labels=["Weaker", "Equal", "Stronger"])
    return matches, shots


def real_match_sums(group: pd.DataFrame, shots: pd.DataFrame) -> np.ndarray:
    """Sum up every match of a group.

    Parameters
    ----------
    group : pd.DataFrame
        The matches.
    shots : pd.DataFrame
        All shots.

    Returns
    -------
    np.ndarray
        The result of `match_sums` for every match. Goals are the match result's, so they include own goals.

    """
    shots_of_match = dict(list(shots.groupby("game_id")))
    sums = []
    for match in group.to_dict("records"):
        match_shots = shots_of_match[match["game_id"]]
        is_home = match_shots["team_id"].eq(match["home_team_id"]).to_numpy(dtype=bool)
        xg = match_shots["xg"].to_numpy(dtype=float)
        sums.append(match_sums(is_home, xg, match["home_goals"], match["away_goals"]))
    return np.array(sums)


def describe_group(group: pd.DataFrame, strength: str, home_team: str) -> dict[str, str | float]:
    """Describe which matches a group holds.

    Parameters
    ----------
    group : pd.DataFrame
        The matches.
    strength : str
        The teams' combined strength: "Low", "Middle" or "High".
    home_team : str
        The home team against the away team: "Weaker", "Equal" or "Stronger".

    Returns
    -------
    dict
        The number of matches, the range of the summed points and of the difference, and each side's mean points.

    """
    return {
        "strength": strength,
        "home_team": home_team,
        "matches": len(group),
        "sum_low": group["points_sum"].min(),
        "sum_high": group["points_sum"].max(),
        "difference_low": group["d"].min(),
        "difference_high": group["d"].max(),
        "home_points": (group["points_sum"] + group["d"]).mean() / 2,
        "away_points": (group["points_sum"] - group["d"]).mean() / 2,
    }


def xg_ranges(shots: pd.DataFrame) -> pd.DataFrame:
    """Compute the share of the shots in ten ranges of xG, with standard errors.

    Parameters
    ----------
    shots : pd.DataFrame
        All shots except own goals.

    Returns
    -------
    pd.DataFrame
        One row per range: its lowest and highest xG in hundredths, the share of the shots and its standard error.

    """
    edges = [0, 5, 10, 15, 20, 30, 40, 50, 60, 70, 101]
    hundredths = (100 * shots["xg"].astype(float)).round()
    ranges = pd.cut(hundredths, edges, right=False, labels=False)
    counts = pd.crosstab(shots["game_id"], ranges).to_numpy()

    # Shots in the same match are not independent, so the standard error is computed from whole matches.
    shots_per_match = counts.sum(axis=1, keepdims=True)
    shares = counts.sum(axis=0) / counts.sum()
    misses = counts - shares * shots_per_match
    standard_errors = np.sqrt((misses**2).sum(axis=0)) / counts.sum()
    highest = [edge - 1 for edge in edges[1:]]
    return pd.DataFrame({"low": edges[:-1], "high": highest, "share": shares, "standard_error": standard_errors})


def print_totals(matches: pd.DataFrame, shots: pd.DataFrame) -> None:
    """Print each season's xG against its goals.

    Luck is the standard deviation of the goals if every shot's xG were its true chance of scoring.

    Parameters
    ----------
    matches : pd.DataFrame
        All matches.
    shots : pd.DataFrame
        All shots except own goals.

    """
    shots = shots.assign(is_goal=shots["result"].eq("Goal").astype(int), xg=shots["xg"].astype(float))
    shots["goal_variance"] = shots["xg"] * (1 - shots["xg"])
    by_season = shots.groupby("season")
    totals = by_season.agg(shots=("xg", "size"), xg=("xg", "sum"), goals_from_shots=("is_goal", "sum"))
    totals["luck"] = np.sqrt(by_season["goal_variance"].sum())
    goals = matches["home_goals"] + matches["away_goals"]
    totals["goals_with_own_goals"] = goals.groupby(matches["season"]).sum()
    print(totals.to_string(float_format="%.0f"))


if __name__ == "__main__":
    main()
