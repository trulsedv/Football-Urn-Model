"""M1A: chapter 4's formulas for nine matchups, with the example parameters (appendix B.1).

Each value combines the formulas of chapter 4 over the match urns that the skill pools can give. Writes the Formula
column, results/chapter4/formulas.csv:

    uv run python -m scripts.chapter4_formulas
"""

from pathlib import Path

import numpy as np
import pandas as pd

from football_urn_model.mechanics import (
    central_moments,
    follow_goals,
    follow_shots,
    goal_moments,
    goal_probabilities,
    home_shot_probability,
    hypergeometric,
    result_probabilities,
    shot_counts,
    xg_moments,
)
from football_urn_model.simulate import load_parameters


def main() -> None:
    """Compute and save the Formula column."""
    s = load_parameters("example")
    urns = np.arange(s["match_urn_size"] + 1)
    given_urns = moments_given_match_urns(s, urns)

    columns = []
    for (strength, home_team), red_balls in example_matchups().items():
        home_urns, away_urns = hypergeometric(np.array(red_balls), s["skill_pool_size"], s["match_urn_size"])
        weights = np.outer(home_urns, away_urns)
        moments = average_over_match_urns(given_urns, weights)
        columns.append(matchup_rows(moments, strength, home_team))
        counts, results = given_urns["Result"]
        probabilities = weighted_average(results, weights * counts)
        columns.append(result_rows(probabilities, strength, home_team))
    save_column(pd.concat(columns, ignore_index=True), "formulas")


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


def result_rows(probabilities: np.ndarray, strength: str, home_team: str) -> pd.DataFrame:
    """Lay out one matchup's results as rows of a column of the tables of appendix B.1.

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
    """Write one of chapter 4's result files.

    Parameters
    ----------
    column : pd.DataFrame
        The rows to write.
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
