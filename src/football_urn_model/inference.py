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
    xg_probabilities,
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
    big_chance : np.ndarray
        The probability that a shot is a big chance, by team, whether it leads (no, yes), home m_u and away m_u.

    """

    urns: np.ndarray
    match_urns: np.ndarray
    shooter: np.ndarray
    big_chance: np.ndarray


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
    # The chance of each number of red balls in the match urn (column), for each number in the skill pool (row).
    pool, size = s["skill_pool_size"], s["match_urn_size"]
    skills = np.arange(pool + 1)
    of_skills = hypergeometric(skills, pool, size)

    # Leave out the match urns that none of the teams could realistically draw.
    unlikely = 1e-9
    possible = np.flatnonzero((beliefs @ of_skills > unlikely).any(axis=0))

    # Neighbouring numbers of red balls give nearly the same result, so it is enough to use some of them. The distance
    # between those used is two thirds of the standard deviation of the draw from a typical skill pool.
    red_share = (beliefs @ skills).mean() / pool
    spread = np.sqrt(size * red_share * (1 - red_share) * (pool - size) / (pool - 1))
    step = max(round(spread / 1.5), 1)
    urns = possible[::step]

    # Each match urn that is used also stands for those that were skipped, so its probability is multiplied by the step.
    match_urns = step * of_skills[:, urns]

    # Every shot is taken by one of the teams, so the away team's probability is what is left.
    home_shot = home_shot_probability(s, urns)
    shooter = np.stack([home_shot, 1 - home_shot])

    big_chance = big_chance_probability(s, urns)
    return Tables(urns, match_urns, shooter, big_chance)


def label_tables(tables: Tables) -> dict[str, pd.DataFrame]:
    """Split the tables into small ones with names on the rows and columns, for reading. No calculation uses them.

    Parameters
    ----------
    tables : Tables
        The result of `lookup_tables`.

    Returns
    -------
    dict
        What the probabilities in a table are of, to the table. The probability that the away team shoots is left out,
        since it is 1 minus that of the home team.

    """
    drawn = pd.Index(tables.urns, name="red in match urn")
    skills = pd.RangeIndex(len(tables.match_urns), name="red in skill pool")
    labelled = {"Red balls drawn into the match urn": pd.DataFrame(tables.match_urns, skills, drawn)}

    home, away = drawn.rename("red in home match urn"), drawn.rename("red in away match urn")
    for state, probabilities in zip(("level", "home leads", "away leads"), tables.shooter[0], strict=True):
        labelled[f"Home team shoots, {state}"] = pd.DataFrame(probabilities, home, away)
    for team, (not_leading, leading) in zip(("Home", "Away"), tables.big_chance, strict=True):
        labelled[f"{team} shot is a big chance, {team.lower()} does not lead"] = pd.DataFrame(not_leading, home, away)
        labelled[f"{team} shot is a big chance, {team.lower()} leads"] = pd.DataFrame(leading, home, away)
    return labelled


def xg_densities(s: dict[str, int], xg: np.ndarray) -> np.ndarray:
    """Section 5.5: compute how probable each observed xG is for an ordinary and for a big chance.

    Parameters
    ----------
    s : dict
        The model parameters.
    xg : np.ndarray
        The xG of each shot.

    Returns
    -------
    np.ndarray
        The probability density, with a row for each kind of chance (ordinary, big) and a column for each shot.

    """
    size = s["shot_urn_size"]
    red_balls = np.arange(1, size)
    # Where the xG lies between the values that the model can give, counted in red balls in the shot urn.
    position = (xg * size).clip(1, size - 1)
    closeness = (1 - np.abs(position - red_balls[:, np.newaxis])).clip(0)
    return size * xg_probabilities(s) @ closeness


def shot_densities(s: dict[str, int], tables: Tables, team: int, xg: np.ndarray, state: np.ndarray) -> np.ndarray:
    """Section 5.2: compute how probable it is that a team shoots with a given xG, for every pair of match urns.

    Parameters
    ----------
    s : dict
        The model parameters.
    tables : Tables
        The result of `lookup_tables`.
    team : int
        The team that shoots, 0 for the home team and 1 for the away team.
    xg : np.ndarray
        The xG of each shot.
    state : np.ndarray
        The game state of each shot: 1 where the home team leads, 0 where the score is level and -1 otherwise.

    Returns
    -------
    np.ndarray
        The probability density, with a row for each shot and a column for each pair of match urns.

    """
    leads = state == (1, -1)[team]
    big = tables.big_chance[team][leads.astype(int)]
    of_ordinary, of_big = xg_densities(s, xg)[:, :, np.newaxis, np.newaxis]
    densities = tables.shooter[team][state] * ((1 - big) * of_ordinary + big * of_big)
    return densities.reshape(len(xg), -1)


def match_likelihoods(s: dict[str, int], tables: Tables, shots: pd.DataFrame) -> np.ndarray:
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
        smallest = 1e-300  # keeps the logarithm finite for a shot that a pair of match urns cannot give
        logs = np.log(shot_densities(s, tables, team, xg, state.astype(int)).clip(smallest))

        matches, first_shots = np.unique(of_team["match"], return_index=True)
        for match, kinds_in_match in zip(matches, np.split(kinds, first_shots[1:]), strict=True):
            log_likelihood[match] += logs[kinds_in_match].sum(axis=0)

    # Two match urns that always tie at a level score, such as two with only red balls, cannot have been drawn.
    always_tie = np.isnan(tables.shooter[0, 0]).ravel()
    log_likelihood[:, always_tie] = -np.inf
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
    # How probable each match urn was before the match, averaged over the skill the team may have.
    home_match_urn = home_belief @ match_urns
    away_match_urn = away_belief @ match_urns

    # How well the match fits each match urn of a team, averaged over the match urns the opponent may have had.
    fit_of_home_urn = likelihood @ away_match_urn
    fit_of_away_urn = home_match_urn @ likelihood

    # How well the match fits each skill, averaged over the match urns that a team with that skill may draw.
    fit_of_home_skill = match_urns @ fit_of_home_urn
    fit_of_away_skill = match_urns @ fit_of_away_urn

    # Bayes' rule: the belief before the match times the fit, scaled to add up to 1.
    home_after = home_belief * fit_of_home_skill
    away_after = away_belief * fit_of_away_skill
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
