"""M1A: chapter 4's formulas for the nine matchups of appendix B.4, with the example parameters.

Each value combines the formulas of sections 4.3 to 4.7 over the match urns that the skill pools can give, as appendix
B.4 describes. Writes the Formula column, results/chapter4/formulas.csv:

    uv run python -m scripts.chapter4_formulas
"""

from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

from football_urn_model.simulate import load_parameters


def main() -> None:
    """Compute and save the Formula column."""
    s = load_parameters("example")
    given_urns = moments_given_match_urns(s)
    results = result_given_match_urns(given_urns, s["rounds"])

    columns = []
    for (strength, home_team), (home_red, away_red) in example_matchups().items():
        home_urns = match_urn_probabilities(s, [home_red])
        away_urns = match_urn_probabilities(s, [away_red])
        weights = home_urns.T @ away_urns
        moments = average_over_match_urns(given_urns, weights)
        columns.append(matchup_rows(moments, strength, home_team))
        pair_weights = weights * given_urns["N"][0]
        probabilities = (results * pair_weights).sum(axis=(1, 2)) / pair_weights.sum()
        columns.append(result_rows(probabilities, strength, home_team))

    formulas = pd.concat(columns, ignore_index=True)
    save_column(formulas, "formulas")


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


def hypergeometric(red: np.ndarray, size: int, draws: int) -> np.ndarray:
    """Compute the probability of each number of red balls when drawing without replacement.

    The binomial coefficients are computed through their logarithms, which is fast and works for large urns.

    Parameters
    ----------
    red : np.ndarray
        Red balls in the urn, one value for each urn to compute.
    size : int
        Balls in the urn.
    draws : int
        Balls drawn.

    Returns
    -------
    np.ndarray
        A row for each urn, and a column for each number of red balls from 0 to `draws`.

    """
    log_factorials = np.append(0, np.cumsum(np.log(np.arange(1, size + 1))))
    red = np.asarray(red)[:, np.newaxis]
    red_drawn = np.arange(draws + 1)
    white_drawn = draws - red_drawn
    red_left = red - red_drawn
    white_left = size - red - white_drawn

    # A draw is impossible if it would leave fewer than 0 balls of a colour; its logarithm is then not used.
    possible = (red_left >= 0) & (white_left >= 0)
    log_red_ways = log_factorials[red] - log_factorials[red_drawn] - log_factorials[red_left.clip(0)]
    log_white_ways = log_factorials[size - red] - log_factorials[white_drawn] - log_factorials[white_left.clip(0)]
    log_all_ways = log_factorials[size] - log_factorials[draws] - log_factorials[size - draws]
    return np.where(possible, np.exp(log_red_ways + log_white_ways - log_all_ways), 0)


def match_urn_probabilities(s: dict[str, int], skills: list[int]) -> np.ndarray:
    """Section 4.3: compute the probability of each number of red balls drawn into a match urn.

    Parameters
    ----------
    s : dict
        The model parameters.
    skills : list
        Red balls in the skill pool, m_s, one value for each team to compute.

    Returns
    -------
    np.ndarray
        A row for each team, and a column for each number of red balls from 0 to M_u.

    """
    return hypergeometric(np.array(skills), s["skill_pool_size"], s["match_urn_size"])


def draw_probabilities(s: dict[str, int], draws: int) -> tuple[np.ndarray, np.ndarray]:
    """Compute the probability of each number of red balls drawn from every possible match urn.

    Parameters
    ----------
    s : dict
        The model parameters.
    draws : int
        Balls drawn from the match urn.

    Returns
    -------
    tuple
        The home and the away team's probabilities: a row for each m_u from 0 to M_u, a column for each number drawn.

    """
    size, home_balls = s["match_urn_size"], s["home_balls"]
    red = np.arange(size + 1)
    home = hypergeometric(red + home_balls, size + home_balls, draws)
    away = hypergeometric(red, size, draws)
    return home, away


