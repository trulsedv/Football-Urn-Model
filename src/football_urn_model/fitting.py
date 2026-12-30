"""Chapter 7's fitting method: the error of a set of parameters, and the search for those with the lowest error.

The parameters are those of chapter 4 and five more, all whole numbers. drift is sigma of section 5.7, in
hundred-thousandths of the skill pool. The starting beliefs of section 7.6 are first_mean, first_sd, promoted_mean and
promoted_sd, in red balls.
"""

from typing import NamedTuple

import numpy as np
import pandas as pd

from football_urn_model.inference import Tables, follow_skill, lookup_tables, match_likelihoods
from football_urn_model.mechanics import big_chance_probability, shot_counts, xg_of_surplus
from football_urn_model.prediction import average, home_count_table, match_urn_pairs, result_table, surplus_of_shots


class Observations(NamedTuple):
    """What happened in the matches, in the form the error needs.

    Attributes
    ----------
    matches : pd.DataFrame
        The matches in the order they were played: season, home_team and away_team.
    shots : pd.DataFrame
        The shots, sorted by match: match, is_home, xg and lead.
    counts : np.ndarray
        The number of shots by match and team (home, away).
    group_sizes : np.ndarray
        The number of shots by match, team and game state.
    share_below : np.ndarray
        The share of these shots whose xG is at most each of the edges of section 7.3, by match, team, game state, edge.

    """

    matches: pd.DataFrame
    shots: pd.DataFrame
    counts: np.ndarray
    group_sizes: np.ndarray
    share_below: np.ndarray


def xg_edges() -> np.ndarray:
    """Section 7.3: list the upper edges of the bins of xG.

    Returns
    -------
    np.ndarray
        The edges.

    """
    return np.arange(1, 100) / 100


def observe(matches: pd.DataFrame, shots: pd.DataFrame) -> Observations:
    """Arrange matches and shots for the fit. A team that comes back to the league counts as a new team.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches in the order they were played: season, game_id, home_team and away_team. Matches that are not
        played yet can come last.
    shots : pd.DataFrame
        The shots without own goals: game_id, is_home, xg and lead.

    Returns
    -------
    Observations
        The observations.

    """
    matches = matches.reset_index(drop=True)
    arrival = {}
    in_league = set()
    for season in matches["season"].unique():
        in_season = matches[matches["season"].eq(season)]
        teams = set(in_season["home_team"]) | set(in_season["away_team"])
        arrival |= {(season, team): arrival[season - 1, team] if team in in_league else season for team in teams}
        in_league = teams
    for side in ("home_team", "away_team"):
        seasons = [arrival[key] for key in zip(matches["season"], matches[side], strict=True)]
        matches[side] = [f"{team} from {season}" for team, season in zip(matches[side], seasons, strict=True)]

    numbers = pd.Series(matches.index, index=matches["game_id"])
    shots = shots.assign(match=shots["game_id"].map(numbers)).sort_values("match", kind="stable")
    group = (shots["match"].to_numpy(), np.where(shots["is_home"], 0, 1), np.sign(shots["lead"].to_numpy()))
    group_sizes = np.zeros((len(matches), 2, 3))
    np.add.at(group_sizes, group, 1)
    below = np.zeros((*group_sizes.shape, len(xg_edges())))
    np.add.at(below, group, shots["xg"].to_numpy()[:, np.newaxis] <= xg_edges())
    share_below = below / group_sizes.clip(1)[..., np.newaxis]
    shots["xg"] = shots["xg"].round(3)  # fewer different values make the inference faster
    return Observations(matches, shots, group_sizes.sum(axis=2), group_sizes, share_below)


def starting_belief(s: dict[str, int], group: str, extra_spread: float = 0) -> np.ndarray:
    """Section 7.6: compute what is believed about a team before its first match.

    Parameters
    ----------
    s : dict
        The parameters.
    group : str
        first, for the teams of the first season, or promoted, for the teams that came later.
    extra_spread : float
        A standard deviation in red balls that is added to that of the belief.

    Returns
    -------
    np.ndarray
        The probability of each m_s.

    """
    distance = np.arange(s["skill_pool_size"] + 1) - s[f"{group}_mean"]
    belief = np.exp(-(distance**2) / (2 * (s[f"{group}_sd"] ** 2 + extra_spread**2)))
    return belief / belief.sum()


