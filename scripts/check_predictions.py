"""Section 6.5: the predictions of chapter 6 against simulated matches between teams whose skill is known.

Uses the fitted parameters. Writes results/chapter6/matchups.csv:

    uv run python -m scripts.check_predictions
"""

from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np
import pandas as pd

from football_urn_model.inference import lookup_tables
from football_urn_model.prediction import (
    average,
    big_chance_shares,
    count_table,
    match_urn_pairs,
    mean_xg,
    result_table,
)
from football_urn_model.simulate import load_parameters, simulate_match
from scripts.shared.book import markdown_table, save_results, write_between_markers


def main() -> None:
    """Predict and play the three matchups, and put them next to each other in the book."""
    s = load_parameters("fitted")
    weak, middle, strong = 604, 613, 622
    matchups = {
        "Weak against strong": (weak, strong),
        "Two equal teams": (middle, middle),
        "Strong against weak": (strong, weak),
    }
    batches = 40  # of 5,000 matches each
    with ProcessPoolExecutor(max_workers=10) as pool:
        played = list(pool.map(play_batch, product(matchups.values(), range(batches))))
    rows = []
    for number, (name, skills) in enumerate(matchups.items()):
        of_matchup = pd.DataFrame(played[number * batches : (number + 1) * batches])
        values = pd.DataFrame({"formula": predict(skills, s), "simulation": of_matchup.mean()})
        values["standard_error"] = of_matchup.std() / np.sqrt(batches)
        rows.append(values.rename_axis("quantity").reset_index().assign(matchup=name))
    save_results(pd.concat(rows), "matchups", chapter=6)

    table = matchup_table(pd.read_csv("results/chapter6/matchups.csv"))
    write_between_markers([table], "docs/book/06-prediction.md", "table 6.5")


def predict(skills: tuple[int, int], s: dict[str, int]) -> dict[str, float]:
    """Predict a match between two teams whose skill is known, with the formulas of chapter 6.

    Parameters
    ----------
    skills : tuple
        The red balls in the home and the away team's skill pool.
    s : dict
        The model parameters.

    Returns
    -------
    dict
        Quantity to its predicted value.

    """
    beliefs = np.eye(s["skill_pool_size"] + 1)[list(skills)]
    tables = lookup_tables(s, beliefs)
    pairs = match_urn_pairs(beliefs[np.newaxis], tables)

    counts = average(pairs, count_table(s, tables))[0]
    xg = mean_xg(s, big_chance_shares(s, pairs, tables))[0]
    result = average(pairs, result_table(s, tables))[0]
    number = np.arange(counts.shape[1])
    means = counts @ number
    spreads = np.sqrt(counts @ number**2 - means**2)
    return dict(zip(quantities(), [*means, *spreads, *xg.ravel(), *result], strict=True))


def quantities() -> list[str]:
    """Name what is compared, in order.

    Returns
    -------
    list
        The names.

    """
    teams = ("home", "away")
    game_states = ("level", "home team leads", "away team leads")
    return [
        *(f"Shots, {team} team" for team in teams),
        *(f"Shots, {team} team, standard deviation" for team in teams),
        *(f"xG of {team} shot, {state}" for team in teams for state in game_states),
        "Home win",
        "Draw",
        "Away win",
    ]


def play_batch(batch: tuple[tuple[int, int], int]) -> dict[str, float]:
    """Play 5,000 matches between the same two teams with the simulator.

    Parameters
    ----------
    batch : tuple
        The two teams' red balls, and the number of the batch, which seeds the draws.

    Returns
    -------
    dict
        Quantity to its average over the matches.

    """
    s = load_parameters("fitted")
    skills, number = batch
    rng = np.random.default_rng([*skills, number])
    matches = 5_000
    shots = pd.DataFrame(
        [{"match": match, **shot} for match in range(matches) for shot in simulate_match(*skills, s, rng)],
    )
    shots["state"] = np.sign(shots["lead"])

    counts = pd.crosstab(shots["match"], shots["is_home"])
    xg = shots.groupby(["is_home", "state"])["xg"].mean()
    of_states = [xg[is_home, state] for is_home in (True, False) for state in (0, 1, -1)]
    last = shots.groupby("match").tail(1)
    lead = last["lead"] + last["is_goal"] * np.where(last["is_home"], 1, -1)
    result = [(lead > 0).mean(), (lead == 0).mean(), (lead < 0).mean()]
    values = [*counts.mean()[::-1], *counts.std(ddof=0)[::-1], *of_states, *result]  # the home team first
    return dict(zip(quantities(), values, strict=True))


def matchup_table(matchups: pd.DataFrame) -> str:
    """Lay out the formulas next to the simulated matches.

    Parameters
    ----------
    matchups : pd.DataFrame
        The formulas and the simulated matches.

    Returns
    -------
    str
        The table as Markdown, and a sentence on how well the two agree.

    """
    names = matchups["matchup"].unique()
    rows = []
    for quantity in matchups["quantity"].unique():
        places = 2 if quantity.startswith("Shots") else 4
        of_quantity = matchups[matchups["quantity"].eq(quantity)].set_index("matchup")
        pairs = of_quantity.loc[names, ["formula", "simulation"]].to_numpy()
        rows.append([quantity, *(f"{value:.{places}f}" for value in pairs.ravel())])
    header = ["Quantity", *(f"{name}, {source}" for name in names for source in ("formula", "simulated"))]
    gaps = (matchups["simulation"] - matchups["formula"]).abs() / matchups["standard_error"]
    sentence = (
        f"The formula lies within two standard errors of the simulation for {gaps.lt(2).sum()} of the {len(gaps)} "
        f"values, and the largest gap is {gaps.max():.1f} standard errors."
    )
    return f"{markdown_table('Predictions from known skill, and simulated matches', header, rows)}\n\n{sentence}"


if __name__ == "__main__":
    main()
