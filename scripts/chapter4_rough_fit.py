"""The rough fit of appendix B.3, and the formulas of appendix B.1 with its parameters.

The fit makes the formulas come close to the training seasons in the 27 cells of appendix B.2, in the standard
deviation and skewness of the nine groups, and in how the shots are spread over the xG values. Writes the parameters,
src/football_urn_model/parameters/rough_fit.json, and to results/chapter4 the Rough fit column, rough_fit.csv, its
values in the 27 cells, rough_fit_cells.csv, its shots by xG, xg_shares.csv, and every search, searches.csv. Run
chapter4_premier_league and chapter4_game_state first:

    uv run python -m scripts.chapter4_rough_fit
"""

import json
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from operator import itemgetter
from pathlib import Path

import numpy as np
import pandas as pd

from football_urn_model.mechanics import (
    big_chance_probability,
    central_moments,
    follow_shots,
    goal_probabilities,
    home_shot_probability,
    hypergeometric,
    surplus_probability,
    xg_moments,
    xg_of_surplus,
)
from scripts.book import save_results
from scripts.chapter4_formulas import average_over_match_urns, example_matchups, matchup_rows, moments_given_match_urns
from scripts.chapter4_premier_league import load_matches


def main() -> None:
    """Fit the parameters from many starting points, and save the best fit and what the model gives with it."""
    matches, shots = load_matches()
    shots = shots[~shots["is_own_goal"]]
    mean_shots = len(shots) / len(matches)
    starts = [starting_parameters(mean_shots, *start) for start in product((6, 10, 15, 20, 30), (0.2, 0.4, 0.6))]
    with ProcessPoolExecutor(max_workers=10) as pool:
        fits = list(pool.map(search, starts))
    searches = pd.DataFrame([{"error": error, **s} for error, s in fits]).sort_values("error")
    save_results(searches, "searches", chapter=4)

    _, s = min(fits, key=itemgetter(0))
    path = Path("src/football_urn_model/parameters/rough_fit.json")
    path.write_text(json.dumps(s, indent=4) + "\n", encoding="utf-8")
    print(f"Wrote {path}: {s}")

    save_fitted_values(s, matches, shots)


def save_fitted_values(s: dict[str, int], matches: pd.DataFrame, shots: pd.DataFrame) -> None:
    """Compute what the model gives with the fitted parameters, and save it.

    Parameters
    ----------
    s : dict
        The parameters.
    matches : pd.DataFrame
        The matches, from `load_matches`.
    shots : pd.DataFrame
        The shots without own goals.

    """
    urns = likely_urns(s, every=True)
    weights = match_urn_weights(s, list_groups(matches), urns)
    save_results(fitted_column(s, urns, weights), "rough_fit", chapter=4)
    cells, _, shares = shot_values(s, urns, weights)
    real_cells = pd.read_csv("results/chapter4/game_state_cells.csv")
    fitted_cells = order_cells(real_cells[real_cells["statistic"].eq("Mean")]).assign(value=cells.ravel())
    save_results(fitted_cells.drop(columns=["statistic", "standard_error"]), "rough_fit_cells", chapter=4)
    real = (100 * shots["xg"]).round().astype(int).value_counts(normalize=True).reindex(range(101), fill_value=0)
    of_xg = pd.DataFrame({"xg": np.arange(101) / 100, "premier_league": real, "rough_fit": shares})
    save_results(of_xg, "xg_shares", chapter=4)


