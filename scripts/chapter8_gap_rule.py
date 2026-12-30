"""How much the rule for xG values between the two kinds of chance matters (section 5.5 and appendix B.7).

The rule lets the lowest value of a big chance count for the real xG below it, with a small weight. The matches are
predicted with the best fit for each weight lambda and with other weights in the rule, down to 0, which is no rule.
Writes results/chapter8/gap_rule.csv:

    uv run python -m scripts.chapter8_gap_rule
"""

from concurrent.futures import ProcessPoolExecutor
from itertools import product

import pandas as pd

from football_urn_model.comparison import compare, log_scores
from football_urn_model.data import load_seasons
from football_urn_model.fitting import follow_teams, observe
from football_urn_model.prediction import average, match_urn_pairs, result_table
from scripts.book import save_results
from scripts.chapter8_compare import best_fits


def main() -> None:
    """Predict the matches with every weight, and compare the scores with those of the rule as it is."""
    fits = best_fits()
    gap_weights = [0.01, 1, 0.1, 0.001, 1e-6, 0]
    cases = list(product(fits, gap_weights))
    with ProcessPoolExecutor(max_workers=10) as pool:
        scores = dict(zip(cases, pool.map(score_matches, cases), strict=True))

    season = 2024  # the validation season
    rows = []
    for (xg_weight, gap_weight), of_case in scores.items():
        with_rule = scores[xg_weight, 0.01]
        for seasons, is_included in (("Training", of_case.index < season), ("Validation", of_case.index == season)):
            included = of_case[is_included].to_numpy()
            gain = compare(included, with_rule[is_included].to_numpy())
            case = {"xg_weight": xg_weight, "gap_weight": gap_weight, "seasons": seasons}
            rows.append({**case, "score": included.mean(), "gain": gain["mean"], "accuracy": gain["accuracy"]})
    save_results(pd.DataFrame(rows), "gap_rule", chapter=8)
    print(pd.DataFrame(rows).round(4).to_string())


def score_matches(case: tuple[float, float]) -> pd.Series:
    """Predict every match from the matches before it, and score the predictions.

    Parameters
    ----------
    case : tuple
        The weight lambda, which decides the parameters, and the weight in the rule.

    Returns
    -------
    pd.Series
        The score of each match, with its season as the index.

    """
    xg_weight, gap_weight = case
    s = best_fits()[xg_weight]
    matches, shots = load_seasons(range(2014, 2025))
    observed = observe(matches, shots[~shots["is_own_goal"]])
    before, tables = follow_teams(s, observed, gap_weight)
    probabilities = average(match_urn_pairs(before, tables), result_table(s, tables))
    return pd.Series(log_scores(probabilities, matches), index=matches["season"])


if __name__ == "__main__":
    main()
