"""Appendix B.3: what one season can tell apart. The comparisons of section 7.9 in ten simulated leagues.

Each league has ten training seasons, a validation season and a test season, like the real data. The urn model with the
true parameters is compared with Elo, with fixed rates, and with urn models where one parameter is wrong. Writes
results/chapter7/validation.csv:

    uv run python -m scripts.check_one_season
"""

from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from football_urn_model.comparison import compare, elo, fit_elo, fixed_rates, log_scores
from football_urn_model.fitting import observe, predict_results
from scripts.shared.book import markdown_table, save_results, write_between_markers
from scripts.shared.league import play_seasons, true_parameters


def main() -> None:
    """Compare the models in ten leagues, and write the comparisons into the book."""
    with ProcessPoolExecutor(max_workers=10) as pool:
        comparisons = pd.concat(pool.map(compare_in_league, range(10)))
    save_results(comparisons, "validation", chapter=7)

    table = validation_table(pd.read_csv("results/chapter7/validation.csv"))
    write_between_markers([table], "docs/book/B-data-and-checks.md", "table B.3 validation")


def compare_in_league(league: int) -> pd.DataFrame:
    """Play a league, and compare the true urn model with the others on the validation and the test season.

    Parameters
    ----------
    league : int
        The number of the league, which seeds the draws.

    Returns
    -------
    pd.DataFrame
        One row per season and other model: league, season, other, and the values of `compare`.

    """
    s = true_parameters()
    seasons = 12
    matches, shots = play_seasons(s, seasons, seed=100 + league)
    observed = observe(matches, shots)
    matches = observed.matches
    is_training = matches["season"].lt(seasons - 2).to_numpy()

    predictions = {
        "Elo": elo(matches, fit_elo(matches[is_training])),
        "Fixed rates": fixed_rates(matches, is_training),
    }
    # Twice as many draws to decide who shoots would be more than a match urn holds, so that case is left out.
    changes = [("Half", "drift"), ("Twice", "drift"), ("Half", "who_shoots_draws"), ("Half", "home_balls")]
    for size, name in [*changes, ("Twice", "home_balls")]:
        value = s[name] // 2 if size == "Half" else 2 * s[name]
        predictions[f"{size} {name}"] = predict_results(s | {name: value}, observed)
    true_scores = log_scores(predict_results(s, observed), matches)
    rows = []
    for other, probabilities in predictions.items():
        scores = log_scores(probabilities, matches)
        for name, season in (("validation", seasons - 2), ("test", seasons - 1)):
            in_season = matches["season"].eq(season).to_numpy()
            comparison = compare(true_scores[in_season], scores[in_season])
            rows.append({"league": league, "season": name, "other": other, **comparison})
    return pd.DataFrame(rows)


def validation_table(validation: pd.DataFrame) -> str:
    """Lay out how the true urn model compares with other models in one season.

    Parameters
    ----------
    validation : pd.DataFrame
        The results of every league, from `compare_in_league`.

    Returns
    -------
    str
        The table as Markdown.

    """
    rows = []
    names = {"drift": r"$\sigma$", "who_shoots_draws": "$K_s$", "home_balls": "$x_H$"}
    for other in validation["other"].unique():
        seasons = validation[validation["other"].eq(other)]
        size, _, parameter = other.partition(" ")
        label = f"{size} {names[parameter]}" if parameter in names else other
        better = seasons["mean"].gt(seasons["accuracy"]).sum()
        worse = seasons["mean"].lt(-seasons["accuracy"]).sum()
        means = [f"{value:.4f}" for value in seasons[["mean", "accuracy"]].mean()]
        rows.append([label, *means, str(better), str(len(seasons) - better - worse), str(worse)])
    header = ["Compared with", "Mean of Δ", "Accuracy d", "Above d", "Between", "Below -d"]
    title = "The true urn model against others, on average over twenty simulated seasons"
    return markdown_table(title, header, rows)


if __name__ == "__main__":
    main()
