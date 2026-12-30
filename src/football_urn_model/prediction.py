"""Chapter 6's predictions: from what is believed about two teams' skill to how their next match will go.

Every prediction is an average over the match urns the teams may draw. What does not depend on the teams is computed
once for a set of parameters (appendix A.3).
"""

import numpy as np

from football_urn_model.inference import Tables
from football_urn_model.mechanics import (
    big_chance_probability,
    follow_goals,
    follow_shots,
    goal_probabilities,
    result_probabilities,
    shot_counts,
    xg_moments,
    xg_of_surplus,
)


def result_table(s: dict[str, int], tables: Tables) -> np.ndarray:
    """Section 6.4: compute the probability of each result for every pair of match urns.

    Parameters
    ----------
    s : dict
        The model parameters.
    tables : Tables
        The result of `lookup_tables`, which has the match urns to use.

    Returns
    -------
    np.ndarray
        The probability by result (home win, draw, away win), home m_u and away m_u.

    """
    home_goal, away_goal = goal_chances(s, tables)
    return result_probabilities(follow_goals(s, home_goal, away_goal)[0])


def shot_table(s: dict[str, int], tables: Tables) -> np.ndarray:
    """Section 6.3: compute the expected number of shots in each game state for every pair of match urns.

    Parameters
    ----------
    s : dict
        The model parameters.
    tables : Tables
        The result of `lookup_tables`, which has the match urns to use.

    Returns
    -------
    np.ndarray
        The number by team (home, away), game state, home m_u and away m_u.

    """
    in_state, _ = follow_shots(s, tables.shooter[0], *goal_chances(s, tables))
    return in_state * tables.shooter


def count_table(s: dict[str, int], tables: Tables) -> np.ndarray:
    """Section 6.2: compute the probability of each number of shots for every pair of match urns.

    Parameters
    ----------
    s : dict
        The model parameters.
    tables : Tables
        The result of `lookup_tables`, which has the match urns to use.

    Returns
    -------
    np.ndarray
        The probability by team (home, away), number of shots, home m_u and away m_u.

    """
    of_number = shot_counts(s)
    home_counts = home_count_table(s, tables, len(of_number) - 1)
    counts = np.zeros((2, *home_counts.shape[1:]))
    for number, probability in enumerate(of_number):
        of_total = probability * home_counts[number, : number + 1]
        counts[0, : number + 1] += of_total
        counts[1, : number + 1] += of_total[::-1]
    return counts


def home_count_table(s: dict[str, int], tables: Tables, largest: int) -> np.ndarray:
    """Section 6.2: compute the probability of each number of home shots, given the number of shots in the match.

    Parameters
    ----------
    s : dict
        The model parameters.
    tables : Tables
        The result of `lookup_tables`, which has the match urns to use.
    largest : int
        The largest number of shots in the match to compute for.

    Returns
    -------
    np.ndarray
        The probability by number of shots in the match, number of home shots, home m_u and away m_u.

    """
    home_goal, away_goal = goal_chances(s, tables)
    # One home match urn at a time keeps the arrays small, which is much faster than all at once.
    of_home_urns = [
        follow_home_shots(largest, tables.shooter[:, :, urn], np.stack([home_goal[:, urn], away_goal[:, urn]]))
        for urn in range(len(tables.urns))
    ]
    return np.stack(of_home_urns, axis=2)


