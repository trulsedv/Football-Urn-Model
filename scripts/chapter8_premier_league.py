"""The fitted model next to the Premier League in the training seasons, as for the rough fit in appendix B.3.

Each match counts with the match urns that the model found probable before it was played, so the values are averages
of real predictions. The rough fit is run in the same way, so that the two can be compared, and so is the best fit
with each weight. Writes to results/chapter8 the nine groups of matches, model_groups.csv, the 27 cells by game state,
model_cells.csv, and the share of the shots with each xG, xg_shares.csv. The fitted parameters go to
src/football_urn_model/parameters/fitted.json:

    uv run python -m scripts.chapter8_premier_league
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from football_urn_model.fitting import Observations, follow_teams, observe
from football_urn_model.prediction import match_urn_pairs
from scripts.chapter4_formulas import example_matchups
from scripts.chapter4_premier_league import load_matches
from scripts.chapter4_rough_fit import fitted_column, order_cells, shot_values
from scripts.chapter5_estimates import save_results
from scripts.chapter7_league import true_parameters
from scripts.chapter8_compare import best_fits, best_weight


def main() -> None:
    """Save the fitted parameters, and compute what the model gives with them, the rough fit and the other weights."""
    fits = best_fits()
    fitted = fits[best_weight()]
    path = Path("src/football_urn_model/parameters/fitted.json")
    path.write_text(json.dumps(fitted, indent=4) + "\n", encoding="utf-8")
    print(f"Wrote {path}: {fitted}")

    matches, shots = load_matches()
    observed = observe(matches, shots[~shots["is_own_goal"]])
    models = {"fitted": fitted, "rough_fit": true_parameters()}
    models |= {f"weight {weight:g}": s for weight, s in fits.items()}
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
    values, _, shares = shot_values(s, tables.urns, weights)
    real_cells = pd.read_csv("results/chapter4/game_state_cells.csv")
    cells = order_cells(real_cells[real_cells["statistic"].eq("Mean")]).assign(value=values.ravel())
    return fitted_column(s, tables.urns, weights), cells.drop(columns=["statistic", "standard_error"]), shares


if __name__ == "__main__":
    main()
