"""The urn model as a game: play matches by the rules of section 4.1, one draw of balls at a time."""

import json
from collections.abc import Generator
from pathlib import Path

import numpy as np
import pandas as pd

from football_urn_model.data import final_points, load_seasons


def main() -> None:
    """Play one season and print the league table."""
    settings = load_parameters("rough_fit")
    rng = np.random.default_rng(1)
    schedule, _ = load_seasons(range(2023, 2024))  # the real fixture list of 2023/24
    real_points = final_points(schedule)
    red_balls = starting_red_balls(real_points, settings)

    shots, matches = simulate_season(schedule, red_balls, settings, rng)
    columns = {"red balls": red_balls, "real points": real_points, "simulated points": final_points(matches)}
    table = pd.DataFrame(columns).sort_values("simulated points", ascending=False)
    print(f"One simulated season (red balls of {settings['skill_pool_size']}):\n")
    print(table.to_string())
    goals_per_match = (matches["home_goals"] + matches["away_goals"]).mean()
    print(f"\nShots per match: {len(shots) / len(matches):.2f}, goals per match: {goals_per_match:.2f}")


def load_parameters(name: str) -> dict[str, int]:
    """Read one set of parameter values from parameters/<name>.json.

    Parameters
    ----------
    name : str
        The file's name, without .json.

    Returns
    -------
    dict
        Parameter name to value; parameters/README.md gives the book's symbol for each name.

    """
    path = Path(__file__).parent / "parameters" / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def starting_red_balls(points: pd.Series, settings: dict[str, int]) -> dict[str, int]:
    """Give each team red balls scaling linearly with its final points, from red_min to red_max.

    Parameters
    ----------
    points : pd.Series
        Each team's final points.
    settings : dict
        The model parameters.

    Returns
    -------
    dict
        Team to red balls in its skill pool.

    """
    scaled = (points - points.min()) / (points.max() - points.min())
    red_balls = settings["red_min"] + scaled * (settings["red_max"] - settings["red_min"])
    return red_balls.round().astype(int).to_dict()


