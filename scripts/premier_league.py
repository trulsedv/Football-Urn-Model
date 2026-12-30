"""Section 8.3: the fitted model next to the Premier League in the training seasons.

Each match counts with the match urns that the model found probable before it was played, so the values are averages
of real predictions. The best fit with each weight is run in the same way. Writes to results/chapter4 the real values
of the nine groups of matches, premier_league.csv, and how the shots are spread over the xG, xg_ranges.csv. Writes
to results/chapter8 what the model gives for the nine groups, model_groups.csv, for the 27 cells by game state,
model_cells.csv, and for the spread over the xG, xg_shares.csv:

    uv run python -m scripts.premier_league
"""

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
from scripts.shared.book import markdown_table, save_results, write_between_markers
from scripts.shared.nine_groups import (
    average_over_match_urns,
    describe_matches,
    example_matchups,
    load_matches,
    match_sums,
    matchup_rows,
    moments_given_match_urns,
)
from scripts.shared.nine_groups_figure import draw_figure, quantity_titles
from scripts.shared.parameters import best_fits, best_weight


def main() -> None:
    """Describe the Premier League, compute what the model gives with each weight, and compare them in the book."""
    matches, shots = load_matches()
    shots = shots[~shots["is_own_goal"]]
    describe_premier_league(matches, shots)

    fits = best_fits()
    observed = observe(matches, shots)
    models = {"fitted": fits[best_weight()], **{f"weight {weight:g}": s for weight, s in fits.items()}}
    groups, cells, shares = zip(*(model_values(s, matches, observed) for s in models.values()), strict=True)
    save_results(pd.concat(groups, keys=models, names=["model"]).reset_index("model"), "model_groups", chapter=8)
    save_results(pd.concat(cells, keys=models, names=["model"]).reset_index("model"), "model_cells", chapter=8)
    of_xg = pd.DataFrame({"xg": np.arange(101) / 100, **dict(zip(models, shares, strict=True))})
    save_results(of_xg, "xg_shares", chapter=8)

    groups, cells = read_groups(), read_cells()
    chapter = "docs/book/08-fitting-to-real-data.md"
    write_between_markers([weight_table(groups, cells)], chapter, "table 8.2 weights")
    write_between_markers([gap_table(groups, cells)], chapter, "table 8.3")
    write_between_markers([xg_table()], chapter, "table 8.3 xg")
    sources = {"premier_league": "Premier League, with two standard errors to each side", "fitted": "Fitted model"}
    draw_figure(groups, sources, "8-premier-league")


def describe_premier_league(matches: pd.DataFrame, shots: pd.DataFrame) -> None:
    """Save the real values of the nine groups of matches, and how the shots are spread over the xG.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches and their groups, from `load_matches`.
    shots : pd.DataFrame
        The shots, without own goals.

    """
    columns = []
    for strength, home_team in example_matchups():
        in_group = matches["strength"].eq(strength) & matches["home_team_is"].eq(home_team)
        columns.append(describe_matches(real_match_sums(matches[in_group], shots), strength, home_team))
    save_results(pd.concat(columns, ignore_index=True), "premier_league", chapter=4)
    save_results(xg_ranges(shots), "xg_ranges", chapter=4)


def real_match_sums(group: pd.DataFrame, shots: pd.DataFrame) -> np.ndarray:
    """Sum up every match of a group.

    Parameters
    ----------
    group : pd.DataFrame
        The matches.
    shots : pd.DataFrame
        All shots.

    Returns
    -------
    np.ndarray
        The result of `match_sums` for every match. Goals are the match result's, so they include own goals.

    """
    shots_of_match = dict(list(shots.groupby("game_id")))
    sums = []
    for match in group.to_dict("records"):
        match_shots = shots_of_match[match["game_id"]]
        is_home, xg = match_shots["is_home"].to_numpy(), match_shots["xg"].to_numpy()
        sums.append(match_sums(is_home, xg, match["home_goals"], match["away_goals"]))
    return np.array(sums)


def xg_ranges(shots: pd.DataFrame) -> pd.DataFrame:
    """Compute the share of the shots in ten ranges of xG, with standard errors.

    Parameters
    ----------
    shots : pd.DataFrame
        All shots except own goals.

    Returns
    -------
    pd.DataFrame
        One row per range: its lowest and highest xG in hundredths, the share of the shots and its standard error.

    """
    edges = [0, 5, 10, 15, 20, 30, 40, 50, 60, 70, 101]
    hundredths = (100 * shots["xg"]).round()
    ranges = pd.cut(hundredths, edges, right=False, labels=False)
    counts = pd.crosstab(shots["game_id"], ranges).to_numpy()

    # Shots in the same match are not independent, so the standard error is computed from whole matches.
    shots_per_match = counts.sum(axis=1, keepdims=True)
    shares = counts.sum(axis=0) / counts.sum()
    misses = counts - shares * shots_per_match
    standard_errors = np.sqrt((misses**2).sum(axis=0)) / counts.sum()
    highest = [edge - 1 for edge in edges[1:]]
    return pd.DataFrame({"low": edges[:-1], "high": highest, "share": shares, "standard_error": standard_errors})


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


