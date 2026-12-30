"""The fitted parameters: their symbols in the book, where searches start, and the best fits."""

import numpy as np
import pandas as pd

from football_urn_model.fitting import limits, moved_by


def symbols() -> dict[str, str]:
    """List the fitted parameters and their symbols in the book, without dollar signs.

    Returns
    -------
    dict
        Parameter to symbol.

    """
    return {
        "tempo_urn_red": "m_t",
        "match_urn_size": "M_u",
        "home_balls": "x_H",
        "who_shoots_draws": "K_s",
        "lead_fewer_draws": "K_L",
        "attacker_draws": "K_a",
        "defender_draws": "K_d",
        "lead_fewer_defender_draws": "K_T",
        "ordinary_urn_white": "w_o",
        "big_chance_urn_white": "w_b",
        "drift": r"\sigma",
        "first_sd": r"\tau_1",
        "promoted_mean": r"\mu_2",
        "promoted_sd": r"\tau_2",
    }


def as_text(name: str, value: float) -> str:
    """Write a parameter's value as in the book, where the drift is a share of the skill pool.

    Parameters
    ----------
    name : str
        The parameter.
    value : float
        The value.

    Returns
    -------
    str
        The text.

    """
    if name == "drift":
        return f"{value / 100_000:.5f}"
    return f"{value:.0f}" if value == round(value) else f"{value:.3g}"


def random_start(s: dict[str, int], seed: int) -> dict[str, int]:
    """Draw a starting point where every fitted parameter is between 60% and 165% of its true value.

    Parameters
    ----------
    s : dict
        The true parameters.
    seed : int
        Seeds the draws.

    Returns
    -------
    dict
        The parameters to start from. The mean skill of promoted teams is up to 50 red balls from its true value.

    """
    rng = np.random.default_rng(seed)
    changes = {name: round(s[name] * (np.exp(rng.uniform(-0.5, 0.5)) - 1)) for name in limits(s)}
    changes["promoted_mean"] = int(rng.integers(-50, 51))
    return moved_by(s, changes)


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