def follow_home_shots(largest: int, shooter: np.ndarray, goal: np.ndarray) -> np.ndarray:
    """Section 6.2: follow the goal difference and the number of home shots together through the match.

    Parameters
    ----------
    largest : int
        The largest number of shots in the match to compute for.
    shooter : np.ndarray
        The probability that the next shot is by each team (home, away), by team, game state and away m_u.
    goal : np.ndarray
        The probability that the next shot is a goal by each team, in the same form.

    Returns
    -------
    np.ndarray
        The probability by number of shots in the match, number of home shots and away m_u.

    """
    edge = 7  # further goals hardly ever change who leads
    state = np.sign(np.arange(-edge, edge + 1))
    home_goal, away_goal = goal[:, state]
    home_miss, away_miss = (shooter - goal)[:, state]

    # The first axis is the number of home shots, and the second the goal difference.
    together = np.zeros((1, *home_goal.shape))
    together[0, edge] = 1
    counts = np.zeros((largest + 1, largest + 1, home_goal.shape[1]))
    counts[0, 0] = 1
    for shot in range(1, largest + 1):
        after = np.zeros((shot + 1, *home_goal.shape))
        after[:-1] += away_miss * together
        after[1:] += home_miss * together
        scored = home_goal * together
        after[1:, 1:] += scored[:, :-1]
        after[1:, -1] += scored[:, -1]
        scored = away_goal * together
        after[:-1, :-1] += scored[:, 1:]
        after[:-1, 0] += scored[:, 0]
        together = after
        counts[shot, : shot + 1] = together.sum(axis=1)
    return counts


def goal_chances(s: dict[str, int], tables: Tables) -> tuple[np.ndarray, np.ndarray]:
    """Compute the probability that the next shot is a home goal, and that it is an away goal.

    Parameters
    ----------
    s : dict
        The model parameters.
    tables : Tables
        The result of `lookup_tables`, which has the match urns to use.

    Returns
    -------
    tuple
        The two probabilities, each by game state, home m_u and away m_u.

    """
    return goal_probabilities(tables.shooter[0], xg_moments(s, tables.urns)[:, :, 0])


def match_urn_pairs(before: np.ndarray, tables: Tables) -> np.ndarray:
    """Section 6.1: compute how probable each pair of match urns is before each match.

    Parameters
    ----------
    before : np.ndarray
        The beliefs before each match, by match, team (home, away) and m_s, from `follow_skill`.
    tables : Tables
        The result of `lookup_tables`.

    Returns
    -------
    np.ndarray
        The probability by match, home m_u and away m_u.

    """
    home, away = (before @ tables.match_urns).transpose(1, 0, 2)
    pairs = home[:, :, np.newaxis] * away[:, np.newaxis]
    return pairs / pairs.sum(axis=(1, 2), keepdims=True)


def average(pairs: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Average something over the match urns of each match.

    Parameters
    ----------
    pairs : np.ndarray
        The result of `match_urn_pairs`.
    values : np.ndarray
        What to average, with home m_u and away m_u as the last two axes.

    Returns
    -------
    np.ndarray
        The averages. The match is the first axis, and the other axes are those of the values before the last two.

    """
    urns = pairs.shape[1] * pairs.shape[2]
    averages = pairs.reshape(-1, urns) @ values.reshape(-1, urns).T
    return averages.reshape(len(pairs), *values.shape[:-2])


def surplus_of_shots(s: dict[str, int], pairs: np.ndarray, tables: Tables) -> np.ndarray:
    """Section 6.3: predict the surplus of red balls behind a shot, if a team shoots in a given game state.

    Parameters
    ----------
    s : dict
        The model parameters.
    pairs : np.ndarray
        The result of `match_urn_pairs`.
    tables : Tables
        The result of `lookup_tables`.

    Returns
    -------
    np.ndarray
        The probability by match, team (home, away), game state and surplus.

    """
    shots_with_surplus = shot_table(s, tables)[:, :, np.newaxis] * tables.surplus[:, np.newaxis]
    expected = average(pairs, shots_with_surplus)
    return expected / expected.sum(axis=-1, keepdims=True)


def mean_xg(s: dict[str, int], surplus: np.ndarray) -> np.ndarray:
    """Section 6.3: predict the average xG of a shot.

    Parameters
    ----------
    s : dict
        The model parameters.
    surplus : np.ndarray
        The result of `surplus_of_shots`.

    Returns
    -------
    np.ndarray
        The average xG by match, team (home, away) and game state.

    """
    behind, ahead = big_chance_probability(s, leads=False), big_chance_probability(s, leads=True)
    big = np.array([[behind, ahead, behind], [behind, behind, ahead]])  # by team and game state
    return (1 - big) * (surplus @ xg_of_surplus(s, "ordinary")) + big * (surplus @ xg_of_surplus(s, "big_chance"))
