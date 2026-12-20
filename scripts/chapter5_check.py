"""Check chapter 5's calculation against the simulator and against the same calculation done the long way.

The lookup table says how likely each kind of shot is for given match urns, which is compared with shots played by the
simulator. The update after a match takes a shortcut, which is compared with the sum over every pair of skill pools.
Writes results/chapter5/check.csv:

    uv run python -m scripts.chapter5_check
"""

from collections import Counter
from collections.abc import Generator

import numpy as np
import pandas as pd

from football_urn_model.simulate import build_shot_urn, load_parameters, simulate_match, who_shoots
from scripts.chapter5_inference import even_belief, lookup_table, match_likelihood, save_results, update


def main() -> None:
    """Run both checks with the rough-fit parameters."""
    s = load_parameters("rough_fit")
    table = lookup_table(s)
    rows = [compare_with_simulator(home_red, away_red, s, table) for home_red, away_red in [(114, 125), (125, 114)]]
    check = pd.DataFrame(rows)
    check["update_gap"] = compare_with_long_way(s, table)
    save_results(check, "check")
    print(check.to_string(index=False))


def compare_with_simulator(
    home_red: int,
    away_red: int,
    s: dict[str, int],
    table: dict[str, np.ndarray],
) -> dict[str, float]:
    """Compare the lookup table with 200,000 simulated shots from one pair of match urns.

    Parameters
    ----------
    home_red : int
        Red balls in the home team's match urn, without its extra balls.
    away_red : int
        Red balls in the away team's match urn.
    s : dict
        The model parameters.
    table : dict
        The result of `lookup_table`.

    Returns
    -------
    dict
        The match urns, the number of kinds of shot (team and xG) compared, how many of them the simulator gives within
        two standard errors of the table, and the largest gap in standard errors.

    """
    shots = 200_000
    rng = np.random.default_rng(1)
    home_balls, size = s["home_balls"], s["match_urn_size"]
    urns = {True: (home_red + home_balls, size + home_balls), False: (away_red, size)}
    played = Counter(play_shot(urns, s, rng) for _ in range(shots))

    expected = np.stack([table["A"][:, home_red, away_red], table["H"][:, home_red, away_red]]).astype(float)
    simulated = np.zeros_like(expected)
    for (is_home, xg), count in played.items():
        simulated[int(is_home), np.searchsorted(table["values"], round(xg, 12))] = count / shots

    fewest_expected = 20  # with fewer shots the standard error means little
    often_enough = expected * shots >= fewest_expected
    standard_errors = np.sqrt(expected * (1 - expected) / shots)
    gaps = np.abs(simulated - expected)[often_enough] / (2 * standard_errors[often_enough])
    return {
        "home_red": home_red,
        "away_red": away_red,
        "kinds_of_shot": len(gaps),
        "within_two": (gaps < 1).sum(),
        "largest_gap": 2 * gaps.max(),
    }


def play_shot(urns: dict[bool, tuple[int, int]], s: dict[str, int], rng: np.random.Generator) -> tuple[bool, float]:
    """Play one shot with the simulator's own functions.

    Parameters
    ----------
    urns : dict
        Whether it is the home team's, to the match urn as (red, size).
    s : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    tuple
        Whether the home team shot, and the shot's xG.

    """
    home_shoots, margin = last_value(who_shoots(urns[True], urns[False], s["who_shoots_draws"], rng))
    is_home = bool(home_shoots)
    is_big_chance = margin >= s["big_chance_margin"]
    red, size = last_value(build_shot_urn(urns, s, rng, is_home=is_home, is_big_chance=is_big_chance))
    return is_home, red / size


def last_value(steps: Generator[tuple, None, tuple[int, int]]) -> tuple[int, int]:
    """Run one of the simulator's generators to its end.

    Parameters
    ----------
    steps : Generator
        The steps of the draw.

    Returns
    -------
    tuple
        What the generator returns after its last step.

    """
    while True:
        try:
            next(steps)
        except StopIteration as stop:
            return stop.value


def compare_with_long_way(s: dict[str, int], table: dict[str, np.ndarray]) -> float:
    """Compare the update after a match with Bayes' rule over every pair of skill pools, as section 5.6 writes it.

    Parameters
    ----------
    s : dict
        The model parameters.
    table : dict
        The result of `lookup_table`.

    Returns
    -------
    float
        The largest difference in the probability of any skill, for either team.

    """
    shots = pd.DataFrame(simulate_match(s["red_max"], s["red_min"], s, np.random.default_rng(1)))
    likelihood = match_likelihood(shots["is_home"].to_numpy(), shots["xg"].to_numpy(), table)
    match_urns = table["match_urns"]
    belief = even_belief(s)

    of_pairs = match_urns @ likelihood @ match_urns.T
    after = np.outer(belief, belief) * of_pairs
    after /= after.sum()
    home, away = update(belief, belief, likelihood, match_urns)
    return max(np.abs(after.sum(axis=1) - home).max(), np.abs(after.sum(axis=0) - away).max())


if __name__ == "__main__":
    main()
