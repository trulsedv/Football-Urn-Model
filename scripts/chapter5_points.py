"""Appendix B.5: every team's points, and the points expected from its true skill, its match urns and its shots.

Used by chapter5_signals.
"""

import numpy as np
import pandas as pd

from football_urn_model.mechanics import (
    follow_goals,
    goal_probabilities,
    home_shot_probability,
    hypergeometric,
    result_probabilities,
    xg_moments,
)


def points_per_team(matches: pd.DataFrame, true_skill: pd.DataFrame, s: dict[str, int]) -> pd.DataFrame:
    """List every team's points in each match, and the points expected before the first shot.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches from `play_schedule`.
    true_skill : pd.DataFrame
        One row per team and round: team, round, red_balls.
    s : dict
        The model parameters.

    Returns
    -------
    pd.DataFrame
        One row per team and match: team, matches (how many it has played, this one included), points, urn_points
        (expected when both match urns are known) and skill_points (expected when both skill pools are known).

    """
    red_balls = true_skill.set_index(["team", "round"])["red_balls"]
    home_skill = red_balls[pd.MultiIndex.from_frame(matches[["home_team", "round"]])].to_numpy()
    away_skill = red_balls[pd.MultiIndex.from_frame(matches[["away_team", "round"]])].to_numpy()
    goals_ahead = {"home": matches["home_goals"] - matches["away_goals"]}
    goals_ahead["away"] = -goals_ahead["home"]

    urns = np.arange(s["match_urn_size"] + 1)
    drawn = matches[["home_urn_red", "away_urn_red"]].to_numpy()
    first, last = drawn.min(), drawn.max()
    of_urns = average_points(urns[first : last + 1], s)
    of_skill = points_of_skill(home_skill, away_skill, s)
    teams = []
    for number, side in enumerate(("home", "away")):
        points = 3 * (goals_ahead[side] > 0) + (goals_ahead[side] == 0)
        urn_points = of_urns[number][matches["home_urn_red"] - first, matches["away_urn_red"] - first]
        team = pd.DataFrame({"team": matches[f"{side}_team"], "matches": matches["round"] + 1, "points": points})
        teams.append(team.assign(urn_points=urn_points, skill_points=of_skill[number]))
    return pd.concat(teams)


def average_points(urns: np.ndarray, s: dict[str, int]) -> np.ndarray:
    """Compute the points both teams can expect for every pair of match urns, by the formulas of section 4.8.

    Parameters
    ----------
    urns : np.ndarray
        The numbers of red balls in a match urn.
    s : dict
        The model parameters.

    Returns
    -------
    np.ndarray
        The points by team (home, away), home m_u and away m_u.

    """
    at_end = follow_goals(s, *goal_chances(urns, s))
    home_win, draw, away_win = result_probabilities(at_end[0])
    return np.stack([3 * home_win + draw, 3 * away_win + draw])


def goal_chances(urns: np.ndarray, s: dict[str, int]) -> tuple[np.ndarray, np.ndarray]:
    """Compute the probability that the next shot is a home goal, and that it is an away goal.

    Parameters
    ----------
    urns : np.ndarray
        The numbers of red balls in a match urn.
    s : dict
        The model parameters.

    Returns
    -------
    tuple
        The two probabilities, each for every game state, home m_u and away m_u.

    """
    return goal_probabilities(home_shot_probability(s, urns), xg_moments(s, urns)[:, :, 0])


def points_of_skill(home_skill: np.ndarray, away_skill: np.ndarray, s: dict[str, int]) -> np.ndarray:
    """Compute the points both teams can expect when their skill is known.

    Parameters
    ----------
    home_skill : np.ndarray
        The red balls in the home team's skill pool, for each match.
    away_skill : np.ndarray
        The same for the away team.
    s : dict
        The model parameters.

    Returns
    -------
    np.ndarray
        The points by team (home, away) and match.

    """
    urns, home_urns, away_urns = match_urn_probabilities(home_skill, away_skill, s)
    return np.stack([((home_urns @ points) * away_urns).sum(axis=1) for points in average_points(urns, s)])


