"""The fitted model next to the Premier League in the training seasons (section 8.3).

Each match counts with the match urns that the model found probable before it was played, so the values are averages
of real predictions. The best fit with each weight is run in the same way. Writes to results/chapter8 the nine groups
of matches, model_groups.csv, the 27 cells by game state, model_cells.csv, and the share of the shots with each xG,
xg_shares.csv. The fitted parameters go to
src/football_urn_model/parameters/fitted.json:

    uv run python -m scripts.chapter8_premier_league
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from football_urn_model.fitting import Observations, follow_teams, observe
from football_urn_model.mechanics import (
    big_chance_probability,
    follow_shots,
    goal_probabilities,
    home_shot_probability,
    xg_moments,
    xg_probabilities,
)
from football_urn_model.prediction import match_urn_pairs
from scripts.book import save_results
from scripts.chapter4_formulas import average_over_match_urns, example_matchups, matchup_rows, moments_given_match_urns
from scripts.chapter4_premier_league import load_matches
from scripts.chapter8_compare import best_fits, best_weight


def main() -> None:
    """Save the fitted parameters, and compute what the model gives with them and with the other weights."""
    fits = best_fits()
    fitted = fits[best_weight()]
    path = Path("src/football_urn_model/parameters/fitted.json")
    path.write_text(json.dumps(fitted, indent=4) + "\n", encoding="utf-8")
    print(f"Wrote {path}: {fitted}")

    matches, shots = load_matches()
    observed = observe(matches, shots[~shots["is_own_goal"]])
    models = {"fitted": fitted, **{f"weight {weight:g}": s for weight, s in fits.items()}}
    groups, cells, shares = zip(*(model_values(s, matches, observed) for s in models.values()), strict=True)
    save_results(pd.concat(groups, keys=models, names=["model"]).reset_index("model"), "model_groups", chapter=8)
    save_results(pd.concat(cells, keys=models, names=["model"]).reset_index("model"), "model_cells", chapter=8)
    of_xg = pd.DataFrame({"xg": np.arange(101) / 100, **dict(zip(models, shares, strict=True))})
    save_results(of_xg, "xg_shares", chapter=8)


def model_values(
    s: dict[str, int],
    matches: pd.DataFrame,
    observed: Observations,
) -> tuple[pd.DataFrame, pd.DataFrame, np.ndarray]:
    """Compute what a model gives for the matches, from what it believed before each of them.

    Parameters
    ----------
    s : dict
        The parameters.
    matches : pd.DataFrame
        The matches and their groups, from `load_matches`.
    observed : Observations
        The same matches, and the shots.

    Returns
    -------
    tuple
        The values of the nine groups, the means of the 27 cells, and the share of the shots with each xG.

    """
    before, tables = follow_teams(s, observed)
    pairs = match_urn_pairs(before, tables)
    in_groups = [
        matches["strength"].eq(strength) & matches["home_team_is"].eq(home_team)
        for strength, home_team in example_matchups()
    ]
    weights = np.array([pairs[in_group].sum(axis=0) for in_group in in_groups])
    given_urns = moments_given_match_urns(s, tables.urns)
    groups = [
        matchup_rows(average_over_match_urns(given_urns, of_group), strength, home_team)
        for (strength, home_team), of_group in zip(example_matchups(), weights, strict=True)
    ]
    cells = values_by_game_state(s, tables.urns, weights)
    return pd.concat(groups, ignore_index=True), cells, shares_by_xg(s, tables.urns, weights.sum(axis=0))


def values_by_game_state(s: dict[str, int], urns: np.ndarray, weights: np.ndarray) -> pd.DataFrame:
    """Compute the home share of shots and the average xG in the 27 cells.

    Parameters
    ----------
    s : dict
        The parameters.
    urns : np.ndarray
        The numbers of red balls drawn into a match urn to compute for.
    weights : np.ndarray
        How much each pair of match urns counts, by group, home m_u and away m_u.

    Returns
    -------
    pd.DataFrame
        One row per quantity and cell.

    """
    home_shots, away_shots = shots_by_game_state(s, urns)
    home_xg, away_xg = xg_moments(s, urns)[:, :, 0]  # by whether the shooting team leads
    of_urns = {
        "home": home_shots,
        "away": away_shots,
        "home_xg": home_shots * home_xg[[0, 1, 0]],
        "away_xg": away_shots * away_xg[[0, 0, 1]],
    }
    sums = {name: np.einsum("sjk,gjk->gs", values, weights) for name, values in of_urns.items()}
    means = [
        sums["home"] / (sums["home"] + sums["away"]),
        sums["home_xg"] / sums["home"],
        sums["away_xg"] / sums["away"],
    ]
    names = {
        "quantity": ["Home share of shots", "xG of a home shot", "xG of an away shot"],
        "strength": ["Low", "Middle", "High"],
        "home_team": ["Weaker", "Equal", "Stronger"],
        "game_state": ["Level", "Home team leads", "Away team leads"],
    }
    rows = pd.MultiIndex.from_product(list(names.values()), names=list(names))
    return pd.DataFrame({"value": np.ravel(means)}, index=rows).reset_index()


def shots_by_game_state(s: dict[str, int], urns: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute the expected number of home and away shots in each game state (appendix B.1).

    Parameters
    ----------
    s : dict
        The parameters.
    urns : np.ndarray
        The numbers of red balls drawn into a match urn to compute for.

    Returns
    -------
    tuple
        The home and the away shots, by game state (level, home team leads, away team leads), home m_u and away m_u.

    """
    home_shot = home_shot_probability(s, urns)
    shots, _ = follow_shots(s, home_shot, *goal_probabilities(home_shot, xg_moments(s, urns)[:, :, 0]))
    return shots * home_shot, shots * (1 - home_shot)


def shares_by_xg(s: dict[str, int], urns: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Compute how all the shots are spread over the xG values.

    Parameters
    ----------
    s : dict
        The parameters.
    urns : np.ndarray
        The numbers of red balls drawn into a match urn to compute for.
    weights : np.ndarray
        How much each pair of match urns counts, by home m_u and away m_u.

    Returns
    -------
    np.ndarray
        The share of the shots with each xG, in whole hundredths from 0 to 1.

    """
    home_shots, away_shots = shots_by_game_state(s, urns)
    of_home, of_away = big_chance_probability(s, urns)  # by whether the shooting team leads
    big_chances = home_shots * of_home[[0, 1, 0]] + away_shots * of_away[[0, 0, 1]]
    big = (big_chances * weights).sum() / ((home_shots + away_shots) * weights).sum()
    of_ordinary, of_big = xg_probabilities(s)
    return np.pad((1 - big) * of_ordinary + big * of_big, 1)


if __name__ == "__main__":
    main()
