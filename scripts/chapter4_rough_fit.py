"""M1D: the rough fit of appendix B.1, and the formulas of appendix B.4 with its parameters.

The fit makes the formulas' mean, standard deviation and skewness match the Premier League column, and spreads the shots
over the xG values as in the Premier League. Writes the parameters, parameters/rough_fit.json, and the Rough fit column,
results/chapter4/rough_fit.csv. Run chapter4_premier_league.py first:

    uv run python -m scripts.chapter4_rough_fit
"""

import json
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat
from pathlib import Path

import numpy as np
import pandas as pd

from football_urn_model.data import final_points
from scripts.chapter4_formulas import (
    average_over_match_urns,
    draw_probabilities,
    example_matchups,
    match_urn_probabilities,
    matchup_rows,
    moments_given_match_urns,
    save_column,
    who_shoots,
    xg_values,
)
from scripts.chapter4_premier_league import load_matches


def main() -> None:
    """Fit the parameters, and save them and the Rough fit column."""
    matches, shots = load_matches()
    matches = add_scaled_points(matches)
    premier_league = pd.read_csv("results/chapter4/premier_league.csv")
    ranges = pd.read_csv("results/chapter4/xg_ranges.csv")

    # One ball more or less in the big-chance margin changes the model a lot, so each margin gets its own search.
    s = starting_parameters()
    s["tempo_urn_red"] = round(len(shots) / len(matches))  # the mean number of shots, since n = M_t
    starts = [{**s, "big_chance_margin": margin} for margin in (2, 3, 4)]
    with ProcessPoolExecutor() as pool:
        fits = list(pool.map(search, starts, repeat(matches), repeat(premier_league), repeat(ranges)))
    s = min(fits, key=lambda fit: fit_error(fit, matches, premier_league, ranges))

    path = Path("parameters/rough_fit.json")
    path.write_text(json.dumps(s, indent=4) + "\n", encoding="utf-8")
    print(f"Wrote {path}: {s}")
    save_column(model_column(s, matches), "rough_fit")
    save_column(xg_shares(s, matches, shots), "xg_shares")


def add_scaled_points(matches: pd.DataFrame) -> pd.DataFrame:
    """Scale each team's final points to 0 for the lowest and 1 for the highest team of its season.

    Parameters
    ----------
    matches : pd.DataFrame
        The Premier League matches.

    Returns
    -------
    pd.DataFrame
        The matches, with the columns home_scaled and away_scaled.

    """
    seasons = []
    for _, season in matches.groupby("season"):
        points = final_points(season)
        scaled = (points - points.min()) / (points.max() - points.min())
        season_scaled = season.assign(
            home_scaled=season["home_team"].map(scaled),
            away_scaled=season["away_team"].map(scaled),
        )
        seasons.append(season_scaled)
    return pd.concat(seasons)


def starting_parameters() -> dict[str, int]:
    """List the parameters fixed by design and the starting values of the rest.

    Returns
    -------
    dict
        Parameter name to value.

    """
    return {
        # Fixed by design.
        "skill_pool_size": 1500,
        "rounds": 100,
        "tempo_urn_size": 100,
        "who_shoots_draws": 6,
        # Set from the mean number of shots.
        "tempo_urn_red": 25,
        # Searched. The search starts from the result of trials.
        "red_min": 940,
        "red_max": 1030,
        "match_urn_size": 110,
        "home_balls": 3,
        "big_chance_margin": 3,
        "attacker_draws": 30,
        "defender_draws": 26,
        "ordinary_urn_size": 90,
        "ordinary_urn_red": 2,
        "big_chance_urn_size": 20,
        "big_chance_urn_red": 5,
    }