def starting_parameters(mean_shots: float, who_shoots_draws: int, red_share: float) -> dict[str, int]:
    """List the parameters fixed by design, and starting values for the rest.

    Parameters
    ----------
    mean_shots : float
        The mean number of shots in a match.
    who_shoots_draws : int
        Balls each team draws to decide who shoots, K_s.
    red_share : float
        The share of red balls in an average team's skill pool.

    Returns
    -------
    dict
        Parameter name to value.

    """
    pool, rounds, tempo_urn = 1500, 900, 9000
    average_red = round(red_share * pool)
    return {
        "skill_pool_size": pool,
        "rounds": rounds,
        "tempo_urn_size": tempo_urn,
        "tempo_urn_red": round(mean_shots * tempo_urn / rounds),
        "chance_urn_size": 1000,
        # From here on, the values are searched.
        "red_min": average_red - 50,
        "red_max": average_red + 50,
        "match_urn_size": 150,
        "home_balls": 4,
        "who_shoots_draws": who_shoots_draws,
        "lead_fewer_draws": 1,
        "chance_urn_red": 150,
        "lead_extra_red": 40,
        "attacker_draws": 30,
        "defender_draws": 26,
        "ordinary_urn_size": 94,
        "ordinary_urn_red": 2,
        "big_chance_urn_size": 21,
        "big_chance_urn_red": 6,
    }


def search(s: dict[str, int]) -> tuple[float, dict[str, int]]:
    """Change the parameters for as long as the error falls by at least a thousandth.

    The error is a sum of squared gaps. Each round finds how the gaps change with one ball more of each parameter, and
    from that the change of all the parameters together that should lower the error the most (the Levenberg-Marquardt
    method), rounded to whole balls. When that does not help, single parameters are changed a few balls at a time.

    Parameters
    ----------
    s : dict
        The starting parameters.

    Returns
    -------
    tuple
        The error and the fitted parameters.

    """
    matches, _ = load_matches()
    groups, real = list_groups(matches), read_real_values()
    error = (fit_gaps(s, groups, real) ** 2).sum()
    improved = True
    while improved:
        improved = False
        for list_steps in (combined_steps, single_steps):
            allowed = [tried for tried in list_steps(s, groups, real) if is_allowed(tried)]
            errors = [(fit_gaps(tried, groups, real) ** 2).sum() for tried in allowed]
            if min(errors) < 0.999 * error:
                error, s = min(errors), allowed[int(np.argmin(errors))]
                improved = True
                break
    print(f"Error {error:.0f} with {s}")
    return float(error), s


def combined_steps(
    s: dict[str, int],
    groups: list[np.ndarray],
    real: list[tuple[np.ndarray, np.ndarray]],
) -> list[dict[str, int]]:
    """List changes of all the searched parameters together, from bold to careful.

    Parameters
    ----------
    s : dict
        The parameters now.
    groups : list
        The result of `list_groups`.
    real : list
        The result of `read_real_values`.

    Returns
    -------
    list
        The parameters after each change.

    """
    names = searched_parameters()
    gaps = fit_gaps(s, groups, real)
    slopes = np.array([fit_gaps({**s, name: s[name] + 1}, groups, real) - gaps for name in names])
    curvature = slopes @ slopes.T
    steps = []
    for caution in 10.0 ** np.arange(-5, 3):
        step = np.linalg.solve(curvature + caution * np.diag(np.diag(curvature)), -slopes @ gaps)
        steps.append({**s, **{name: s[name] + round(change) for name, change in zip(names, step, strict=True)}})
    return steps


def single_steps(
    s: dict[str, int],
    _groups: list[np.ndarray],
    _real: list[tuple[np.ndarray, np.ndarray]],
) -> list[dict[str, int]]:
    """List changes of one parameter, or of two that work against each other.

    Parameters
    ----------
    s : dict
        The parameters now.

    Returns
    -------
    list
        The parameters after each change.

    """
    moves = [{name: 1} for name in searched_parameters()]
    moves += [
        {"red_min": 1, "red_max": 1},
        {"match_urn_size": 10, "home_balls": 1},
        {"who_shoots_draws": 5, "lead_fewer_draws": 1},
        {"attacker_draws": 1, "defender_draws": 1},
        {"ordinary_urn_size": 30, "ordinary_urn_red": 1},
        {"big_chance_urn_size": 1, "big_chance_urn_red": 1},
    ]
    sizes = [1, -1, 3, -3]
    return [
        {**s, **{name: s[name] + size * change for name, change in move.items()}} for move in moves for size in sizes
    ]