def moments_given_match_urns(s: dict[str, int]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Compute the moments of every quantity for every pair of match urns, as in appendix B.4, "Given the match urns".

    A pair of match urns is a row (the home team's m_u) and a column (the away team's m_u).

    Parameters
    ----------
    s : dict
        The model parameters.

    Returns
    -------
    dict
        For each quantity, how much each pair of match urns counts, and its mean, mean square and mean cube. A pair
        counts by the team's chance of taking a shot for the xG of a shot, and by 1 for the rest.

    """
    attacks, big_chances = who_shoots(s)
    xg = {team: shot_xg(s, team, attacks[team], big_chances[team]) for team in ("H", "A")}

    # Each round gives a goal with probability gamma (section 4.7).
    n, p_t = s["rounds"], s["tempo_urn_red"] / s["tempo_urn_size"]
    gamma = {team: p_t * attacks[team] * xg[team][0] for team in ("H", "A")}

    # The pairs in which who shoots is never decided are left out.
    counts = np.where(attacks["H"] + attacks["A"] > 0, 1.0, 0.0)
    return {
        "N": (counts, binomial_moments(n, np.full_like(counts, p_t))),
        "S": (counts, home_share(n, p_t, attacks["H"])),
        "xG_H": (attacks["H"], xg["H"]),
        "xG_A": (attacks["A"], xg["A"]),
        "G_H": (counts, binomial_moments(n, gamma["H"])),
        "G_A": (counts, binomial_moments(n, gamma["A"])),
    }


def who_shoots(s: dict[str, int]) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """Section 4.5: compute which team takes a shot, and whether it is a big chance.

    Parameters
    ----------
    s : dict
        The model parameters.

    Returns
    -------
    tuple
        For each team ("H" and "A"), the probability that it attacks (q and 1 - q), and that the shot is its big
        chance (beta_H and beta_A). Both are 0 when every draw is a tie: both match urns all red, or both all white.

    """
    home, away = draw_probabilities(s, s["who_shoots_draws"])
    red_balls = np.arange(s["who_shoots_draws"] + 1)
    margin = np.subtract.outer(red_balls, red_balls)
    b = s["big_chance_margin"]

    decided = 1 - home @ (margin == 0) @ away.T
    decided[-1, -1] = np.inf  # both match urns all red: every draw is a tie
    if s["home_balls"] == 0:
        decided[0, 0] = np.inf  # both match urns all white
    attacks = {"H": home @ (margin > 0) @ away.T / decided, "A": home @ (margin < 0) @ away.T / decided}
    big_chances = {"H": home @ (margin >= b) @ away.T / decided, "A": home @ (margin <= -b) @ away.T / decided}
    return attacks, big_chances


def shot_xg(s: dict[str, int], team: str, attacks: np.ndarray, big_chances: np.ndarray) -> np.ndarray:
    """Section 4.6: compute the moments of the xG of one team's shots, ordinary and big chances together.

    Parameters
    ----------
    s : dict
        The model parameters.
    team : str
        The attacking team, "H" or "A".
    attacks : np.ndarray
        The probability that the team attacks, for every pair of match urns.
    big_chances : np.ndarray
        The probability that the shot is the team's big chance, for every pair of match urns.

    Returns
    -------
    np.ndarray
        Mean, mean square and mean cube, for every pair of match urns; 0 where the team never attacks.

    """
    home_attack, away_attack = draw_probabilities(s, s["attacker_draws"])
    home_defence, away_defence = draw_probabilities(s, s["defender_draws"])
    share_big = np.divide(big_chances, attacks, out=np.zeros_like(attacks), where=attacks > 0)

    moments = []
    for power in (1, 2, 3):
        ordinary, big = xg_values(s, "ordinary") ** power, xg_values(s, "big_chance") ** power
        if team == "H":
            ordinary_mean = home_attack @ ordinary @ away_defence.T
            big_mean = home_attack @ big @ away_defence.T
        else:
            ordinary_mean = home_defence @ ordinary.T @ away_attack.T
            big_mean = home_defence @ big.T @ away_attack.T
        moments.append((1 - share_big) * ordinary_mean + share_big * big_mean)
    return np.array(moments)


def xg_values(s: dict[str, int], kind: str) -> np.ndarray:
    """Section 4.6: compute the xG for every attacking draw and defending draw.

    Parameters
    ----------
    s : dict
        The model parameters.
    kind : str
        The kind of shot, "ordinary" or "big_chance".

    Returns
    -------
    np.ndarray
        The values g(k_a, k_d), with k_a as rows and k_d as columns.

    """
    red, white = s[f"{kind}_marked_red"], s[f"{kind}_marked_white"]
    k_a = np.arange(s["attacker_draws"] + 1)[:, np.newaxis]
    k_d = np.arange(s["defender_draws"] + 1)
    c = np.minimum(k_a, k_d)
    return (red + k_a - c) / (red + white + s["attacker_draws"] - c)


def result_given_match_urns(given_urns: dict[str, tuple[np.ndarray, np.ndarray]], n: int) -> np.ndarray:
    """Compute the probability of each result for every pair of match urns, as in appendix B.4.

    Parameters
    ----------
    given_urns : dict
        The result of `moments_given_match_urns`.
    n : int
        Rounds per match.

    Returns
    -------
    np.ndarray
        The probability of a home win, a draw and an away win, for every pair of match urns.

    """
    home_goal = given_urns["G_H"][1][0] / n
    away_goal = given_urns["G_A"][1][0] / n
    no_goal = 1 - home_goal - away_goal

    # The probability of each goal difference, from -n to n, after one round more at a time.
    difference = np.zeros((2 * n + 1, *home_goal.shape))
    difference[n] = 1
    for _ in range(n):
        home_scores = home_goal * np.roll(difference, 1, axis=0)
        away_scores = away_goal * np.roll(difference, -1, axis=0)
        difference = no_goal * difference + home_scores + away_scores
    return np.array([difference[n + 1 :].sum(axis=0), difference[n], difference[:n].sum(axis=0)])


def home_share(n: int, p_t: float, q: np.ndarray) -> np.ndarray:
    """Sections 4.4 and 4.5: compute the moments of the home share of shots, for matches with at least one shot.

    Parameters
    ----------
    n : int
        Rounds per match.
    p_t : float
        Probability of a shot in a round.
    q : np.ndarray
        Probability that the home team takes a shot, for every pair of match urns.

    Returns
    -------
    np.ndarray
        Mean, mean square and mean cube, for every pair of match urns.

    """
    shots = np.arange(1, n + 1)
    hits = np.array([comb(n, j) * p_t**j * (1 - p_t) ** (n - j) for j in shots])
    probabilities = hits / hits.sum()
    inverse = (probabilities / shots).sum()  # E[1/N]
    inverse_square = (probabilities / shots**2).sum()  # E[1/N^2]
    return raw_moments(q, q * (1 - q) * inverse, q * (1 - q) * (1 - 2 * q) * inverse_square)


def binomial_moments(n: int, p: np.ndarray) -> np.ndarray:
    """Compute the moments of a binomial count.

    Parameters
    ----------
    n : int
        Number of trials.
    p : np.ndarray
        Probability of a success.

    Returns
    -------
    np.ndarray
        Mean, mean square and mean cube.

    """
    variance = n * p * (1 - p)
    return raw_moments(n * p, variance, variance * (1 - 2 * p))


def raw_moments(mean: np.ndarray, variance: np.ndarray, third: np.ndarray) -> np.ndarray:
    """Turn central moments into mean, mean square and mean cube, which can be averaged over match urns.

    Parameters
    ----------
    mean : np.ndarray
        Mean.
    variance : np.ndarray
        Variance.
    third : np.ndarray
        Third central moment.

    Returns
    -------
    np.ndarray
        Mean, mean square and mean cube.

    """
    return np.array([mean, variance + mean**2, third + 3 * mean * variance + mean**3])


def central_moments(raw: np.ndarray) -> np.ndarray:
    """Turn mean, mean square and mean cube into the statistics of the tables.

    Parameters
    ----------
    raw : np.ndarray
        Mean, mean square and mean cube.

    Returns
    -------
    np.ndarray
        Mean, standard deviation and skewness.

    """
    mean, square, cube = raw
    variance = square - mean**2
    third = cube - 3 * mean * variance - mean**3
    standard_deviation = np.sqrt(variance)
    return np.array([mean, standard_deviation, third / standard_deviation**3])


def average_over_match_urns(
    given_urns: dict[str, tuple[np.ndarray, np.ndarray]],
    weights: np.ndarray,
) -> dict[str, np.ndarray]:
    """Average every quantity over the pairs of match urns, as in appendix B.4, "Over the match urns".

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
    result = {}
    for quantity, (counts, raw) in given_urns.items():
        pair_weights = weights * counts
        average = (raw * pair_weights).sum(axis=(1, 2)) / pair_weights.sum()
        result[quantity] = central_moments(average)
    return result


def matchup_rows(moments: dict[str, np.ndarray], strength: str, home_team: str) -> pd.DataFrame:
    """Lay out one matchup's values as rows of a column of the tables of appendices B.1 and B.4.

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


def result_rows(probabilities: np.ndarray, strength: str, home_team: str) -> pd.DataFrame:
    """Lay out one matchup's results as rows of a column of the tables of appendix B.4.

    Parameters
    ----------
    probabilities : np.ndarray
        The probability of a home win, a draw and an away win.
    strength : str
        The teams' combined strength: "Low", "Middle" or "High".
    home_team : str
        The home team against the away team: "Weaker", "Equal" or "Stronger".

    Returns
    -------
    pd.DataFrame
        One row per result.

    """
    rows = pd.DataFrame({"statistic": ["Home win", "Draw", "Away win"], "value": probabilities})
    rows["quantity"] = "Result"
    rows["strength"] = strength
    rows["home_team"] = home_team
    return rows[["quantity", "strength", "home_team", "statistic", "value"]]


def save_column(column: pd.DataFrame, name: str) -> None:
    """Write one column of the tables of appendices B.1 and B.4.

    Parameters
    ----------
    column : pd.DataFrame
        One row per quantity, matchup and statistic.
    name : str
        The file's name in results/chapter4, without .csv.

    """
    folder = Path("results/chapter4")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.csv"
    column.to_csv(path, index=False, float_format="%.10g")
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
