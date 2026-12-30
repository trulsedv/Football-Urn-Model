"""Check chapter 5's calculation against the simulator and against the same calculation done the long way.

The lookup tables say how likely each kind of shot is for given match urns and a given game state, which is compared
with shots played by the simulator. The inference takes two shortcuts: it only uses some of the possible match urns, and
it updates the beliefs without going through every pair of skill pools. Both are compared with the long way. Writes
results/chapter5/check.csv, and xg_evidence.csv with what each xG says about the shooting team:

    uv run python -m scripts.chapter5_check
"""

from collections import Counter
from collections.abc import Generator
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np
import pandas as pd

from football_urn_model.inference import lookup_tables, match_likelihoods, update, xg_densities
from football_urn_model.mechanics import (
    big_chance_probability,
    home_shot_probability,
    hypergeometric,
    xg_probabilities,
)
from football_urn_model.simulate import choose_shot_urn, fill_shot_urns, load_parameters, simulate_match, who_shoots
from scripts.book import save_results
from scripts.chapter5_estimates import even_belief


def main() -> None:
    """Run both checks with the rough-fit parameters."""
    s = load_parameters("rough_fit")
    typical = [round(s["match_urn_size"] * s[skill] / s["skill_pool_size"]) for skill in ("red_min", "red_max")]
    urns = [(typical[0], typical[1]), (typical[1], typical[0])]
    with ProcessPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(compare_with_simulator, product(urns, (-1, 0, 1))))
    check = pd.DataFrame(rows)
    check["shortcut_gap"] = compare_with_long_way(s)
    save_results(check, "check", chapter=5)
    print(check.to_string(index=False))
    save_results(xg_evidence(s), "xg_evidence", chapter=5)


def compare_with_simulator(case: tuple[tuple[int, int], int]) -> dict[str, float]:
    """Compare chapter 4's formulas, as the inference uses them, with 200,000 simulated shots.

    Parameters
    ----------
    case : tuple
        The red balls in the home and the away team's match urn, without the home team's extra balls, and the home
        team's lead.

    Returns
    -------
    dict
        The case, the number of kinds of shot (team, kind of chance and xG) compared, how many of them the simulator
        gives within two standard errors of the formulas, and the largest gap in standard errors.

    """
    (home_red, away_red), lead = case
    s = load_parameters("rough_fit")
    shots = 200_000
    rng = np.random.default_rng(1)
    home_size, away_size = s["match_urn_size"] + s["home_balls"], s["match_urn_size"]
    urns = {True: (home_red + s["home_balls"], home_size), False: (away_red, away_size)}
    played = Counter(play_shot(urns, lead, s, rng) for _ in range(shots))
    kinds = pd.DataFrame({"expected": kinds_of_shot(np.array([home_red, away_red]), lead, s)})
    kinds["simulated"] = [played[kind] / shots for kind in kinds.index]

    fewest_expected = 20  # with fewer shots the standard error means little
    kinds = kinds[kinds["expected"] * shots >= fewest_expected]
    standard_errors = np.sqrt(kinds["expected"] * (1 - kinds["expected"]) / shots)
    gaps = (kinds["simulated"] - kinds["expected"]).abs() / standard_errors
    return {
        "home_red": home_red,
        "away_red": away_red,
        "lead": lead,
        "kinds_of_shot": len(gaps),
        "within_two": gaps.lt(2).sum(),
        "largest_gap": gaps.max(),
    }


def kinds_of_shot(match_urns: np.ndarray, lead: int, s: dict[str, int]) -> Counter[tuple[bool, bool, float]]:
    """Compute how probable each kind of shot is, with chapter 4's formulas.

    Parameters
    ----------
    match_urns : np.ndarray
        The red balls in the home and the away team's match urn, without the home team's extra balls.
    lead : int
        The home team's lead: 1, 0 or -1.
    s : dict
        The model parameters.

    Returns
    -------
    Counter
        The probability of each kind of shot, named as `play_shot` returns it.

    """
    home_shot = home_shot_probability(s, match_urns)[lead, 0, 1]
    big_chances = big_chance_probability(s, match_urns)
    xg = xg_probabilities(s)
    probabilities = Counter()
    for is_home, is_big_chance, red in product((True, False), (True, False), range(1, s["shot_urn_size"])):
        leads = lead > 0 if is_home else lead < 0
        big_chance = big_chances[int(not is_home), int(leads), 0, 1]
        shooter = home_shot if is_home else 1 - home_shot
        kind = big_chance if is_big_chance else 1 - big_chance
        probability = shooter * kind * xg[int(is_big_chance), red - 1]
        probabilities[is_home, is_big_chance, red / s["shot_urn_size"]] = probability
    return probabilities