def searched_parameters() -> list[str]:
    """Name the parameters that the search changes.

    Returns
    -------
    list
        Their names.

    """
    return [
        "red_min",
        "red_max",
        "match_urn_size",
        "home_balls",
        "who_shoots_draws",
        "lead_fewer_draws",
        "chance_urn_red",
        "lead_extra_red",
        "attacker_draws",
        "defender_draws",
        "ordinary_urn_size",
        "ordinary_urn_red",
        "big_chance_urn_size",
        "big_chance_urn_red",
    ]


def is_allowed(s: dict[str, int]) -> bool:
    """Check that the parameters keep the limits of section 4.2.

    Parameters
    ----------
    s : dict
        The parameters.

    Returns
    -------
    bool
        Whether the search may use them.

    """
    largest_draw = max(s["who_shoots_draws"], s["attacker_draws"], s["defender_draws"])
    may_be_zero = {"home_balls", "lead_fewer_draws", "lead_extra_red"}
    return (
        min(value for name, value in s.items() if name not in may_be_zero) >= 1
        and min(s[name] for name in may_be_zero) >= 0
        and s["red_min"] < s["red_max"] < s["skill_pool_size"]
        and s["match_urn_size"] <= s["skill_pool_size"]
        and largest_draw <= s["match_urn_size"]
        and s["lead_fewer_draws"] < s["who_shoots_draws"]
        and s["chance_urn_red"] < s["chance_urn_size"]
        and s["ordinary_urn_red"] < s["ordinary_urn_size"]
        and s["big_chance_urn_red"] < s["big_chance_urn_size"]
        # The big chance's shot urn has the larger share of red balls.
        and s["ordinary_urn_red"] * s["big_chance_urn_size"] < s["big_chance_urn_red"] * s["ordinary_urn_size"]
    )


def read_real_values() -> list[tuple[np.ndarray, np.ndarray]]:
    """Read what the fit is compared with, in the order of `shot_values`.

    Returns
    -------
    list
        The real values and their standard errors: the means of the 27 cells, the standard deviations and skewnesses of
        the nine groups, and the shares of the shots in ten ranges of xG.

    """
    cells = pd.read_csv("results/chapter4/game_state_cells.csv")
    cells = order_cells(cells[cells["statistic"].eq("Mean")])
    groups = pd.read_csv("results/chapter4/premier_league.csv")
    groups = groups[groups["quantity"].isin(["S", "xG_H", "xG_A"]) & groups["statistic"].ne("Mean")]
    ranges = pd.read_csv("results/chapter4/xg_ranges.csv").rename(columns={"share": "value"})
    return [(rows["value"].to_numpy(), rows["standard_error"].to_numpy()) for rows in (cells, groups, ranges)]


def order_cells(cells: pd.DataFrame) -> pd.DataFrame:
    """Pick the home share of shots and the two xG quantities, and order the cells as `shot_values` does.

    Parameters
    ----------
    cells : pd.DataFrame
        One row per quantity and cell.

    Returns
    -------
    pd.DataFrame
        The rows by quantity, then group, then game state.

    """
    names = {
        "quantity": ["Home share of shots", "xG of a home shot", "xG of an away shot"],
        "strength": ["Low", "Middle", "High"],
        "home_team": ["Weaker", "Equal", "Stronger"],
        "game_state": ["Level", "Home team leads", "Away team leads"],
    }
    rows = pd.MultiIndex.from_product(list(names.values()), names=list(names))
    return cells.set_index(list(names)).reindex(rows).reset_index()


def list_groups(matches: pd.DataFrame) -> list[np.ndarray]:
    """List the scaled final points of the two teams in every match, for each of the nine groups.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches of `load_matches`.

    Returns
    -------
    list
        For each group, the home teams' scaled points as the first column and the away teams' as the second.

    """
    groups = matches.groupby(["strength", "home_team_is"], observed=True)[["home_scaled", "away_scaled"]]
    return [groups.get_group(group).to_numpy() for group in example_matchups()]


