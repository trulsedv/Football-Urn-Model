"""Chapter 5's inference: from the shots of matches to what is believed about the teams' skill.

A belief about a team is the probability of each number of red balls in its skill pool, from 0 to M_s. Appendix A says
how the calculation is done quickly.
"""

from typing import NamedTuple

import numpy as np
import pandas as pd

from football_urn_model.mechanics import (
    big_chance_probability,
    home_shot_probability,
    hypergeometric,
    surplus_probability,
)


class Tables(NamedTuple):
    """Appendix A.1: what the inference needs from chapter 4, computed once for a set of parameters.

    Attributes
    ----------
    urns : np.ndarray
        The numbers of red balls drawn into a match urn, m_u, that are used.
    match_urns : np.ndarray
        The probability of each of these m_u (column) for each m_s (row).
    shooter : np.ndarray
        The probability that a team shoots, by team (home, away), game state, home m_u and away m_u.
    surplus : np.ndarray
        The probability of each surplus of red balls when a team shoots, by team, surplus, home m_u and away m_u.

    """

    urns: np.ndarray
    match_urns: np.ndarray
    shooter: np.ndarray
    surplus: np.ndarray


def lookup_tables(s: dict[str, int], beliefs: np.ndarray) -> Tables:
    """Appendix A.1: compute the tables for the match urns that teams with these beliefs can draw.

    Parameters
    ----------
    s : dict
        The model parameters.
    beliefs : np.ndarray
        Beliefs, one per row, that together cover every skill that has to be considered.

    Returns
    -------
    Tables
        The tables.

    """
    pool, size = s["skill_pool_size"], s["match_urn_size"]
    skills = np.arange(pool + 1)
    of_skills = hypergeometric(skills, pool, size)
    unlikely = 1e-9
    possible = np.flatnonzero((beliefs @ of_skills > unlikely).any(axis=0))

    # Neighbouring numbers of red balls give nearly the same result, so it is enough to use some of them.
    red_share = (beliefs @ skills).mean() / pool
    spread = np.sqrt(size * red_share * (1 - red_share) * (pool - size) / (pool - 1))
    step = max(round(spread / 1.5), 1)
    urns = possible[::step]

    home_shot = home_shot_probability(s, urns)
    return Tables(
        urns=urns,
        match_urns=step * of_skills[:, urns],
        shooter=np.stack([home_shot, 1 - home_shot]),
        surplus=np.stack(surplus_probability(s, urns)).clip(0),
    )


def xg_weights(s: dict[str, int], xg: np.ndarray, leads: np.ndarray, gap_weight: float = 0.01) -> np.ndarray:
    """Section 5.5: compute how much each surplus counts in the probability of the observed xG of each shot.

    Parameters
    ----------
    s : dict
        The model parameters.
    xg : np.ndarray
        The xG of each shot.
    leads : np.ndarray
        For each shot, whether the shooting team leads.
    gap_weight : float
        How much the lowest value of a big chance counts for an xG below it.

    Returns
    -------
    np.ndarray
        A row for each shot, and a column for each surplus from 0 to K_a. The probability density of the shot's xG is
        the sum of the weights times the probabilities of the surpluses.

    """
    surplus = np.arange(s["attacker_draws"] + 1)
    chances = np.array([big_chance_probability(s, leads=False), big_chance_probability(s, leads=True)])
    big = chances[leads.astype(int)]
    below_big_chances = xg < s["big_chance_urn_red"] / s["big_chance_urn_size"]

    weights = np.zeros((len(xg), len(surplus)))
    for kind, share in (("ordinary", 1 - big), ("big_chance", big)):
        # Where the xG lies on this kind's own scale, counted in red balls of surplus.
        size, red = s[f"{kind}_urn_size"], s[f"{kind}_urn_red"]
        largest = size - 1 - red
        position = (xg * size - red).clip(0, largest)
        distance = np.abs(position[:, np.newaxis] - np.minimum(surplus, largest))
        weights_of_kind = (share * size)[:, np.newaxis] * (1 - distance).clip(0)
        if kind == "big_chance":
            weights_of_kind[below_big_chances] *= gap_weight
        weights += weights_of_kind
    return weights