def search(
    s: dict[str, int],
    matches: pd.DataFrame,
    premier_league: pd.DataFrame,
    ranges: pd.DataFrame,
) -> dict[str, int]:
    """Change the parameters one move at a time for as long as the error falls.

    Parameters
    ----------
    s : dict
        The starting parameters.
    matches : pd.DataFrame
        The Premier League matches.
    premier_league : pd.DataFrame
        The Premier League column.
    ranges : pd.DataFrame
        The share of the Premier League shots in each range of xG.

    Returns
    -------
    dict
        The fitted parameters.

    """
    error = fit_error(s, matches, premier_league, ranges)
    improved = True
    while improved:
        improved = False
        for move in search_moves():
            tried = {name: value + move.get(name, 0) for name, value in s.items()}
            if not is_allowed(tried):
                continue
            tried_error = fit_error(tried, matches, premier_league, ranges)
            if tried_error < error:
                s, error, improved = tried, tried_error, True
    print(f"Error {error:.0f} with {s}")
    return s


def search_moves() -> list[dict[str, int]]:
    """List the changes the search tries, each in steps of 1, 3, 10 and 30 balls, up and down.

    Returns
    -------
    list
        Parameter name to change in balls, for each move.

    """
    moves = [
        {"red_min": 1},
        {"red_max": 1},
        {"red_min": 1, "red_max": 1},
        {"red_min": -1, "red_max": 1},
        {"match_urn_size": 1},
        {"home_balls": 1},
        {"attacker_draws": 1},
        {"defender_draws": 1},
        {"attacker_draws": 1, "defender_draws": 1},
        {"ordinary_urn_size": 1},
        {"ordinary_urn_red": 1},
        {"ordinary_urn_size": 30, "ordinary_urn_red": 1},
        {"big_chance_urn_size": 1},
        {"big_chance_urn_red": 1},
        {"big_chance_urn_size": 1, "big_chance_urn_red": 1},
        {"match_urn_size": 10, "home_balls": 1},
        {"attacker_draws": 1, "defender_draws": 1, "ordinary_urn_size": 3, "big_chance_urn_size": 1},
    ]
    steps = [30, -30, 10, -10, 3, -3, 1, -1]
    return [{name: change * step for name, change in move.items()} for step in steps for move in moves]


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
    return (
        min(s.values()) >= 1
        and s["red_min"] < s["red_max"] < s["skill_pool_size"]
        and s["match_urn_size"] <= s["skill_pool_size"]
        and s["big_chance_margin"] <= s["who_shoots_draws"]
        and largest_draw <= s["match_urn_size"]
        and s["ordinary_urn_red"] < s["ordinary_urn_size"]
        and s["big_chance_urn_red"] < s["big_chance_urn_size"]
        # The big chance's shot urn has the larger share of red balls.
        and s["ordinary_urn_red"] * s["big_chance_urn_size"] < s["big_chance_urn_red"] * s["ordinary_urn_size"]
    )


def fit_error(
    s: dict[str, int],
    matches: pd.DataFrame,
    premier_league: pd.DataFrame,
    ranges: pd.DataFrame,
) -> float:
    """Measure how far the model is from the Premier League in the home share of shots and the xG of a shot.

    Shots are left out because the tempo urn is set directly, and goals because Understat's xG adds up to more than
    the goals scored, so that the model cannot match both.

    Parameters
    ----------
    s : dict
        The parameters.
    matches : pd.DataFrame
        The Premier League matches.
    premier_league : pd.DataFrame
        The Premier League column.
    ranges : pd.DataFrame
        The share of the Premier League shots in each range of xG.

    Returns
    -------
    float
        The sum of the squared gaps in mean, standard deviation and skewness, and in the share of shots in each range
        of xG, each in the real value's standard errors.

    """
    gap = (model_column(s, matches)["value"] - premier_league["value"]) / premier_league["standard_error"]
    fitted = premier_league["quantity"].isin(["S", "xG_H", "xG_A"])
    share = np.add.reduceat(model_xg_shares(s, matches), ranges["low"])
    share_gap = (share - ranges["share"]) / ranges["standard_error"]
    return (gap[fitted] ** 2).sum() + (share_gap**2).sum()


