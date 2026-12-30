"""The nine groups of matches in appendix B, by the teams' combined strength and by which team is stronger.

Formulas, simulated matches and real matches are described by the same quantities, so that they can be compared.
"""

import numpy as np
import pandas as pd

from football_urn_model.data import final_points, load_seasons
from football_urn_model.mechanics import (
    central_moments,
    follow_goals,
    follow_shots,
    goal_moments,
    goal_probabilities,
    home_shot_probability,
    result_probabilities,
    shot_counts,
    xg_moments,
)


def example_matchups() -> dict[tuple[str, str], tuple[int, int]]:
    """List the nine matchups: the red balls in the two skill pools, for the example parameters.

    Returns
    -------
    dict
        (combined strength, home team) to (home red balls, away red balls).

    """
    return {
        ("Low", "Weaker"): (10, 16),
        ("Low", "Equal"): (13, 13),
        ("Low", "Stronger"): (16, 10),
        ("Middle", "Weaker"): (14, 20),
        ("Middle", "Equal"): (17, 17),
        ("Middle", "Stronger"): (20, 14),
        ("High", "Weaker"): (18, 24),
        ("High", "Equal"): (21, 21),
        ("High", "Stronger"): (24, 18),
    }


def moments_given_match_urns(s: dict[str, int], urns: np.ndarray) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Compute the moments of every quantity for every pair of match urns, as in appendix B.1.

    Parameters
    ----------
    s : dict
        The model parameters.
    urns : np.ndarray
        The numbers of red balls drawn into a match urn to compute for, the same for both teams.

    Returns
    -------
    dict
        For each quantity, how much each pair of match urns counts, and its mean, mean square and mean cube. A pair
        counts by the team's expected number of shots for the xG of a shot, and by 1 for the rest. The three values of
        "Result" are the probabilities of a home win, a draw and an away win.

    """
    home_shot = home_shot_probability(s, urns)
    pairs = np.where(np.isnan(home_shot[0]), 0.0, 1.0)  # leaves out pairs in which who shoots is never decided
    home_shot = np.nan_to_num(home_shot)
    xg = xg_moments(s, urns)
    home_goal, away_goal = goal_probabilities(home_shot, xg[:, :, 0])
    shots, share = follow_shots(s, home_shot, home_goal, away_goal)
    at_end = follow_goals(s, home_goal, away_goal)
    home_goals, away_goals = goal_moments(at_end)

    counts = shot_counts(s)
    powers = np.arange(len(counts)) ** np.arange(1, 4)[:, np.newaxis]
    of_shots = np.broadcast_to((powers @ counts)[:, np.newaxis, np.newaxis], share.shape)
    return {
        "N": (pairs, of_shots),
        "S": (pairs, share),
        "xG_H": team_xg(pairs * shots * home_shot, xg[0][[0, 1, 0]]),
        "xG_A": team_xg(pairs * shots * (1 - home_shot), xg[1][[0, 0, 1]]),
        "G_H": (pairs, home_goals),
        "G_A": (pairs, away_goals),
        "Result": (pairs, result_probabilities(at_end[0])),
    }


def team_xg(team_shots: np.ndarray, xg: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Average the xG of one team's shots over the game states.

    Parameters
    ----------
    team_shots : np.ndarray
        The team's expected number of shots in each game state, for every pair of match urns.
    xg : np.ndarray
        The mean, mean square and mean cube of its xG in each game state.

    Returns
    -------
    tuple
        The team's expected number of shots in the match, and the three moments.

    """
    all_shots = team_shots.sum(axis=0)
    sums = (team_shots[:, np.newaxis] * xg).sum(axis=0)
    return all_shots, np.divide(sums, all_shots, out=np.zeros_like(sums), where=all_shots > 0)


def average_over_match_urns(
    given_urns: dict[str, tuple[np.ndarray, np.ndarray]],
    weights: np.ndarray,
) -> dict[str, np.ndarray]:
    """Average every quantity over the pairs of match urns, as in appendix B.1.

    Parameters
    ----------
    given_urns : dict
        The result of `moments_given_match_urns`.
    weights : np.ndarray
        The probability of every pair of match urns.

    Returns
    -------
    dict
        Quantity to mean, standard deviation and skewness.

    """
    return {
        quantity: central_moments(weighted_average(given_urns[quantity][1], weights * given_urns[quantity][0]))
        for quantity in ("N", "S", "xG_H", "xG_A", "G_H", "G_A")
    }


def weighted_average(values: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Average values over the pairs of match urns.

    Parameters
    ----------
    values : np.ndarray
        The values, with the pairs of match urns as the last two axes.
    weights : np.ndarray
        How much each pair counts.

    Returns
    -------
    np.ndarray
        The averages.

    """
    return (values * weights).sum(axis=(-2, -1)) / weights.sum()


def matchup_rows(moments: dict[str, np.ndarray], strength: str, home_team: str) -> pd.DataFrame:
    """Lay out one matchup's values as rows of a column of the tables of appendix B.

    Parameters
    ----------
    moments : dict
        Quantity to mean, standard deviation and skewness.
    strength : str
        The teams' combined strength: "Low", "Middle" or "High".
    home_team : str
        The home team against the away team: "Weaker", "Equal" or "Stronger".

    Returns
    -------
    pd.DataFrame
        One row per quantity and statistic.

    """
    rows = pd.DataFrame(moments, index=["Mean", "Standard deviation", "Skewness"])
    rows = rows.rename_axis("statistic").reset_index()
    rows = rows.melt(id_vars="statistic", var_name="quantity")
    rows["strength"] = strength
    rows["home_team"] = home_team
    return rows[["quantity", "strength", "home_team", "statistic", "value"]]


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


def load_matches() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the training seasons, and put the matches in nine groups by the teams' final points.

    The matches are split in three by the two teams' summed points, and in three by the home team's points minus the
    away team's.

    Returns
    -------
    tuple
        All matches, with the teams' points (points_sum and points_difference) and their group (strength and
        home_team_is); and all shots, own goals included, with their match's group.

    """
    matches, shots = load_seasons(range(2014, 2024))
    for _, season in matches.groupby("season"):
        points = final_points(season)
        home_points, away_points = season["home_team"].map(points), season["away_team"].map(points)
        matches.loc[season.index, "points_sum"] = home_points + away_points
        matches.loc[season.index, "points_difference"] = home_points - away_points
    matches["strength"] = pd.qcut(matches["points_sum"], 3, labels=["Low", "Middle", "High"])
    matches["home_team_is"] = pd.qcut(matches["points_difference"], 3, labels=["Weaker", "Equal", "Stronger"])
    shots = shots.merge(matches[["game_id", "strength", "home_team_is"]], on="game_id")
    return matches, shots