def match_likelihoods(
    s: dict[str, int],
    tables: Tables,
    shots: pd.DataFrame,
    gap_weight: float = 0.01,
) -> np.ndarray:
    """Sections 5.2 and 5.3: compute how probable each match's shots are for every pair of match urns.

    Parameters
    ----------
    s : dict
        The model parameters.
    tables : Tables
        The result of `lookup_tables`.
    shots : pd.DataFrame
        The shots without own goals, sorted by match: match (its number, counted from 0), is_home, xg and lead (the home
        team's goals minus the away team's before the shot).
    gap_weight : float
        The weight of `xg_weights`.

    Returns
    -------
    np.ndarray
        The likelihood by match, home m_u and away m_u, scaled so that the largest in every match is 1.

    """
    pairs = len(tables.urns) ** 2
    log_likelihood = np.zeros((shots["match"].max() + 1, pairs))
    for team, side in enumerate((True, False)):
        of_team = shots[shots["is_home"] == side]

        # Many shots have the same xG and game state, and each such kind of shot is computed once.
        columns = np.stack([of_team["xg"], np.sign(of_team["lead"])])
        (xg, state), kinds = np.unique(columns, axis=1, return_inverse=True)
        state = state.astype(int)
        leads = state == (1 if side else -1)
        densities = xg_weights(s, xg, leads, gap_weight) @ tables.surplus[team].reshape(-1, pairs)
        densities *= tables.shooter[team].reshape(3, pairs)[state]
        smallest = 1e-300  # keeps the logarithm finite for a shot that a pair of match urns cannot give
        logs = np.log(densities.clip(smallest))

        matches, first_shots = np.unique(of_team["match"], return_index=True)
        for match, kinds_in_match in zip(matches, np.split(kinds, first_shots[1:]), strict=True):
            log_likelihood[match] += logs[kinds_in_match].sum(axis=0)
    scaled = np.exp(log_likelihood - log_likelihood.max(axis=1, keepdims=True))
    return scaled.reshape(-1, len(tables.urns), len(tables.urns))


def update(
    home_belief: np.ndarray,
    away_belief: np.ndarray,
    likelihood: np.ndarray,
    match_urns: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Section 5.6: update what is believed about both teams after a match.

    Parameters
    ----------
    home_belief : np.ndarray
        The probability of each m_s of the home team before the match.
    away_belief : np.ndarray
        The same for the away team.
    likelihood : np.ndarray
        The likelihood of the match for every home m_u and away m_u.
    match_urns : np.ndarray
        The probability of each m_u for each m_s, from `Tables`.

    Returns
    -------
    tuple
        The two beliefs after the match.

    """
    home_match_urn = home_belief @ match_urns
    away_match_urn = away_belief @ match_urns
    home_after = home_belief * (match_urns @ (likelihood @ away_match_urn))
    away_after = away_belief * (match_urns @ (home_match_urn @ likelihood))
    return home_after / home_after.sum(), away_after / away_after.sum()


def drift(belief: np.ndarray, sigma: float) -> np.ndarray:
    """Section 5.7: spread a belief out, since the skill may change before the next match.

    Parameters
    ----------
    belief : np.ndarray
        The probability of each m_s after a match.
    sigma : float
        The standard deviation of the change, as a share of the skill pool.

    Returns
    -------
    np.ndarray
        The probability of each m_s before the next match.

    """
    changes = drift_steps(len(belief) - 1, sigma)
    reachable = np.convolve(np.ones_like(belief), changes, mode="same")  # less than 1 near the ends of the scale
    return np.convolve(belief / reachable, changes, mode="same")


def drift_steps(skill_pool_size: int, sigma: float) -> np.ndarray:
    """Section 5.7: list the probability of each change between two matches, far from the ends of the scale.

    Parameters
    ----------
    skill_pool_size : int
        Balls in a skill pool, M_s.
    sigma : float
        The standard deviation of the change, as a share of the skill pool.

    Returns
    -------
    np.ndarray
        The probabilities. No change is in the middle, and each step to the right is one red ball more.

    """
    if sigma == 0:
        return np.ones(1)
    red_balls = sigma * skill_pool_size
    reach = int(np.ceil(5 * red_balls))
    probabilities = np.exp(-(np.arange(-reach, reach + 1) ** 2) / (2 * red_balls**2))
    return probabilities / probabilities.sum()


def follow_skill(
    matches: pd.DataFrame,
    likelihoods: np.ndarray,
    match_urns: np.ndarray,
    first_beliefs: dict[str, np.ndarray],
    sigma: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Go through the matches in order, and update what is believed about the teams after each of them.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches in the order they are played: home_team and away_team.
    likelihoods : np.ndarray
        The result of `match_likelihoods` for these matches.
    match_urns : np.ndarray
        The probability of each m_u for each m_s, from `Tables`.
    first_beliefs : dict
        For each team, the probability of each m_s before its first match.
    sigma : float
        The drift between matches, as a share of the skill pool.

    Returns
    -------
    tuple
        The beliefs before each match and after it, by match, team (home, away) and m_s.

    """
    beliefs = dict(first_beliefs)
    before = np.zeros((len(matches), 2, len(match_urns)))
    after = np.zeros_like(before)
    for number, (home, away) in enumerate(zip(matches["home_team"], matches["away_team"], strict=True)):
        before[number] = beliefs[home], beliefs[away]
        after[number] = update(*before[number], likelihoods[number], match_urns)
        beliefs[home], beliefs[away] = drift(after[number, 0], sigma), drift(after[number, 1], sigma)
    return before, after


def summarise(beliefs: np.ndarray) -> np.ndarray:
    """Find the middle of each belief and its 80% interval.

    Parameters
    ----------
    beliefs : np.ndarray
        One belief per row.

    Returns
    -------
    np.ndarray
        For each row the m_s with 10%, 50% and 90% of the probability at or below it.

    """
    cumulative = beliefs.cumsum(axis=1)
    return np.stack([(cumulative < share).sum(axis=1) for share in (0.1, 0.5, 0.9)], axis=1)