def match_urn_probabilities(
    home_skill: np.ndarray,
    away_skill: np.ndarray,
    s: dict[str, int],
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute the probability of each match urn for the teams of every match.

    Parameters
    ----------
    home_skill : np.ndarray
        The red balls in the home team's skill pool, for each match.
    away_skill : np.ndarray
        The same for the away team.
    s : dict
        The model parameters.

    Returns
    -------
    tuple
        The numbers of red balls that can be drawn, and the probability of each of them (column) for the home and for
        the away team of every match (row).

    """
    pool, size = s["skill_pool_size"], s["match_urn_size"]
    home_urns, away_urns = hypergeometric(home_skill, pool, size), hypergeometric(away_skill, pool, size)
    unlikely = 1e-9
    urns = np.flatnonzero((home_urns > unlikely).any(axis=0) | (away_urns > unlikely).any(axis=0))
    return urns, home_urns[:, urns], away_urns[:, urns]


def points_from_shots(matches: pd.DataFrame, shots: pd.DataFrame, s: dict[str, int]) -> np.ndarray:
    """Compute the points both teams could expect from the shots of each match and the skill estimated before it.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches: game_id, and the estimates before the match, home_estimate and away_estimate.
    shots : pd.DataFrame
        The shots from `play_schedule`.
    s : dict
        The model parameters.

    Returns
    -------
    np.ndarray
        The points by match and team (home, away).

    """
    home_skill, away_skill = matches["home_estimate"].to_numpy(), matches["away_estimate"].to_numpy()
    urns, home_urns, away_urns = match_urn_probabilities(home_skill, away_skill, s)
    pairs = home_urns[:, :, np.newaxis] * away_urns[:, np.newaxis]
    chances = [np.tensordot(pairs, chance, axes=([1, 2], [1, 2])) for chance in goal_chances(urns, s)]
    shots_of_match = dict(list(shots.groupby("game_id")))
    points = [
        follow_match(shots_of_match[game_id], points_left(home_goal, away_goal, s))
        for game_id, home_goal, away_goal in zip(matches["game_id"], *chances, strict=True)
    ]
    return np.array(points)


def points_left(home_goal: np.ndarray, away_goal: np.ndarray, s: dict[str, int]) -> np.ndarray:
    """Compute the points two teams can expect from the goal difference and the rounds left.

    With no rounds left, the goal difference decides the points. With one round more, they are the average over what can
    happen in that round, so they are found one round at a time.

    Parameters
    ----------
    home_goal : np.ndarray
        The probability that a shot is a home goal, in each game state.
    away_goal : np.ndarray
        The same for an away goal.
    s : dict
        The model parameters.

    Returns
    -------
    np.ndarray
        The points by rounds left, goal difference from -15 to 15, and team (home, away).

    """
    largest = 15
    difference = np.arange(-largest, largest + 1)
    state = np.sign(difference)
    shot = s["tempo_urn_red"] / s["tempo_urn_size"]
    home_goal, away_goal = shot * home_goal[state, np.newaxis], shot * away_goal[state, np.newaxis]
    points = np.zeros((s["rounds"] + 1, len(difference), 2))
    points[0] = np.stack([3 * (difference > 0) + (difference == 0), 3 * (difference < 0) + (difference == 0)], axis=1)
    for left in range(1, s["rounds"] + 1):
        before = points[left - 1]
        after_home_goal = np.concatenate([before[1:], before[-1:]])
        after_away_goal = np.concatenate([before[:1], before[:-1]])
        no_goal = (1 - home_goal - away_goal) * before
        points[left] = no_goal + home_goal * after_home_goal + away_goal * after_away_goal
    return points


def follow_match(shots: pd.DataFrame, points: np.ndarray) -> np.ndarray:
    """Follow the real match shot by shot, and let it branch off where a shot could have ended the other way.

    Parameters
    ----------
    shots : pd.DataFrame
        The shots of one match, in the order they were taken.
    points : np.ndarray
        The result of `points_left`.

    Returns
    -------
    np.ndarray
        The expected points of the home and the away team.

    """
    rounds, level = len(points) - 1, points.shape[1] // 2
    expected = np.zeros(2)
    real_branch = 1.0  # the probability that every shot so far ends as it really did
    lead = 0
    for match_round, is_home, xg, is_goal in shots[["match_round", "is_home", "xg", "is_goal"]].to_numpy():
        lead_after_goal = lead + (1 if is_home else -1)
        real_probability = xg if is_goal else 1 - xg
        other_lead = lead if is_goal else lead_after_goal
        expected += real_branch * (1 - real_probability) * points[int(rounds - match_round), level + other_lead]
        real_branch *= real_probability
        lead = lead_after_goal if is_goal else lead
    return expected + real_branch * points[0, level + lead]