def follow_teams(
    s: dict[str, int],
    observed: Observations,
    gap_weight: float = 0.01,
) -> tuple[np.ndarray, Tables]:
    """Section 7.2: run the inference through all the matches.

    Parameters
    ----------
    s : dict
        The parameters.
    observed : Observations
        The matches and shots.
    gap_weight : float
        The weight of `xg_weights`.

    Returns
    -------
    tuple
        The beliefs before each match, by match, team (home, away) and m_s, and the lookup tables.

    """
    sigma = s["drift"] / 100_000
    drift_in_ten_rounds = sigma * s["skill_pool_size"] * np.sqrt(10)
    beliefs = np.stack([starting_belief(s, group, drift_in_ten_rounds) for group in ("first", "promoted")])
    tables = lookup_tables(s, beliefs)
    likelihoods = match_likelihoods(s, tables, observed.shots, gap_weight)
    not_played = len(observed.matches) - len(likelihoods)  # they have no shots, and say nothing about the teams
    likelihoods = np.pad(likelihoods, ((0, not_played), (0, 0), (0, 0)), constant_values=1)

    is_first = observed.matches["season"].eq(observed.matches["season"].min())
    first_teams = set(observed.matches.loc[is_first, "home_team"])
    first, promoted = starting_belief(s, "first"), starting_belief(s, "promoted")
    teams = set(observed.matches["home_team"]) | set(observed.matches["away_team"])
    first_beliefs = {team: first if team in first_teams else promoted for team in teams}
    before, _ = follow_skill(observed.matches, likelihoods, tables.match_urns, first_beliefs, sigma)
    return before, tables


def xg_below_edges(s: dict[str, int]) -> np.ndarray:
    """Section 7.3: compute how probable an xG below each edge is, given the surplus of red balls.

    Parameters
    ----------
    s : dict
        The parameters.

    Returns
    -------
    np.ndarray
        The probability by whether the team leads (no, yes), surplus and edge.

    """
    below = []
    for kind in ("ordinary", "big_chance"):
        # Each value of xG is spread over a triangle that reaches the values next to it.
        distance = (xg_edges() - xg_of_surplus(s, kind)[:, np.newaxis]) * s[f"{kind}_urn_size"]
        distance = distance.clip(-1, 1)
        below.append(np.where(distance < 0, (1 + distance) ** 2 / 2, 1 - (1 - distance) ** 2 / 2))
    chances = [big_chance_probability(s, leads=leads) for leads in (False, True)]
    return np.stack([(1 - big) * below[0] + big * below[1] for big in chances])


def gaps(s: dict[str, int], observed: Observations, xg_weight: float) -> np.ndarray:
    """Section 7.5: compute the gaps between prediction and observation, whose squares add up to the error.

    Parameters
    ----------
    s : dict
        The parameters.
    observed : Observations
        The matches and shots.
    xg_weight : float
        The weight of the xG of the shots against the numbers of shots, lambda.

    Returns
    -------
    np.ndarray
        The gaps, with a row for each match.

    """
    before, tables = follow_teams(s, observed)
    pairs = match_urn_pairs(before, tables)
    surplus = surplus_of_shots(s, pairs, tables)
    behind, ahead = xg_below_edges(s)
    below = surplus @ behind
    below[:, 0, 1], below[:, 1, 2] = surplus[:, 0, 1] @ ahead, surplus[:, 1, 2] @ ahead
    of_xg = np.sqrt(xg_weight * observed.group_sizes)[..., np.newaxis] * (below - observed.share_below)
    return np.hstack([count_gaps(s, observed, tables, pairs), of_xg.reshape(len(pairs), -1)])


def count_gaps(s: dict[str, int], observed: Observations, tables: Tables, pairs: np.ndarray) -> np.ndarray:
    """Section 7.5: compute the gaps for the number of shots in the match, and for the home shots given that number.

    Parameters
    ----------
    s : dict
        The parameters.
    observed : Observations
        The matches and shots.
    tables : Tables
        The lookup tables.
    pairs : np.ndarray
        The probability of each pair of match urns before each match.

    Returns
    -------
    np.ndarray
        The gaps, with a row for each match.

    """
    totals = observed.counts.sum(axis=1).astype(int)
    numbers = np.arange(totals.max() + 1)
    of_total = shot_counts(s)[: len(numbers)].cumsum()
    of_total = np.pad(of_total, (0, len(numbers) - len(of_total)), constant_values=1)
    of_totals = of_total - (numbers >= totals[:, np.newaxis])

    home_counts = home_count_table(s, tables, totals.max())
    of_home = np.zeros((len(pairs), len(numbers)))
    for total in np.unique(totals):
        with_total = totals == total
        predicted = average(pairs[with_total], home_counts[total]).cumsum(axis=1)
        of_home[with_total] = predicted - (numbers >= observed.counts[with_total, :1])
    return np.hstack([of_totals, of_home])


def predict_results(s: dict[str, int], observed: Observations) -> np.ndarray:
    """Predict the result of every match from the matches before it.

    Parameters
    ----------
    s : dict
        The parameters.
    observed : Observations
        The matches and shots.

    Returns
    -------
    np.ndarray
        The probability of a home win, a draw and an away win in each match.

    """
    before, tables = follow_teams(s, observed)
    return average(match_urn_pairs(before, tables), result_table(s, tables))