def simulate_season(
    schedule: pd.DataFrame,
    red_balls: dict[str, int],
    settings: dict[str, int],
    rng: np.random.Generator,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Play every fixture of the schedule; skill pools do not change during the season.

    Parameters
    ----------
    schedule : pd.DataFrame
        The matches, with game_id, home_team and away_team.
    red_balls : dict
        Team to red balls in its skill pool.
    settings : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    tuple
        One row per shot, with the values of `simulate_match`, and the schedule with the simulated goals.

    """
    rows = []
    for game_id, home_team, away_team in schedule[["game_id", "home_team", "away_team"]].itertuples(index=False):
        match_shots = simulate_match(red_balls[home_team], red_balls[away_team], settings, rng)
        rows.extend({"game_id": game_id, **shot} for shot in match_shots)

    shots = pd.DataFrame(rows)
    goals = shots[shots["is_goal"]].groupby(["game_id", "is_home"]).size()
    matches = schedule[["game_id", "home_team", "away_team"]].copy()
    matches["home_goals"] = [goals.get((game_id, True), 0) for game_id in matches["game_id"]]
    matches["away_goals"] = [goals.get((game_id, False), 0) for game_id in matches["game_id"]]
    return shots, matches


def simulate_match(
    home_red_balls: int,
    away_red_balls: int,
    settings: dict[str, int],
    rng: np.random.Generator,
) -> list[dict[str, bool | int | float]]:
    """Play one match by the rules of section 4.1, keeping only the shots.

    Parameters
    ----------
    home_red_balls : int
        Red balls in the home team's skill pool.
    away_red_balls : int
        Red balls in the away team's skill pool.
    settings : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    list
        One dict per shot: lead (the home team's goals minus the away team's before the shot), is_home, is_big_chance,
        xg and is_goal.

    """
    steps = play_match(home_red_balls, away_red_balls, settings, rng)
    keys = ["lead", "is_home", "is_big_chance", "xg", "is_goal"]
    return [dict(zip(keys, values, strict=True)) for step, *values in steps if step == "goal"]


def play_match(
    home_red_balls: int,
    away_red_balls: int,
    settings: dict[str, int],
    rng: np.random.Generator,
) -> Generator[tuple]:
    """Play one match by the rules of section 4.1, one physical step (a draw of one or more balls) at a time.

    Parameters
    ----------
    home_red_balls : int
        Red balls in the home team's skill pool.
    away_red_balls : int
        Red balls in the away team's skill pool.
    settings : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Yields
    ------
    tuple
        One per step: its name, then what was drawn. The steps are spelled out in app.py.

    """
    # Fill the match urns from the skill pools; the home team adds extra red balls. Urns are (red, size).
    urn_size, home_extra = settings["match_urn_size"], settings["home_balls"]
    home_red, away_red = fill_match_urns(home_red_balls, away_red_balls, settings, rng)
    yield ("match urn", True, urn_size, home_red, home_extra)
    yield ("match urn", False, urn_size, away_red, 0)
    urns = {True: (home_red + home_extra, urn_size + home_extra), False: (away_red, urn_size)}

    lead = 0  # the home team's goals minus the away team's
    for round_number in range(1, settings["rounds"] + 1):
        # One ball from the tempo urn: red is a shot.
        is_shot = bool(rng.integers(settings["tempo_urn_size"]) < settings["tempo_urn_red"])
        yield ("tempo", round_number, is_shot)
        if not is_shot:
            continue
        is_home = yield from who_shoots(urns, lead, settings, rng)
        shooter_leads = lead > 0 if is_home else lead < 0
        shot_urns = yield from fill_shot_urns(settings, rng)
        is_big_chance = yield from choose_shot_urn(urns, settings, rng, is_home=is_home, shooter_leads=shooter_leads)
        # One ball from the chosen shot urn: red is a goal.
        shot_urn_red, shot_urn_size = shot_urns[is_big_chance], settings["shot_urn_size"]
        is_goal = bool(rng.integers(shot_urn_size) < shot_urn_red)
        yield ("goal", lead, is_home, is_big_chance, shot_urn_red / shot_urn_size, is_goal)
        if is_goal:
            lead += 1 if is_home else -1


def fill_match_urns(
    home_red_balls: int,
    away_red_balls: int,
    settings: dict[str, int],
    rng: np.random.Generator,
) -> tuple[int, int]:
    """Draw both match urns from the skill pools, and again if who shoots could never be decided between them.

    That happens when both match urns, the home team's extra red balls included, are all white or both all red.

    Parameters
    ----------
    home_red_balls : int
        Red balls in the home team's skill pool.
    away_red_balls : int
        Red balls in the away team's skill pool.
    settings : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    tuple
        Red balls drawn by the home and the away team, without the home team's extra balls.

    Raises
    ------
    ValueError
        If no draw from these skill pools could decide who shoots.

    """
    pool_size, urn_size, home_extra = settings["skill_pool_size"], settings["match_urn_size"], settings["home_balls"]
    all_white = home_red_balls + home_extra + away_red_balls == 0
    all_red = home_red_balls + away_red_balls == 2 * pool_size
    if all_white or all_red or settings["who_shoots_draws"] == 0:
        message = "Who shoots can never be decided: all balls have the same colour, or none are drawn."
        raise ValueError(message)
    while True:
        home_red = int(rng.hypergeometric(home_red_balls, pool_size - home_red_balls, urn_size))
        away_red = int(rng.hypergeometric(away_red_balls, pool_size - away_red_balls, urn_size))
        if 0 < home_red + home_extra + away_red < 2 * urn_size + home_extra:
            return home_red, away_red


def who_shoots(
    urns: dict[bool, tuple[int, int]],
    lead: int,
    settings: dict[str, int],
    rng: np.random.Generator,
) -> Generator[tuple, None, bool]:
    """Let both teams draw until one of them has more red balls; that team shoots. The leading team draws fewer balls.

    Parameters
    ----------
    urns : dict
        Whether it is the home team's, to the match urn as (red, size).
    lead : int
        The home team's goals minus the away team's.
    settings : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    bool
        Whether the home team shoots.

    Yields
    ------
    tuple
        Each team's draw, a tie's new draws included.

    """
    (home_red, home_size), (away_red, away_size) = urns[True], urns[False]
    home_draws = settings["who_shoots_draws"] - (settings["lead_fewer_draws"] if lead > 0 else 0)
    away_draws = settings["who_shoots_draws"] - (settings["lead_fewer_draws"] if lead < 0 else 0)
    while True:
        home_drawn = int(rng.hypergeometric(home_red, home_size - home_red, home_draws))
        yield ("who shoots", True, home_draws, home_drawn)
        away_drawn = int(rng.hypergeometric(away_red, away_size - away_red, away_draws))
        yield ("who shoots", False, away_draws, away_drawn)
        if home_drawn != away_drawn:
            return home_drawn > away_drawn  # ruff: ignore[return-in-generator] - read by play_match with yield from


def fill_shot_urns(settings: dict[str, int], rng: np.random.Generator) -> Generator[tuple, None, dict[bool, int]]:
    """Fill two shot urns that the shot may use: one for an ordinary chance and one for a big chance.

    For each of them, balls are drawn from its own urn one at a time, without putting them back, until the second white
    ball. The shot urn gets one red ball, and one more for each red ball that was drawn. The rest are white.

    Parameters
    ----------
    settings : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    dict
        Whether it is the big chance's, to the red balls in the shot urn.

    Yields
    ------
    tuple
        For each shot urn: whether it is the big chance's, the red balls drawn, and the red balls in the shot urn.

    """
    red = settings["shot_urn_size"] - 2
    shot_urns = {}
    for is_big_chance, kind in ((False, "ordinary"), (True, "big_chance")):
        white = settings[f"{kind}_urn_white"]
        places_of_white = np.sort(rng.permutation(red + white)[:white])  # in the order that all the balls would come
        red_drawn = int(places_of_white[1]) - 1
        shot_urns[is_big_chance] = 1 + red_drawn
        yield ("shot urn", is_big_chance, red_drawn, shot_urns[is_big_chance])
    return shot_urns  # ruff: ignore[return-in-generator] - read by play_match with yield from


def choose_shot_urn(
    urns: dict[bool, tuple[int, int]],
    settings: dict[str, int],
    rng: np.random.Generator,
    *,
    is_home: bool,
    shooter_leads: bool,
) -> Generator[tuple, None, bool]:
    """Let both teams draw again: the shot is a big chance if the shooting team draws the most red balls.

    Parameters
    ----------
    urns : dict
        Whether it is the home team's, to the match urn as (red, size).
    settings : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.
    is_home : bool
        Whether the home team shoots.
    shooter_leads : bool
        Whether the shooting team leads. The defending team then draws fewer balls.

    Returns
    -------
    bool
        Whether the shot is a big chance.

    Yields
    ------
    tuple
        The shooting team's draw, then the defending team's draw with whether the shot is a big chance.

    """
    (shooter_red, shooter_size), (defender_red, defender_size) = urns[is_home], urns[not is_home]
    shooter_draws = settings["attacker_draws"]
    defender_draws = settings["defender_draws"] - (settings["lead_fewer_defender_draws"] if shooter_leads else 0)
    shooter_drawn = int(rng.hypergeometric(shooter_red, shooter_size - shooter_red, shooter_draws))
    yield ("attack", is_home, shooter_draws, shooter_drawn)
    defender_drawn = int(rng.hypergeometric(defender_red, defender_size - defender_red, defender_draws))
    is_big_chance = shooter_drawn > defender_drawn
    yield ("defence", not is_home, defender_draws, defender_drawn, is_big_chance)
    return is_big_chance  # ruff: ignore[return-in-generator] - read by play_match with yield from