def read_groups() -> pd.DataFrame:
    """Put the nine groups of matches side by side for the Premier League and the models.

    Returns
    -------
    pd.DataFrame
        One row per quantity, group and statistic: premier_league, premier_league_error, fitted and
        the best fit with each weight.

    """
    keys = ["quantity", "strength", "home_team", "statistic"]
    names = {"value": "premier_league", "standard_error": "premier_league_error"}
    real = pd.read_csv("results/chapter4/premier_league.csv").rename(columns=names)
    models = pd.read_csv("results/chapter8/model_groups.csv").pivot_table(index=keys, columns="model", values="value")
    return real.merge(models.reset_index(), on=keys)


def read_cells() -> pd.DataFrame:
    """Put the means of the 27 cells side by side for the Premier League and the models.

    Returns
    -------
    pd.DataFrame
        One row per quantity and cell, with the columns of `read_groups`.

    """
    keys = ["quantity", "strength", "home_team", "game_state"]
    names = {"value": "premier_league", "standard_error": "premier_league_error"}
    real = pd.read_csv("results/chapter4/game_state_cells.csv").rename(columns=names)
    models = pd.read_csv("results/chapter8/model_cells.csv").pivot_table(index=keys, columns="model", values="value")
    return real[real["statistic"].eq("Mean")].merge(models.reset_index(), on=keys)


def weight_table(groups: pd.DataFrame, cells: pd.DataFrame) -> str:
    """Lay out how well the fit with each weight predicts results and matches the Premier League.

    Parameters
    ----------
    groups : pd.DataFrame
        The result of `read_groups`.
    cells : pd.DataFrame
        The result of `read_cells`.

    Returns
    -------
    str
        The table as Markdown.

    """
    comparisons = pd.read_csv("results/chapter8/comparisons.csv")
    scores = comparisons.drop_duplicates(["seasons", "model"]).pivot_table(
        index="model",
        columns="seasons",
        values="score",
        sort=False,
    )
    validation = comparisons[comparisons["seasons"].eq("Validation")]
    behind = validation[validation["other"].eq(scores["Validation"].idxmax())].set_index("model")
    standard_errors = pd.read_csv("results/chapter8/predictions.csv").groupby("model")["score"].sem()
    share = groups[groups["quantity"].eq("S") & groups["statistic"].eq("Standard deviation")]
    rows = []
    for model, of_model in scores.iterrows():
        weight = str(model).removeprefix("Urn model, ")
        gap = "" if model not in behind.index else f"{behind['mean'][model]:.4f} ± {behind['accuracy'][model]:.4f}"
        score = f"{of_model['Validation']:.4f} ± {standard_errors[model]:.4f}"
        numbers = [score, gap, f"{of_model['Training']:.4f}"]
        distance = typical_gap(pd.concat([groups, cells]), f"weight {weight}")
        rows.append([weight, *numbers, distance, f"{share[f'weight {weight}'].mean():.3f}"])
    header = [
        "λ",
        "Score, validation season, with standard error",
        "Against the best, with accuracy d",
        "Score, training seasons",
        "Typical gap (section 8.3)",
        "SD of the home share of shots",
    ]
    table = markdown_table("The best fit with each weight", header, rows)
    return f"{table}\n\nIn the Premier League, the last column is {share['premier_league'].mean():.3f}."


def gap_table(groups: pd.DataFrame, cells: pd.DataFrame) -> str:
    """Lay out how far the fitted model is from the Premier League.

    Parameters
    ----------
    groups : pd.DataFrame
        The result of `read_groups`.
    cells : pd.DataFrame
        The result of `read_cells`.

    Returns
    -------
    str
        The table as Markdown.

    """
    parts = {}
    for quantity, title in quantity_titles().items():
        of_quantity = groups[groups["quantity"].eq(quantity)]
        for statistic in of_quantity["statistic"].unique():
            parts[title, statistic] = of_quantity[of_quantity["statistic"].eq(statistic)]
    for quantity in cells["quantity"].unique():
        parts[f"{quantity}, 27 cells", "Mean"] = cells[cells["quantity"].eq(quantity)]
    parts["All", ""] = pd.concat([groups, cells])
    rows = [[*names, typical_gap(part, "fitted")] for names, part in parts.items()]
    header = ["Quantity", "Statistic", "Typical gap"]
    title = "Typical gap between the fitted model and the Premier League, in standard errors"
    return markdown_table(title, header, rows)


def typical_gap(values: pd.DataFrame, model: str) -> str:
    """Find the root mean square gap between a model and the Premier League, in standard errors.

    Parameters
    ----------
    values : pd.DataFrame
        Some rows of `read_groups` or `read_cells`.
    model : str
        The model's column.

    Returns
    -------
    str
        The gap as text.

    """
    gaps = (values[model] - values["premier_league"]) / values["premier_league_error"]
    return f"{np.sqrt((gaps**2).mean()):.1f}"


def xg_table() -> str:
    """Lay out how the shots are spread over ranges of xG.

    Returns
    -------
    str
        The table as Markdown.

    """
    shares = pd.read_csv("results/chapter8/xg_shares.csv")
    ranges = pd.read_csv("results/chapter4/xg_ranges.csv")
    fitted = np.add.reduceat(shares["fitted"].to_numpy(), ranges["low"].to_numpy())
    rows = [
        [f"{low / 100:.2f} to {high / 100:.2f}", f"{real:.1%}", f"{model:.1%}"]
        for (low, high, real, _), model in zip(ranges.to_numpy(), fitted, strict=True)
    ]
    return markdown_table("Share of shots by xG", ["xG", "Premier League", "Fitted model"], rows)


if __name__ == "__main__":
    main()
