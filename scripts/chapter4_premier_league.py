"""The quantities of appendix B.1 in the training seasons, 2014/15 to 2023/24, with the matches in nine groups.

Writes the Premier League column, results/chapter4/premier_league.csv, and what each group holds,
results/chapter4/groups.csv. How the shots are spread over ranges of xG goes to results/chapter4/xg_ranges.csv:

    uv run python -m scripts.chapter4_premier_league
"""

import numpy as np
import pandas as pd

from football_urn_model.data import final_points, load_seasons
from scripts.book import save_results
from scripts.chapter4_formulas import example_matchups
from scripts.chapter4_simulation import describe_matches, match_sums


def main() -> None:
    """Group the matches, and save the Premier League column and a description of the groups."""
    matches, shots = load_matches()
    shots = shots[~shots["is_own_goal"]]
    columns, groups = [], []
    for strength, home_team in example_matchups():
        in_group = matches["strength"].eq(strength) & matches["home_team_is"].eq(home_team)
        group = matches[in_group]
        sums = real_match_sums(group, shots)
        columns.append(describe_matches(sums, strength, home_team))
        groups.append(describe_group(group, strength, home_team))

    save_results(pd.concat(columns, ignore_index=True), "premier_league", chapter=4)
    save_results(pd.DataFrame(groups), "groups", chapter=4)
    save_results(xg_ranges(shots), "xg_ranges", chapter=4)


def load_matches() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the training seasons, and put the matches in nine groups by the teams' final points.

    The matches are split in three by the two teams' summed points, and in three by the home team's points minus the
    away team's.

    Returns
    -------
    tuple
        All matches, with the teams' points (points_sum and points_difference), their points scaled from 0 for the
        lowest to 1 for the highest team of the season (home_scaled and away_scaled), and their group (strength and
        home_team_is); and all shots, own goals included, with their match's group.

    """
    matches, shots = load_seasons(range(2014, 2024))
    for _, season in matches.groupby("season"):
        points = final_points(season)
        scaled = (points - points.min()) / (points.max() - points.min())
        home_points, away_points = season["home_team"].map(points), season["away_team"].map(points)
        matches.loc[season.index, "points_sum"] = home_points + away_points
        matches.loc[season.index, "points_difference"] = home_points - away_points
        matches.loc[season.index, "home_scaled"] = season["home_team"].map(scaled)
        matches.loc[season.index, "away_scaled"] = season["away_team"].map(scaled)
    matches["strength"] = pd.qcut(matches["points_sum"], 3, labels=["Low", "Middle", "High"])
    matches["home_team_is"] = pd.qcut(matches["points_difference"], 3, labels=["Weaker", "Equal", "Stronger"])
    shots = shots.merge(matches[["game_id", "strength", "home_team_is"]], on="game_id")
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
        is_home, xg = match_shots["is_home"].to_numpy(), match_shots["xg"].to_numpy()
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
        The number of matches, the range of the summed points and of the difference.

    """
    return {
        "strength": strength,
        "home_team": home_team,
        "matches": len(group),
        "sum_low": group["points_sum"].min(),
        "sum_high": group["points_sum"].max(),
        "difference_low": group["points_difference"].min(),
        "difference_high": group["points_difference"].max(),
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
    hundredths = (100 * shots["xg"]).round()
    ranges = pd.cut(hundredths, edges, right=False, labels=False)
    counts = pd.crosstab(shots["game_id"], ranges).to_numpy()

    # Shots in the same match are not independent, so the standard error is computed from whole matches.
    shots_per_match = counts.sum(axis=1, keepdims=True)
    shares = counts.sum(axis=0) / counts.sum()
    misses = counts - shares * shots_per_match
    standard_errors = np.sqrt((misses**2).sum(axis=0)) / counts.sum()
    highest = [edge - 1 for edge in edges[1:]]
    return pd.DataFrame({"low": edges[:-1], "high": highest, "share": shares, "standard_error": standard_errors})


if __name__ == "__main__":
    main()
