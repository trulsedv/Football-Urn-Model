"""Chapter 5's inference: from the shots of a match to what is believed about the two teams' skill.

Used by the other chapter5 scripts. A belief about a team is the probability of each number of red balls in its skill
pool, from 0 to M_s.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.chapter4_formulas import draw_probabilities, match_urn_probabilities, who_shoots, xg_values


def lookup_table(s: dict[str, int]) -> dict[str, np.ndarray]:
    """Appendix A.1: compute everything the inference needs from chapter 4, once for a set of parameters.

    Parameters
    ----------
    s : dict
        The model parameters.

    Returns
    -------
    dict
        "values": every xG the urns can give, in rising order. "H" and "A": the probability that a shot is the home or
        the away team's and has each of these values, for every pair of match urns (value, home m_u, away m_u).
        "match_urns": the probability of each m_u (column) for each m_s (row).

    """
    kinds = ("ordinary", "big_chance")
    xg = {kind: xg_values(s, kind).round(12) for kind in kinds}
    values = np.unique(np.concatenate([xg[kind].ravel() for kind in kinds]))

    attacks, big_chances = who_shoots(s)
    home_attack, away_attack = draw_probabilities(s, s["attacker_draws"])
    home_defence, away_defence = draw_probabilities(s, s["defender_draws"])
    urns = s["match_urn_size"] + 1
    home = np.zeros((len(values), urns, urns), dtype=np.float32)
    away = np.zeros_like(home)
    for kind in kinds:
        takes_shot = big_chances if kind == "big_chance" else {team: attacks[team] - big_chances[team] for team in "HA"}
        rows = np.searchsorted(values, xg[kind])
        for (k_a, k_d), row in np.ndenumerate(rows):
            home[row] += takes_shot["H"] * np.outer(home_attack[:, k_a], away_defence[:, k_d])
            away[row] += takes_shot["A"] * np.outer(home_defence[:, k_d], away_attack[:, k_a])

    match_urns = match_urn_probabilities(s, list(range(s["skill_pool_size"] + 1)))
    return {"values": values, "H": home, "A": away, "match_urns": match_urns}


def match_likelihood(is_home: np.ndarray, xg: np.ndarray, table: dict[str, np.ndarray]) -> np.ndarray:
    """Sections 5.3 and 5.5: compute how likely the match's shots are for every pair of match urns.

    Parameters
    ----------
    is_home : np.ndarray
        For each shot, whether the home team took it.
    xg : np.ndarray
        The xG of each shot.
    table : dict
        The result of `lookup_table`.

    Returns
    -------
    np.ndarray
        The likelihood, scaled so that the largest is 1, with the home team's m_u as rows and the away team's
        as columns.

    """
    # Each xG is split between its two neighbours among the values the urns can give.
    values = table["values"]
    xg = xg.clip(values[0], values[-1])
    above = np.searchsorted(values, xg).clip(1)
    weight_below = (values[above] - xg) / (values[above] - values[above - 1])

    log_likelihood = np.zeros(table["H"].shape[1:])
    for team, of_team in (("H", is_home), ("A", ~is_home)):
        below = weight_below[of_team, np.newaxis, np.newaxis].astype(np.float32)
        rows = above[of_team]
        shots = below * table[team][rows - 1] + (1 - below) * table[team][rows]
        with np.errstate(divide="ignore"):  # a shot that a pair of match urns cannot give has likelihood 0
            log_likelihood += np.log(shots).sum(axis=0, dtype=float)
    return np.exp(log_likelihood - log_likelihood.max())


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
        The result of `match_likelihood`.
    match_urns : np.ndarray
        The probability of each m_u for each m_s, from `lookup_table`.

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


def drift_matrix(skill_pool_size: int, sigma: float) -> np.ndarray:
    """Section 5.7: compute the probability of every change in skill between two matches.

    Parameters
    ----------
    skill_pool_size : int
        Balls in a skill pool, M_s.
    sigma : float
        The standard deviation of the change, as a share of the skill pool. Above 0.

    Returns
    -------
    np.ndarray
        The probability of each m_s at the next match (column) for each m_s at this one (row).

    """
    skill = np.arange(skill_pool_size + 1)
    steps = (skill - skill[:, np.newaxis]) / (sigma * skill_pool_size)
    weights = np.exp(-(steps**2) / 2)
    return weights / weights.sum(axis=1, keepdims=True)


def even_belief(s: dict[str, int]) -> np.ndarray:
    """Section 5.8: spread a team's starting belief evenly over the skill the simulated teams can have.

    Parameters
    ----------
    s : dict
        The model parameters. The season simulator's teams are centred between red_min and red_max, and move up to 4/15
        of that range away from their centre.

    Returns
    -------
    np.ndarray
        The probability of each m_s.

    """
    reach = 4 * (s["red_max"] - s["red_min"]) / 15
    skill = np.arange(s["skill_pool_size"] + 1)
    possible = (skill >= s["red_min"] - reach) & (skill <= s["red_max"] + reach)
    return possible / possible.sum()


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


def save_results(results: pd.DataFrame, name: str) -> None:
    """Write one of chapter 5's result files.

    Parameters
    ----------
    results : pd.DataFrame
        The results.
    name : str
        The file's name in results/chapter5, without .csv.

    """
    folder = Path("results/chapter5")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.csv"
    results.to_csv(path, index=False, float_format="%.10g")
    print(f"Wrote {path}")