def play_shot(
    urns: dict[bool, tuple[int, int]],
    lead: int,
    s: dict[str, int],
    rng: np.random.Generator,
) -> tuple[bool, bool, float]:
    """Play one shot with the simulator's own functions.

    Parameters
    ----------
    urns : dict
        Whether it is the home team's, to the match urn as (red, size).
    lead : int
        The home team's goals minus the away team's.
    s : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    tuple
        Whether the home team shot, whether it was a big chance, and its xG.

    """
    is_home = last_value(who_shoots(urns, lead, s, rng))
    shooter_leads = lead > 0 if is_home else lead < 0
    shot_urns = last_value(fill_shot_urns(s, rng))
    is_big_chance = last_value(choose_shot_urn(urns, s, rng, is_home=is_home, shooter_leads=shooter_leads))
    return is_home, is_big_chance, shot_urns[is_big_chance] / s["shot_urn_size"]


def last_value[Value](steps: Generator[tuple, None, Value]) -> Value:
    """Run one of the simulator's generators to its end.

    Parameters
    ----------
    steps : Generator
        The steps of the draw.

    Returns
    -------
    Value
        What the generator returns after its last step.

    """
    while True:
        try:
            next(steps)
        except StopIteration as stop:
            return stop.value


def compare_with_long_way(s: dict[str, int]) -> float:
    """Compare the update after a match with Bayes' rule over every match urn and pair of skill pools.

    Parameters
    ----------
    s : dict
        The model parameters.

    Returns
    -------
    float
        The largest difference in the probability of any skill, for either team, as a share of the largest probability.

    """
    shots = pd.DataFrame(simulate_match(s["red_max"], s["red_min"], s, np.random.default_rng(1))).assign(match=0)
    belief = even_belief(s)
    tables = lookup_tables(s, belief[np.newaxis])
    home, away = update(belief, belief, match_likelihoods(s, tables, shots)[0], tables.match_urns)

    of_skills = hypergeometric(np.arange(len(belief)), s["skill_pool_size"], s["match_urn_size"])
    urns = np.arange(s["match_urn_size"] + 1)
    home_shot = np.nan_to_num(home_shot_probability(s, urns))  # 0 where who shoots is never decided
    every = tables._replace(
        urns=urns,
        match_urns=of_skills[:, urns],
        shooter=np.stack([home_shot, 1 - home_shot]),
        big_chance=big_chance_probability(s, urns),
    )
    of_pairs = every.match_urns @ match_likelihoods(s, every, shots)[0] @ every.match_urns.T
    after = np.outer(belief, belief) * of_pairs
    after /= after.sum()
    gaps = np.concatenate([after.sum(axis=1) - home, after.sum(axis=0) - away])
    return np.abs(gaps).max() / home.max()


def xg_evidence(s: dict[str, int]) -> pd.DataFrame:
    """Compute how much the xG of a home shot at a level score says about the home team's match urn.

    Parameters
    ----------
    s : dict
        The model parameters.

    Returns
    -------
    pd.DataFrame
        One row per xG, with times_more_probable: how many times more probable the xG is from a match urn one standard
        deviation above the average than from one as far below. The average is that of a team between red_min and
        red_max, and the away team's match urn is average.

    """
    red_share = (s["red_min"] + s["red_max"]) / 2 / s["skill_pool_size"]
    not_drawn = 1 - s["match_urn_size"] / s["skill_pool_size"]
    average = s["match_urn_size"] * red_share
    spread = np.sqrt(average * (1 - red_share) * not_drawn)
    match_urns = np.round([average - spread, average, average + spread]).astype(int)
    big = big_chance_probability(s, match_urns)[0, 0, :, 1]

    xg = np.arange(1, 100) / 100
    of_ordinary, of_big = xg_densities(s, xg)
    worse, _, better = (1 - big[:, np.newaxis]) * of_ordinary + big[:, np.newaxis] * of_big
    return pd.DataFrame({"xg": xg, "times_more_probable": better / worse})


if __name__ == "__main__":
    main()
