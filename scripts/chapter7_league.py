"""Simulated data for chapter 7: seasons with promoted teams, as many as the real data has, from known parameters."""

import numpy as np
import pandas as pd

from football_urn_model.fitting import starting_belief
from football_urn_model.inference import drift_steps
from football_urn_model.simulate import load_parameters
from football_urn_model.simulate_league import play_schedule, round_robin


def true_parameters() -> dict[str, int]:
    """List the parameters that the matches are simulated with.

    Returns
    -------
    dict
        The rough fit of appendix B.3, with a drift and starting beliefs that give the league a similar range of skill.

    """
    beliefs = {"first_mean": 670, "first_sd": 20, "promoted_mean": 648, "promoted_sd": 12}
    rough_fit = load_parameters("rough_fit")
    chapter4 = {name: value for name, value in rough_fit.items() if name not in {"red_min", "red_max"}}
    return {**chapter4, "drift": 100, **beliefs}


def play_seasons(s: dict[str, int], seasons: int, seed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Play a league where the three weakest teams are replaced after each season.

    Parameters
    ----------
    s : dict
        The parameters, with those of the fit.
    seasons : int
        The number of seasons.
    seed : int
        Seeds the draws.

    Returns
    -------
    tuple
        The matches, with their season, and the shots, as from `play_schedule`.

    """
    rng = np.random.default_rng(seed)
    levels = np.arange(s["skill_pool_size"] + 1)
    changes = drift_steps(s["skill_pool_size"], s["drift"] / 100_000)
    steps = np.arange(len(changes)) - len(changes) // 2
    skills = dict(enumerate(rng.choice(levels, 20, p=starting_belief(s, "first"))))
    matches, shots = [], []
    for season in range(seasons):
        teams = [f"Team {number:02d}" for number in skills]
        schedule = round_robin(teams, 1)
        schedule["game_id"] += season * len(schedule)
        drifts = rng.choice(steps, (schedule["round"].nunique(), len(teams)), p=changes)
        curves = np.array(list(skills.values())) + drifts.cumsum(axis=0) - drifts[0]
        true_skill = pd.DataFrame(curves, columns=teams).rename_axis("round").reset_index()
        true_skill = true_skill.melt("round", var_name="team", value_name="red_balls")
        of_season = play_schedule(schedule, true_skill, s, rng)
        matches.append(of_season[0].assign(season=season))
        shots.append(of_season[1].assign(xg=spread_xg(of_season[1], s, rng)))

        skills = dict(sorted(zip(skills, curves[-1] + drifts[0], strict=True), key=lambda team: -team[1])[:17])
        promoted = rng.choice(levels, 3, p=starting_belief(s, "promoted"))
        skills |= {20 + 3 * season + number: skill for number, skill in enumerate(promoted)}
    return pd.concat(matches, ignore_index=True), pd.concat(shots, ignore_index=True)


def spread_xg(shots: pd.DataFrame, s: dict[str, int], rng: np.random.Generator) -> np.ndarray:
    """Move each xG a little away from the values the urns can give, as section 5.5 assumes that real xG lies.

    Parameters
    ----------
    shots : pd.DataFrame
        The shots, with is_big_chance and xg.
    s : dict
        The parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    np.ndarray
        The xG of each shot, at most one ball's share of the shot urn away from what it was.

    """
    urn_size = np.where(shots["is_big_chance"], s["big_chance_urn_size"], s["ordinary_urn_size"])
    return (shots["xg"] + rng.triangular(-1, 0, 1, len(shots)) / urn_size).clip(0, 1).to_numpy()
