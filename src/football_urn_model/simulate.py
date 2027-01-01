"""The urn model as a game: play matches by the rules of section 4.1, one draw of balls at a time."""

import json
from pathlib import Path

import numpy as np


def load_parameters(name: str) -> dict[str, int]:
    """Read one set of parameter values from parameters/<name>.json.

    Parameters
    ----------
    name : str
        The file's name, without .json.

    Returns
    -------
    dict
        Parameter name to value; appendix C gives the book's symbol for each name.

    """
    path = Path(__file__).parent / "parameters" / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))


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
    return [{key: step[key] for key in keys} for step in steps if step["name"] == "summary"]


def play_match(
    home_red_balls: int,
    away_red_balls: int,
    settings: dict[str, int],
    rng: np.random.Generator,
) -> list[dict]:
    """Play one match by the rules of section 4.1, and list every draw of balls.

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
        One dict per step: its name, which says what the draw decides, and what was drawn. A match starts with the
        "form" of both teams. Each round has the step "shot" and, if there is one, then "who shoots" (both teams, and
        again after a tie), "kind of chance" (both teams), "xg" and "goal". In the steps where a team draws, is_home
        says which team, balls how many it draws and red how many of them are red. The second step of "who shoots" and
        of "kind of chance" also has what the two draws decided. Every shot ends with a "summary" of it, which is not
        a draw.

    """
    # Before the match, both teams fill a match urn from their skill pool. The home team then adds extra red balls.
    urn_size, home_extra = settings["match_urn_size"], settings["home_balls"]
    home_red, away_red = fill_match_urns(home_red_balls, away_red_balls, settings, rng)
    steps = [
        {"name": "form", "is_home": True, "balls": urn_size, "red": home_red, "extra_red": home_extra},
        {"name": "form", "is_home": False, "balls": urn_size, "red": away_red, "extra_red": 0},
    ]
    # The red balls and all the balls in the home team's match urn (True) and the away team's (False).
    urns = {True: (home_red + home_extra, urn_size + home_extra), False: (away_red, urn_size)}

    lead = 0  # the home team's goals minus the away team's
    for round_number in range(1, settings["rounds"] + 1):
        # 1. One ball from the tempo urn. If it is red, there is a shot, and otherwise the round is over.
        is_shot = bool(rng.integers(settings["tempo_urn_size"]) < settings["tempo_urn_red"])
        steps.append({"name": "shot", "round": round_number, "is_shot": is_shot})
        if not is_shot:
            continue

        # 2. Both teams draw from their match urns, and the one with more red balls shoots.
        is_home, draws = who_shoots(urns, lead, settings, rng)
        steps.extend(draws)

        # 3. Both teams draw again. If the shooting team gets the most red balls, it is a big chance.
        shooter_leads = lead > 0 if is_home else lead < 0
        is_big_chance, draws = ordinary_or_big(urns, settings, rng, is_home=is_home, shooter_leads=shooter_leads)
        steps.extend(draws)

        # 4. The shot urn is filled from the ordinary or the big-chance urn. Its share of red balls is the xG.
        shot_urn_red, draw = fill_shot_urn(settings, rng, is_big_chance=is_big_chance)
        steps.append(draw)

        # 5. One ball from the shot urn. If it is red, the shot is a goal.
        is_goal = bool(rng.integers(settings["shot_urn_size"]) < shot_urn_red)
        steps.extend([
            {"name": "goal", "is_home": is_home, "is_goal": is_goal},
            {
                "name": "summary",
                "round": round_number,
                "lead": lead,
                "is_home": is_home,
                "is_big_chance": is_big_chance,
                "xg": draw["xg"],
                "is_goal": is_goal,
            },
        ])
        if is_goal:
            lead += 1 if is_home else -1
    return steps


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
) -> tuple[bool, list[dict]]:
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
    tuple
        Whether the home team shoots, and each team's draws in order, a tie's new draws included.

    """
    (home_red, home_size), (away_red, away_size) = urns[True], urns[False]
    home_draws = settings["who_shoots_draws"] - (settings["lead_fewer_draws"] if lead > 0 else 0)
    away_draws = settings["who_shoots_draws"] - (settings["lead_fewer_draws"] if lead < 0 else 0)
    draws = []
    while True:
        home_drawn = int(rng.hypergeometric(home_red, home_size - home_red, home_draws))
        draws.append({"name": "who shoots", "lead": lead, "is_home": True, "balls": home_draws, "red": home_drawn})
        away_drawn = int(rng.hypergeometric(away_red, away_size - away_red, away_draws))
        if home_drawn == away_drawn:
            result = "tie, draw again"
        else:
            result = "home shoots" if home_drawn > away_drawn else "away shoots"
        draws.append({
            "name": "who shoots",
            "lead": lead,
            "is_home": False,
            "balls": away_draws,
            "red": away_drawn,
            "result": result,
        })
        if home_drawn != away_drawn:
            return home_drawn > away_drawn, draws


def ordinary_or_big(
    urns: dict[bool, tuple[int, int]],
    settings: dict[str, int],
    rng: np.random.Generator,
    *,
    is_home: bool,
    shooter_leads: bool,
) -> tuple[bool, list[dict]]:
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
    tuple
        Whether the shot is a big chance, and the shooting team's draw followed by the defending team's.

    """
    (shooter_red, shooter_size), (defender_red, defender_size) = urns[is_home], urns[not is_home]
    shooter_draws = settings["attacker_draws"]
    defender_draws = settings["defender_draws"] - (settings["lead_fewer_defender_draws"] if shooter_leads else 0)
    shooter_drawn = int(rng.hypergeometric(shooter_red, shooter_size - shooter_red, shooter_draws))
    defender_drawn = int(rng.hypergeometric(defender_red, defender_size - defender_red, defender_draws))
    is_big_chance = shooter_drawn > defender_drawn
    attack = {
        "name": "kind of chance",
        "is_home": is_home,
        "is_attacking": True,
        "shooter_leads": shooter_leads,
        "balls": shooter_draws,
        "red": shooter_drawn,
    }
    defence = {
        "name": "kind of chance",
        "is_home": not is_home,
        "is_attacking": False,
        "shooter_leads": shooter_leads,
        "balls": defender_draws,
        "red": defender_drawn,
        "is_big_chance": is_big_chance,
    }
    return is_big_chance, [attack, defence]


def fill_shot_urn(settings: dict[str, int], rng: np.random.Generator, *, is_big_chance: bool) -> tuple[int, dict]:
    """Fill the shot urn from the ordinary urn or, for a big chance, from the big-chance urn.

    Balls are drawn from that urn one at a time, without putting them back, until the second white ball. The shot urn
    gets one red ball, and one more for each red ball that was drawn. The rest are white.

    Parameters
    ----------
    settings : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.
    is_big_chance : bool
        Whether the shot is a big chance.

    Returns
    -------
    tuple
        The red balls in the shot urn, and the draw that filled it.

    """
    red = settings["shot_urn_size"] - 2
    white = settings["big_chance_urn_white" if is_big_chance else "ordinary_urn_white"]
    places_of_white = np.sort(rng.permutation(red + white)[:white])  # in the order that all the balls would come
    red_drawn = int(places_of_white[1]) - 1
    shot_urn_red = 1 + red_drawn
    xg = shot_urn_red / settings["shot_urn_size"]
    return shot_urn_red, {"name": "xg", "red_drawn": red_drawn, "shot_urn_red": shot_urn_red, "xg": xg}
