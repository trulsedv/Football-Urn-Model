"""Compare the fitted urn model with Elo and fixed rates on the validation season, 2024/25 (section 7.9).

All of them are fitted on the ten training seasons. The urn model is run with the best fit for every weight lambda.
Writes to results/chapter8 the predictions for the season, predictions.csv, and the comparisons, comparisons.csv:

    uv run python -m scripts.chapter8_compare
"""

import pandas as pd

from football_urn_model.comparison import compare, elo, fit_elo, fixed_rates, log_scores, results
from football_urn_model.data import load_seasons
from football_urn_model.fitting import observe, predict_results
from scripts.chapter5_estimates import save_results


def main() -> None:
    """Predict the season with every model, and compare the urn models with the other two.

    The training seasons are compared too. The urn model is fitted on their shots, and the other two on their results.
    """
    season = 2024
    matches, shots = load_seasons(range(2014, season + 1))
    observed = observe(matches, shots[~shots["is_own_goal"]])
    matches = observed.matches
    is_training = matches["season"].lt(2024).to_numpy()
    in_season = matches["season"].eq(season).to_numpy()

    others = {"Elo": elo(matches, fit_elo(matches[is_training])), "Fixed rates": fixed_rates(matches, is_training)}
    urn_models = {f"Urn model, {weight:g}": predict_results(s, observed) for weight, s in best_fits().items()}
    probabilities = {**others, **urn_models}
    scores = {name: log_scores(of_model, matches) for name, of_model in probabilities.items()}

    predictions = [
        pd.DataFrame(of_model[in_season], columns=["home_win", "draw", "away_win"]).assign(
            model=name,
            result=results(matches)[in_season],
            score=scores[name][in_season],
        )
        for name, of_model in probabilities.items()
    ]
    save_results(pd.concat(predictions), "predictions", chapter=8)

    comparisons = [
        {
            "seasons": seasons,
            "model": urn_model,
            "other": other,
            "score": scores[urn_model][included].mean(),
            "other_score": scores[other][included].mean(),
            **compare(scores[urn_model][included], scores[other][included]),
        }
        for seasons, included in (("Training", is_training), ("Validation", in_season))
        for urn_model in urn_models
        for other in probabilities
        if other != urn_model
    ]
    save_results(pd.DataFrame(comparisons), "comparisons", chapter=8)
    print(pd.DataFrame(comparisons).round(4).to_string())


def best_fits() -> dict[float, dict[str, int]]:
    """Read the parameters with the lowest error for every weight lambda.

    Returns
    -------
    dict
        Weight to parameters.

    """
    fits = pd.read_csv("results/chapter8/fits.csv").sort_values("error").drop_duplicates("xg_weight")
    parameters = fits.sort_values("xg_weight").set_index("xg_weight").drop(columns=["error", "moves"])
    return parameters.to_dict("index")


def best_weight() -> float:
    """Choose the weight lambda (section 7.9).

    One season cannot tell similar models apart. Among the weights that it cannot tell from its best one, the choice is
    therefore the one that predicts the results of the training seasons best. These results are not part of the error.

    Returns
    -------
    float
        The weight.

    """
    comparisons = pd.read_csv("results/chapter8/comparisons.csv")
    in_validation = comparisons[comparisons["seasons"].eq("Validation")]
    best = in_validation.loc[in_validation["score"].idxmax(), "model"]
    behind = in_validation[in_validation["other"].eq(best)]
    as_good = [best, *behind.loc[-behind["mean"] < behind["accuracy"], "model"]]
    in_training = comparisons[comparisons["seasons"].eq("Training") & comparisons["model"].isin(as_good)]
    chosen = in_training.loc[in_training["score"].idxmax(), "model"]
    return float(chosen.removeprefix("Urn model, "))


if __name__ == "__main__":
    main()
