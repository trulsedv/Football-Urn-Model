"""M3A: the predictions of chapter 6 next to two million simulated matches of each of three matchups, from given skills.

Uses the rough-fit parameters. The matches are played by the rules of section 4.1, many at a time, and share no code
with the formulas. Writes results/chapter6/matchups.csv:

    uv run python -m scripts.chapter6_matchups
"""

from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np
import pandas as pd

from football_urn_model.inference import lookup_tables
from football_urn_model.prediction import average, count_table, match_urn_pairs, mean_xg, result_table, surplus_of_shots
from football_urn_model.simulate import load_parameters
from scripts.chapter5_estimates import save_results


def main() -> None:
    """Predict and play the three matchups, and save both."""
    s = load_parameters("rough_fit")
    weak, strong = s["red_min"], s["red_max"]
    middle = (weak + strong) // 2
    matchups = {
        "Weak against strong": (weak, strong),
        "Two equal teams": (middle, middle),
        "Strong against weak": (strong, weak),
    }
    batches = 40  # of 50,000 matches each
    with ProcessPoolExecutor(max_workers=10) as pool:
        played = list(pool.map(play_batch, product(matchups.values(), range(batches))))
    rows = []
    for number, (name, skills) in enumerate(matchups.items()):
        of_matchup = pd.DataFrame(played[number * batches : (number + 1) * batches])
        values = pd.DataFrame({"formula": predict(skills, s), "simulation": of_matchup.mean()})
        values["standard_error"] = of_matchup.std() / np.sqrt(batches)
        rows.append(values.rename_axis("quantity").reset_index().assign(matchup=name))
    results = pd.concat(rows)
    save_results(results, "matchups", chapter=6)
    gaps = (results["simulation"] - results["formula"]).abs() / results["standard_error"]
    print(results.to_string(index=False))
    print(f"{gaps.lt(2).sum()} of {len(gaps)} within two standard errors, the largest gap is {gaps.max():.1f}")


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
    xg = mean_xg(s, surplus_of_shots(s, pairs, tables))[0]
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
    """Play 50,000 matches between the same two teams, all of them one shot at a time.

    Parameters
    ----------
    batch : tuple
        The two teams' red balls, and the number of the batch, which seeds the draws.

    Returns
    -------
    dict
        Quantity to its average over the matches.

    """
    s = load_parameters("rough_fit")
    matches = 50_000
    skills = np.array(batch[0])
    rng = np.random.default_rng([*skills, batch[1]])

    # The columns are the home and the away team, here and below.
    urns = rng.hypergeometric(skills, s["skill_pool_size"] - skills, s["match_urn_size"], (matches, 2))
    urns[:, 0] += s["home_balls"]
    number_of_shots = rng.binomial(s["rounds"], s["tempo_urn_red"] / s["tempo_urn_size"], matches)  # from the tempo urn

    lead = np.zeros(matches, dtype=int)
    shots = np.zeros((matches, 2))
    xg = np.zeros((2, 2, 3))  # the sum of the xG and the number of shots, by team and game state
    for shot in range(number_of_shots.max()):
        playing = np.flatnonzero(number_of_shots > shot)
        state = np.sign(lead[playing])
        team, xg_of_shot = play_shot(urns[playing], state, s, rng)
        lead[playing] += np.where(team == 0, 1, -1) * (rng.random(len(playing)) < xg_of_shot)
        shots[playing, team] += 1
        np.add.at(xg[0], (team, state), xg_of_shot)
        np.add.at(xg[1], (team, state), 1)

    values = [*shots.mean(axis=0), *shots.std(axis=0), *(xg[0] / xg[1]).ravel()]
    values += [(lead > 0).mean(), (lead == 0).mean(), (lead < 0).mean()]
    return dict(zip(quantities(), values, strict=True))


def play_shot(
    urns: np.ndarray,
    state: np.ndarray,
    s: dict[str, int],
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    """Play the next shot of many matches: who shoots, which kind of chance it is, and how good it is.

    Parameters
    ----------
    urns : np.ndarray
        The red balls in the home and the away team's match urn, in each match.
    state : np.ndarray
        1 where the home team leads, 0 where the score is level and -1 where the away team leads.
    s : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    tuple
        The team that shoots, 0 for the home team and 1 for the away team, and the xG of the shot, for each match.

    """
    white = s["match_urn_size"] + np.array([s["home_balls"], 0]) - urns
    leads = np.stack([state > 0, state < 0], axis=1)
    draws = s["who_shoots_draws"] - s["lead_fewer_draws"] * leads
    drawn = np.zeros_like(urns)
    while (drawn[:, 0] == drawn[:, 1]).any():
        tied = drawn[:, 0] == drawn[:, 1]
        drawn[tied] = rng.hypergeometric(urns[tied], white[tied], draws[tied])
    shooter = drawn.argmax(axis=1)

    match = np.arange(len(urns))
    extra_red = s["lead_extra_red"] * leads[match, shooter]
    is_big = rng.integers(s["chance_urn_size"] + extra_red) < s["chance_urn_red"] + extra_red
    drawn_for = rng.hypergeometric(urns[match, shooter], white[match, shooter], s["attacker_draws"])
    drawn_against = rng.hypergeometric(urns[match, 1 - shooter], white[match, 1 - shooter], s["defender_draws"])
    urn_size = np.where(is_big, s["big_chance_urn_size"], s["ordinary_urn_size"])
    first_red = np.where(is_big, s["big_chance_urn_red"], s["ordinary_urn_red"])
    urn_red = np.minimum(first_red + np.maximum(drawn_for - drawn_against, 0), urn_size - 1)
    return shooter, urn_red / urn_size


if __name__ == "__main__":
    main()