def model_column(s: dict[str, int], matches: pd.DataFrame) -> pd.DataFrame:
    """Compute the formulas of appendix B.4 for the nine groups of Premier League matches.

    Parameters
    ----------
    s : dict
        The parameters.
    matches : pd.DataFrame
        The Premier League matches.

    Returns
    -------
    pd.DataFrame
        One row per quantity, matchup and statistic, in the same order as the Premier League column.

    """
    given_urns = moments_given_match_urns(s)
    columns = []
    for strength, home_team in example_matchups():
        in_group = matches["strength"].eq(strength) & matches["home_team_is"].eq(home_team)
        group = matches[in_group]
        moments = average_over_match_urns(given_urns, match_urn_weights(s, group))
        columns.append(matchup_rows(moments, strength, home_team))
    return pd.concat(columns, ignore_index=True)


def match_urn_weights(s: dict[str, int], matches: pd.DataFrame) -> np.ndarray:
    """Average the probability of every pair of match urns over a set of matches.

    Each team's red balls follow from its final points that season, from red_min for the lowest team to red_max for the
    highest.

    Parameters
    ----------
    s : dict
        The parameters.
    matches : pd.DataFrame
        The matches, with both teams' scaled final points.

    Returns
    -------
    np.ndarray
        The weights, with the home team's m_u as rows and the away team's as columns.

    """
    spread = s["red_max"] - s["red_min"]
    home_red = (s["red_min"] + matches["home_scaled"] * spread).round().astype(int)
    away_red = (s["red_min"] + matches["away_scaled"] * spread).round().astype(int)
    home_urns = match_urn_probabilities(s, home_red.to_list())
    away_urns = match_urn_probabilities(s, away_red.to_list())
    return home_urns.T @ away_urns / len(matches)


def model_xg_shares(s: dict[str, int], matches: pd.DataFrame) -> np.ndarray:
    """Compute how the model's shots are spread over the xG values, over all the Premier League matches.

    Parameters
    ----------
    s : dict
        The parameters.
    matches : pd.DataFrame
        The Premier League matches.

    Returns
    -------
    np.ndarray
        The share of the shots with each xG, in whole hundredths from 0 to 1.

    """
    weights = match_urn_weights(s, matches)
    attacks, big_chances = who_shoots(s)
    home_attack, away_attack = draw_probabilities(s, s["attacker_draws"])
    home_defence, away_defence = draw_probabilities(s, s["defender_draws"])

    shares = np.zeros(101)
    for kind in ("ordinary", "big_chance"):
        takes_shot = big_chances if kind == "big_chance" else {team: attacks[team] - big_chances[team] for team in "HA"}
        home_shots = home_attack.T @ (weights * takes_shot["H"]) @ away_defence
        away_shots = away_attack.T @ (weights * takes_shot["A"]).T @ home_defence
        hundredths = (100 * xg_values(s, kind)).round().astype(int)
        np.add.at(shares, hundredths, home_shots + away_shots)
    return shares / shares.sum()


def xg_shares(s: dict[str, int], matches: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """Compare how the model's and the Premier League's shots are spread over the xG values.

    Parameters
    ----------
    s : dict
        The parameters.
    matches : pd.DataFrame
        The Premier League matches.
    shots : pd.DataFrame
        The Premier League shots.

    Returns
    -------
    pd.DataFrame
        One row for each xG in whole hundredths from 0 to 1, with the share of shots in the Premier League and in the
        model.

    """
    real = (100 * shots["xg"].astype(float)).round().astype(int).value_counts(normalize=True)
    real = real.reindex(range(101), fill_value=0)
    xg = np.arange(101) / 100
    return pd.DataFrame({"xg": xg, "premier_league": real, "rough_fit": model_xg_shares(s, matches)})


if __name__ == "__main__":
    main()
