"""Section 8.4: the fitted urn model against Elo and fixed rates on the validation season, 2024/25.

All of them are fitted on the ten training seasons. The urn model is run with the best fit for every weight lambda,
and the weight is chosen by the rule in section 7.9. Writes to results/chapter8 the predictions for the season,
predictions.csv, and the comparisons, comparisons.csv. The chosen fit goes to
src/football_urn_model/parameters/fitted.json:

    uv run python -m scripts.validation
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from football_urn_model.comparison import compare, elo, fit_elo, fixed_rates, log_scores, results
from football_urn_model.data import load_seasons
from football_urn_model.fitting import observe, predict_results
from scripts.shared.book import markdown_table, save_figure, save_results, write_between_markers
from scripts.shared.parameters import as_text, best_fits, best_weight, symbols


def main() -> None:
    """Predict the season with every model, compare the urn models with the other two, and choose one of them.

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
    show_chosen_fit()


def show_chosen_fit() -> None:
    """Save the parameters of the chosen fit, and show them and how well they predict in the book."""
    fitted = best_fits()[best_weight()]
    path = Path("src/football_urn_model/parameters/fitted.json")
    path.write_text(json.dumps(fitted, indent=4) + "\n", encoding="utf-8")
    print(f"Wrote {path}: {fitted}")

    chapter = "docs/book/08-fitting-to-real-data.md"
    write_between_markers([parameter_table()], chapter, "table 8.2 parameters")
    write_between_markers([comparison_table()], chapter, "table 8.4")
    draw_calibration()


def parameter_table() -> str:
    """Lay out the fitted parameters and their spread across the searches.

    Returns
    -------
    str
        The table as Markdown.

    """
    fits = pd.read_csv("results/chapter8/fits.csv")
    ends = fits[fits["xg_weight"].eq(best_weight())].sort_values("error")
    near = ends[ends["error"] < ends["error"].min() + 5]
    rows = []
    for name, symbol in symbols().items():
        ranges = [
            f"{as_text(name, values.min())} to {as_text(name, values.max())}" for values in (near[name], ends[name])
        ]
        rows.append([f"${symbol}$", as_text(name, ends[name].iloc[0]), *ranges])
    header = ["Parameter", "Best fit", f"The {len(near)} best searches", f"All {len(ends)} searches"]
    return markdown_table("The fitted parameters", header, rows)


def comparison_table() -> str:
    """Lay out the comparison of the chosen urn model with Elo and the fixed rates.

    Returns
    -------
    str
        The table as Markdown.

    """
    comparisons = pd.read_csv("results/chapter8/comparisons.csv")
    chosen = comparisons[comparisons["model"].eq(f"Urn model, {best_weight():g}")]
    chosen = chosen[chosen["other"].isin(["Elo", "Fixed rates"])].sort_values("seasons", ascending=False)
    rows = []
    for row in chosen.to_dict("records"):
        better = "The urn model is better" if row["mean"] > 0 else "The other model is better"
        conclusion = better if abs(row["mean"]) > row["accuracy"] else "Cannot tell"
        numbers = [f"{row[name]:.4f}" for name in ("score", "other_score", "mean", "spread", "accuracy")]
        rows.append([row["seasons"], row["other"], *numbers, conclusion])
    header = [
        "Seasons",
        "Other model",
        "Score, urn",
        "Score, other",
        "Mean of Δ",
        "$s_\\Delta$",
        "Accuracy d",
        "Conclusion",
    ]
    return markdown_table("The urn model against Elo and fixed rates", header, rows)


def draw_calibration() -> None:
    """Draw how often outcomes happened in the validation season against how probable each model said they were."""
    predictions = pd.read_csv("results/chapter8/predictions.csv")
    models = {f"Urn model, {best_weight():g}": "Urn model", "Elo": "Elo", "Fixed rates": "Fixed rates"}
    figure = make_subplots(cols=3, subplot_titles=list(models.values()), shared_yaxes=True, horizontal_spacing=0.03)
    for col, model in enumerate(models, start=1):
        of_model = predictions[predictions["model"].eq(model)]
        predicted = of_model[["home_win", "draw", "away_win"]].to_numpy()
        happened = np.eye(3)[of_model["result"]]
        events = pd.DataFrame({"predicted": predicted.ravel(), "happened": happened.ravel()})
        bins = events.groupby((events["predicted"] * 10).astype(int)).agg(["mean", "size"])
        share, size = bins["happened"]["mean"], bins["happened"]["size"]
        error = 2 * np.sqrt(bins["predicted"]["mean"] * (1 - bins["predicted"]["mean"]) / size)
        honest = go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            line={"color": "#8a8a8a", "dash": "dot", "width": 1.5},
            name="As often as predicted",
            showlegend=col == 1,
        )
        dots = go.Scatter(
            x=bins["predicted"]["mean"],
            y=share,
            error_y={"array": error, "thickness": 1.5, "width": 0},
            mode="markers+text",
            text=size,
            textposition="bottom right",
            marker={"color": "#257de0", "size": 8},
            name="Outcomes in 2024/25 and their number, with two standard errors to each side",
            showlegend=col == 1,
        )
        figure.add_traces([honest, dots], rows=1, cols=col)
    figure.update_xaxes(title_text="Predicted probability", range=[0, 1], tickformat=".0%")
    figure.update_xaxes(tickvals=[0, 0.2, 0.4, 0.6, 0.8])
    figure.update_yaxes(range=[0, 1.05], tickformat=".0%")
    figure.update_yaxes(title_text="Share that happened", col=1)
    save_figure(figure, "8-calibration", height=560)


if __name__ == "__main__":
    main()