def fit_gaps(
    s: dict[str, int],
    groups: list[np.ndarray],
    real: list[tuple[np.ndarray, np.ndarray]],
) -> np.ndarray:
    """Measure how far the model is from the Premier League in the home share of shots and the xG of a shot.

    Shots are left out because the tempo urn is set directly, and goals because the inference reads the xG and not the
    goals.

    Parameters
    ----------
    s : dict
        The parameters.
    groups : list
        The result of `list_groups`.
    real : list
        The result of `read_real_values`.

    Returns
    -------
    np.ndarray
        Every gap, in the real value's standard errors.

    """
    urns = likely_urns(s, every=False)
    cells, spreads, shares = shot_values(s, urns, match_urn_weights(s, groups, urns))
    in_ranges = np.add.reduceat(shares, [0, 5, 10, 15, 20, 30, 40, 50, 60, 70])
    fitted = [cells.ravel(), spreads.ravel(), in_ranges]
    gaps = [(values - of_real) / error for values, (of_real, error) in zip(fitted, real, strict=True)]
    return np.concatenate(gaps)


def shot_values(
    s: dict[str, int],
    urns: np.ndarray,
    weights: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute what the model gives for the home share of shots and the xG of a shot, as in appendix B.1.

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
    tuple
        The means of the home share, home xG and away xG in the 27 cells, by quantity, group and game state. Their
        standard deviations and skewnesses over whole matches, by group, quantity and statistic. The share of the shots
        with each xG, in whole hundredths from 0 to 1.

    """
    home_shot = home_shot_probability(s, urns)
    xg = xg_moments(s, urns)
    goals = goal_probabilities(home_shot, xg[:, :, 0])
    shots, share = follow_shots(s, home_shot, *goals)

    home_shots, away_shots = shots * home_shot, shots * (1 - home_shot)
    quantities = {
        "shots": shots,
        "share": share,
        "home_shots": home_shots,
        "away_shots": away_shots,
        "home_xg": home_shots[:, np.newaxis] * xg[0][[0, 1, 0]],
        "away_xg": away_shots[:, np.newaxis] * xg[1][[0, 0, 1]],
    }
    of_groups = weights.reshape(len(weights), -1)
    sums = {name: values.reshape(-1, of_groups.shape[1]) @ of_groups.T for name, values in quantities.items()}
    cells, spreads = divide_sums(sums, of_groups.sum(axis=1))

    all_weights = weights.sum(axis=0)
    shares = model_xg_shares(s, urns, home_shots * all_weights, away_shots * all_weights)
    return cells, spreads, shares


def divide_sums(sums: dict[str, np.ndarray], matches: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Turn sums over the matches of each group into means, standard deviations and skewnesses.

    Parameters
    ----------
    sums : dict
        By group, as the last axis: the shots, home shots and away shots in each game state, the three powers of the
        home share, and the three powers of the home and the away xG in each game state.
    matches : np.ndarray
        The number of matches in each group.

    Returns
    -------
    tuple
        The first two results of `shot_values`.

    """
    cells = [
        sums["home_shots"] / sums["shots"],
        sums["home_xg"][::3] / sums["home_shots"],
        sums["away_xg"][::3] / sums["away_shots"],
    ]
    raw = [
        sums["share"] / matches,
        sums["home_xg"].reshape(3, 3, -1).sum(axis=0) / sums["home_shots"].sum(axis=0),
        sums["away_xg"].reshape(3, 3, -1).sum(axis=0) / sums["away_shots"].sum(axis=0),
    ]
    spreads = np.array([central_moments(moments)[1:] for moments in raw])
    return np.array(cells).transpose(0, 2, 1), spreads.transpose(2, 0, 1)


def likely_urns(s: dict[str, int], *, every: bool) -> np.ndarray:
    """List the numbers of red balls that the teams' match urns can hold with any real probability.

    Parameters
    ----------
    s : dict
        The parameters.
    every : bool
        Whether to list every number. Otherwise the distance between them is half a standard deviation of the draw. That
        gives the same averages, since both the probabilities and what is averaged change smoothly.

    Returns
    -------
    np.ndarray
        The numbers.

    """
    pool, size = s["skill_pool_size"], s["match_urn_size"]
    unlikely = 1e-6
    of_ends = hypergeometric(np.array([s["red_min"], s["red_max"]]), pool, size)
    reachable = np.flatnonzero((of_ends > unlikely).any(axis=0))
    urns = np.arange(reachable[0], reachable[-1] + 1)
    red_share = (s["red_min"] + s["red_max"]) / 2 / pool
    spread = np.sqrt(size * red_share * (1 - red_share) * (pool - size) / (pool - 1))
    return urns if every else urns[:: max(round(spread / 2), 1)]


def match_urn_weights(s: dict[str, int], groups: list[np.ndarray], urns: np.ndarray) -> np.ndarray:
    """Add up the probability of every pair of match urns over each group of matches.

    Each team's red balls follow from its final points that season, from red_min for the lowest team to red_max for the
    highest.

    Parameters
    ----------
    s : dict
        The parameters.
    groups : list
        The result of `list_groups`.
    urns : np.ndarray
        The numbers of red balls drawn into a match urn to compute for.

    Returns
    -------
    np.ndarray
        The weights by group, home m_u and away m_u.

    """
    skills = np.arange(s["red_min"], s["red_max"] + 1)
    of_skill = hypergeometric(skills, s["skill_pool_size"], s["match_urn_size"])[:, urns]
    above_lowest = [(group * (s["red_max"] - s["red_min"])).round().astype(int) for group in groups]
    return np.array([of_skill[home_and_away[:, 0]].T @ of_skill[home_and_away[:, 1]] for home_and_away in above_lowest])


def model_xg_shares(
    s: dict[str, int],
    urns: np.ndarray,
    home_shots: np.ndarray,
    away_shots: np.ndarray,
) -> np.ndarray:
    """Compute how the model's shots are spread over the xG values, over all the matches.

    Parameters
    ----------
    s : dict
        The parameters.
    urns : np.ndarray
        The numbers of red balls drawn into a match urn to compute for.
    home_shots : np.ndarray
        The expected number of home shots for each game state and pair of match urns, times the pair's weight.
    away_shots : np.ndarray
        The same for away shots.

    Returns
    -------
    np.ndarray
        The share of the shots with each xG, in whole hundredths from 0 to 1.

    """
    shares = np.zeros(101)
    for shots, surplus, leading in zip((home_shots, away_shots), surplus_probability(s, urns), (1, -1), strict=True):
        for state in (0, 1, -1):
            of_surplus = np.tensordot(surplus, shots[state], axes=2)
            big = big_chance_probability(s, leads=state == leading)
            for kind, share in (("ordinary", 1 - big), ("big_chance", big)):
                hundredths = (100 * xg_of_surplus(s, kind)).round().astype(int)
                np.add.at(shares, hundredths, share * of_surplus)
    return shares / shares.sum()


def fitted_column(s: dict[str, int], urns: np.ndarray, weights: np.ndarray) -> pd.DataFrame:
    """Compute the formulas of appendix B.1 for the nine groups of matches.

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
        One row per quantity, group and statistic.

    """
    given_urns = moments_given_match_urns(s, urns)
    columns = []
    for (strength, home_team), of_group in zip(example_matchups(), weights, strict=True):
        moments = average_over_match_urns(given_urns, of_group)
        columns.append(matchup_rows(moments, strength, home_team))
    return pd.concat(columns, ignore_index=True)


if __name__ == "__main__":
    main()
