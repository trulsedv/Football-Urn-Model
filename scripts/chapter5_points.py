"""Appendix B.5: every team's points, and the points expected from its true skill, its match urns and its shots.

Used by chapter5_signals.
"""

from math import factorial

import numpy as np
import pandas as pd

from scripts.chapter4_formulas import moments_given_match_urns, result_given_match_urns


def points_per_team(
    matches: pd.DataFrame,
    true_skill: pd.DataFrame,
    match_urns: np.ndarray,
    s: dict[str, int],
) -> pd.DataFrame:
    """List every team's points in each match, and the points expected before the first shot (section 6.4).

    Parameters
    ----------
    matches : pd.DataFrame
        The matches from `play_schedule`.
    true_skill : pd.DataFrame
        One row per team and round: team, round, red_balls.
    match_urns : np.ndarray
        The probability of each m_u for each m_s, from `lookup_table`.
    s : dict
        The model parameters.

    Returns
    -------
    pd.DataFrame
        One row per team and match: team, matches (how many it has played, this one included), points, urn_points
        (expected when both match urns are known) and skill_points (expected when both skill pools are known).

    """
    # The average points for every pair of match urns, with the home team's m_u as rows and the away team's as columns.
    home_win, draw, away_win = result_given_match_urns(moments_given_match_urns(s), s["rounds"])
    average_points = {"home": 3 * home_win + draw, "away": 3 * away_win + draw}

    # The probability of each match urn, for the two teams of every match.
    red_balls = true_skill.set_index(["team", "round"])["red_balls"]
    home_urns = match_urns[red_balls[pd.MultiIndex.from_frame(matches[["home_team", "round"]])]]
    away_urns = match_urns[red_balls[pd.MultiIndex.from_frame(matches[["away_team", "round"]])]]

    goals_ahead = {"home": matches["home_goals"] - matches["away_goals"]}
    goals_ahead["away"] = -goals_ahead["home"]
    teams = []
    for side in ("home", "away"):
        points = 3 * (goals_ahead[side] > 0) + (goals_ahead[side] == 0)
        urn_points = average_points[side][matches["home_urn_red"], matches["away_urn_red"]]
        skill_points = ((home_urns @ average_points[side]) * away_urns).sum(axis=1)
        team = pd.DataFrame({"team": matches[f"{side}_team"], "matches": matches["round"] + 1, "points": points})
        teams.append(team.assign(urn_points=urn_points, skill_points=skill_points))
    return pd.concat(teams)


def points_from_shots(
    estimates: pd.DataFrame,
    matches: pd.DataFrame,
    shots: pd.DataFrame,
    match_urns: np.ndarray,
    s: dict[str, int],
) -> pd.DataFrame:
    """List the points every team could expect from the shots of each match and the skill estimated before it.

    Parameters
    ----------
    estimates : pd.DataFrame
        The results of `follow_skill`.
    matches : pd.DataFrame
        The matches from `play_schedule`.
    shots : pd.DataFrame
        The shots from `play_schedule`.
    match_urns : np.ndarray
        The probability of each m_u for each m_s, from `lookup_table`.
    s : dict
        The model parameters.

    Returns
    -------
    pd.DataFrame
        One row per team and match: team, matches (how many it has played, this one included) and shot_points.

    """
    given_urns = moments_given_match_urns(s)
    home_goals, away_goals = given_urns["G_H"][1][0], given_urns["G_A"][1][0]
    estimate = estimates.set_index(["team", "matches"])["middle"]
    shots_of_match = dict(list(shots.groupby("game_id")))
    rows = []
    for game_id, played, home_team, away_team in matches[["game_id", "round", "home_team", "away_team"]].to_numpy():
        home_urn = match_urns[estimate[home_team, played]]
        away_urn = match_urns[estimate[away_team, played]]
        goals_per_match = home_urn @ home_goals @ away_urn, home_urn @ away_goals @ away_urn
        home_points, away_points = follow_shots(shots_of_match[game_id], goals_per_match, s["rounds"])
        rows += [[home_team, played + 1, home_points], [away_team, played + 1, away_points]]
    return pd.DataFrame(rows, columns=["team", "matches", "shot_points"])


def follow_shots(shots: pd.DataFrame, goals_per_match: tuple[float, float], rounds: int) -> np.ndarray:
    """Follow the real match shot by shot, and let it branch off where a shot could have ended the other way.

    Parameters
    ----------
    shots : pd.DataFrame
        The shots of one match, in the order they were taken.
    goals_per_match : tuple
        The goals the home and the away team are expected to score in a whole match, from their estimated skill.
    rounds : int
        Rounds per match.

    Returns
    -------
    np.ndarray
        The expected points of the home and the away team.

    """
    points = np.zeros(2)
    real_branch = 1.0  # the probability that every shot so far ends as it really did
    goals_ahead = 0
    for match_round, is_home, xg, is_goal in shots[["match_round", "is_home", "xg", "is_goal"]].to_numpy():
        goal = 1 if is_home else -1
        share_left = (rounds - match_round) / rounds
        if is_goal:
            points += real_branch * (1 - xg) * expected_points(goals_ahead, goals_per_match, share_left)
            real_branch *= xg
            goals_ahead += goal
        else:
            points += real_branch * xg * expected_points(goals_ahead + goal, goals_per_match, share_left)
            real_branch *= 1 - xg
    return points + real_branch * expected_points(goals_ahead, goals_per_match, 0)


def expected_points(goals_ahead: int, goals_per_match: tuple[float, float], share_left: float) -> np.ndarray:
    """Compute the points two teams can expect from the score and the time left, with Poisson-distributed goals.

    Parameters
    ----------
    goals_ahead : int
        The home team's goals so far minus the away team's.
    goals_per_match : tuple
        The goals the home and the away team are expected to score in a whole match.
    share_left : float
        The share of the match that is left.

    Returns
    -------
    np.ndarray
        The expected points of the home and the away team.

    """
    goals = np.arange(16)
    ways = np.array([factorial(number) for number in goals])
    home, away = [np.exp(-mean * share_left) * (mean * share_left) ** goals / ways for mean in goals_per_match]
    probability = np.outer(home, away)
    difference = goals_ahead + np.subtract.outer(goals, goals)
    home_win, draw, away_win = [
        probability[result].sum() for result in (difference > 0, difference == 0, difference < 0)
    ]
    return np.array([3 * home_win + draw, 3 * away_win + draw])