def limits(s: dict[str, int]) -> dict[str, tuple[int, int]]:
    """Section 7.7: list the smallest and largest value of every parameter that is trained, given the others.

    A limit that depends on another parameter comes after it, so that the two can be kept in this order.

    Parameters
    ----------
    s : dict
        The parameters.

    Returns
    -------
    dict
        Parameter to its limits.

    """
    pool, size = s["skill_pool_size"], s["match_urn_size"]
    return {
        "tempo_urn_red": (1, s["tempo_urn_size"] - 1),
        "match_urn_size": (50, pool - 50),
        "home_balls": (0, size),
        "who_shoots_draws": (2, size // 2),
        "lead_fewer_draws": (0, s["who_shoots_draws"] - 1),
        "chance_urn_red": (1, s["chance_urn_size"] - 1),
        "lead_extra_red": (0, s["chance_urn_size"]),
        "attacker_draws": (2, size // 2),
        "defender_draws": (1, size // 2),
        "ordinary_urn_size": (4, 1000),
        "ordinary_urn_red": (1, s["ordinary_urn_size"] // 2),
        "big_chance_urn_size": (4, 1000),
        "big_chance_urn_red": (1, s["big_chance_urn_size"] - 2),
        "drift": (20, 500),  # with less, a skill hardly ever changes by a whole ball
        "first_sd": (1, pool // 4),
        "promoted_mean": (pool // 4, 3 * pool // 4),
        "promoted_sd": (1, pool // 4),
    }


def moved_by(s: dict[str, int], steps: dict[str, int]) -> dict[str, int]:
    """Move parameters by a number of steps, and keep them within the limits.

    Parameters
    ----------
    s : dict
        The parameters.
    steps : dict
        Parameter to its number of steps, which are one ball each, or one hundred-thousandth for the drift.

    Returns
    -------
    dict
        The new parameters.

    """
    moved = s | {name: s[name] + number for name, number in steps.items()}
    for name in steps:
        low, high = limits(moved)[name]
        moved[name] = min(max(moved[name], low), high)
    return moved


def slopes(s: dict[str, int], observed: Observations, xg_weight: float, now: np.ndarray) -> np.ndarray:
    """Section 7.8: compute how every gap changes when one parameter at a time takes a small step.

    Parameters
    ----------
    s : dict
        The parameters.
    observed : Observations
        The matches and shots.
    xg_weight : float
        The weight lambda.
    now : np.ndarray
        The gaps with these parameters.

    Returns
    -------
    np.ndarray
        The change per step, with a row for each trained parameter and a column for each gap.

    """
    changes = []
    for name in limits(s):
        steps = max(round(0.01 * s[name]), 1)
        if s[name] + steps > limits(s)[name][1]:
            steps = -steps
        changes.append((gaps(s | {name: s[name] + steps}, observed, xg_weight) - now).ravel() / steps)
    return np.array(changes)


def best_steps(curvature: np.ndarray, downhill: np.ndarray) -> np.ndarray:
    """Section 7.8: find whole steps that together lower the error the most, if the gaps change along straight lines.

    The parameters are rounded one at a time, starting with the one where a step matters most. After each, the steps of
    the others are found again.

    Parameters
    ----------
    curvature : np.ndarray
        The sums of products of the slopes, by parameter and parameter.
    downhill : np.ndarray
        Minus the sum of slope times gap, by parameter.

    Returns
    -------
    np.ndarray
        The number of steps of each parameter.

    """
    order = np.argsort(-np.diag(curvature))
    steps = np.zeros(len(order), dtype=int)
    for position in range(len(order)):
        left = order[position:]
        done = order[:position]
        remaining = downhill[left] - curvature[np.ix_(left, done)] @ steps[done]
        steps[left[0]] = round(np.linalg.solve(curvature[np.ix_(left, left)], remaining)[0])
    return steps


def search(start: dict[str, int], observed: Observations, xg_weight: float) -> pd.DataFrame:
    """Section 7.8: search for the parameters with the lowest error.

    Parameters
    ----------
    start : dict
        The parameters to start from.
    observed : Observations
        The matches and shots.
    xg_weight : float
        The weight lambda.

    Returns
    -------
    pd.DataFrame
        One row for the start and one for each move: the parameters and the error.

    """
    s, now = start, gaps(start, observed, xg_weight)
    path = [{**s, "error": (now**2).sum()}]
    caution, most_cautious = 0.1, 1e4
    smallest_gain = 1  # less than what is typically lost when one parameter is one standard error off (appendix B.4)
    gain = np.inf
    while gain > smallest_gain:
        slope = slopes(s, observed, xg_weight, now)
        curvature, downhill = slope @ slope.T, -slope @ now.ravel()
        own_effect = np.diag(curvature).clip(1)  # a parameter without any effect stays where it is
        gain = -np.inf
        while gain < 0 and caution < most_cautious:
            steps = best_steps(curvature + caution * np.diag(own_effect), downhill)
            new = moved_by(s, dict(zip(limits(s), steps, strict=True)))
            gaps_after = gaps(new, observed, xg_weight)
            gain = path[-1]["error"] - (gaps_after**2).sum()
            caution *= 10 if gain < 0 else 0.1
        if gain > 0:
            s, now = new, gaps_after
            path.append({**s, "error": (now**2).sum()})
    return pd.DataFrame(path)
