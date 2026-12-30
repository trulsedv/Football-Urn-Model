"""Simulated leagues, where the true skill of every team is known: the teams' skill, the matches and the estimates."""

import numpy as np
import pandas as pd

from football_urn_model.fitting import starting_belief
from football_urn_model.inference import (
    Tables,
    drift,
    drift_steps,
    follow_skill,
    lookup_tables,
    match_likelihoods,
    summarise,
)
from football_urn_model.simulate import load_parameters, play_match


def even_belief(s: dict[str, int]) -> np.ndarray:
    """Section 5.8: spread a team's starting belief evenly over the skill that the simulated teams can have.

    Parameters
    ----------
    s : dict
        The model parameters.

    Returns
    -------
    np.ndarray
        The probability of each m_s.

    """
    belief = np.zeros(s["skill_pool_size"] + 1)
    belief[599:628] = 1  # from 599 to 627 red balls, as far as the curves of `constant_then_curves` can reach
    return belief / belief.sum()


def constant_then_curves(teams: list[str], seasons: int, rng: np.random.Generator) -> pd.DataFrame:
    """Keep each team's skill constant through the first season, and let it follow a sine curve through the others.

    The centres of the curves are spread over the range that nine in ten of the real estimates lie in (section 8.2).

    Parameters
    ----------
    teams : list
        The teams.
    seasons : int
        The number of seasons.
    rng : np.random.Generator
        The source of the curves.

    Returns
    -------
    pd.DataFrame
        One row per team and round: team, round, red_balls.

    """
    season = 38  # rounds
    changing = np.arange((seasons - 1) * season)
    rows = []
    for team in teams:
        centre = rng.uniform(604, 622)
        amplitude = rng.uniform(1, 5)
        period = rng.uniform(season, 4 * season)
        phase = rng.uniform(0, 2 * np.pi)
        curve = np.round(centre + amplitude * np.sin(2 * np.pi * changing / period + phase)).astype(int)
        red_balls = np.concatenate([np.full(season, curve[0]), curve])
        rows.append(pd.DataFrame({"team": team, "round": range(len(red_balls)), "red_balls": red_balls}))
    return pd.concat(rows, ignore_index=True)


def skill_as_assumed(
    teams: list[str],
    rounds: int,
    belief: np.ndarray,
    sigma: float,
    rng: np.random.Generator,
) -> pd.DataFrame:
    """Draw each team's skill from the starting belief, and change it between matches by the drift of section 5.7.

    Parameters
    ----------
    teams : list
        The teams.
    rounds : int
        Rounds in the two seasons.
    belief : np.ndarray
        The starting belief about every team, the probability of each m_s.
    sigma : float
        The standard deviation of the change between matches, as a share of the skill pool.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    pd.DataFrame
        One row per team and round: team, round, red_balls.

    """
    levels = len(belief)
    is_level = np.eye(levels)
    rows = []
    for team in teams:
        red_balls = rng.choice(levels, p=belief)
        for round_number in range(rounds):
            rows.append([team, round_number, red_balls])
            red_balls = rng.choice(levels, p=drift(is_level[red_balls], sigma))
    return pd.DataFrame(rows, columns=["team", "round", "red_balls"])


def round_robin(teams: list[str], seasons: int) -> pd.DataFrame:
    """Make a double round-robin per season by the circle method: every team plays once in every round.

    The first team stays put and the others rotate one place per round. The second half of a season repeats the
    first with home and away swapped. Rounds are numbered from 0 across all seasons.

    Parameters
    ----------
    teams : list
        The teams, an even number.
    seasons : int
        The number of seasons.

    Returns
    -------
    pd.DataFrame
        One row per match: game_id, round, home_team, away_team.

    """
    half_season = len(teams) - 1
    rows = []
    for season in range(seasons):
        for half in range(2):
            rotating = teams[1:]
            for round_in_half in range(half_season):
                lineup = [teams[0], *rotating]
                pairs = [(lineup[i], lineup[-1 - i]) for i in range(len(teams) // 2)]
                round_number = season * 2 * half_season + half * half_season + round_in_half
                rows.extend((round_number, *(pair if half == 0 else pair[::-1])) for pair in pairs)
                rotating = rotating[-1:] + rotating[:-1]
    schedule = pd.DataFrame(rows, columns=["round", "home_team", "away_team"])
    schedule.insert(0, "game_id", range(len(schedule)))
    return schedule


def play_schedule(
    schedule: pd.DataFrame,
    true_skill: pd.DataFrame,
    s: dict[str, int],
    rng: np.random.Generator,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Play every match with both teams' red balls in that round.

    Parameters
    ----------
    schedule : pd.DataFrame
        The matches: game_id, round, home_team, away_team.
    true_skill : pd.DataFrame
        One row per team and round: team, round, red_balls.
    s : dict
        The model parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    tuple
        The schedule with home_goals, away_goals and the red balls drawn into the match urns (home_urn_red and
        away_urn_red, without the home team's extra balls), and one row per shot: game_id, match_round (the round of
        the match, from 1), lead (the home team's goals minus the away team's before the shot), is_home, is_big_chance,
        xg and is_goal.

    """
    red_balls = true_skill.set_index(["team", "round"])["red_balls"]
    rows, urns = [], []
    for game_id, round_number, home_team, away_team in schedule.itertuples(index=False):
        home_red, away_red = red_balls[home_team, round_number], red_balls[away_team, round_number]
        steps = list(play_match(int(home_red), int(away_red), s, rng))
        urns.append([values[2] for step, *values in steps if step == "match urn"])
        shot_rounds = [values[0] for step, *values in steps if step == "tempo" and values[1]]
        match_shots = [values for step, *values in steps if step == "goal"]
        rows.extend([game_id, shot_round, *shot] for shot_round, shot in zip(shot_rounds, match_shots, strict=True))

    shots = pd.DataFrame(rows, columns=["game_id", "match_round", "lead", "is_home", "is_big_chance", "xg", "is_goal"])
    goals = shots[shots["is_goal"]].groupby(["game_id", "is_home"]).size()
    matches = schedule.copy()
    matches[["home_urn_red", "away_urn_red"]] = urns
    matches["home_goals"] = [goals.get((game_id, True), 0) for game_id in matches["game_id"]]
    matches["away_goals"] = [goals.get((game_id, False), 0) for game_id in matches["game_id"]]
    return matches, shots


def follow_league(
    s: dict[str, int],
    matches: pd.DataFrame,
    shots: pd.DataFrame,
) -> tuple[np.ndarray, np.ndarray, Tables]:
    """Follow the teams of a simulated league from their shots, with the fitted drift and the same even first belief.

    Parameters
    ----------
    s : dict
        The model parameters, with those of the fit.
    matches : pd.DataFrame
        The matches from `play_schedule`.
    shots : pd.DataFrame
        The shots from `play_schedule`.

    Returns
    -------
    tuple
        The beliefs before each match and after it, by match, team (home, away) and m_s, and the lookup tables.

    """
    belief, sigma = even_belief(s), s["drift"] / 100_000
    rounds = matches["round"].max() + 1
    reachable = drift(belief, sigma * np.sqrt(rounds))  # skill can have drifted this far by the last match
    tables = lookup_tables(s, reachable[np.newaxis])
    likelihoods = match_likelihoods(s, tables, shots.rename(columns={"game_id": "match"}))
    first_beliefs = dict.fromkeys(matches["home_team"], belief)
    before, after = follow_skill(matches, likelihoods, tables.match_urns, first_beliefs, sigma)
    return before, after, tables


def list_estimates(
    matches: pd.DataFrame,
    after: np.ndarray,
    true_skill: pd.DataFrame,
    belief: np.ndarray,
) -> pd.DataFrame:
    """List the estimate of every team before its first match and after each match, next to its true skill.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches from `play_schedule`.
    after : np.ndarray
        The beliefs after each match, from `follow_league`.
    true_skill : pd.DataFrame
        One row per team and round: team, round, red_balls.
    belief : np.ndarray
        The first belief about every team.

    Returns
    -------
    pd.DataFrame
        One row per team and number of matches played: team, matches, the 80% interval (low, high) and middle of the
        estimate, urn_red, the red balls in the last match urn, and true, the red balls in the skill pool in that match.
        Before the first match, true is the red balls in the first.

    """
    columns = ["low", "middle", "high"]
    teams = sorted(matches["home_team"].unique())
    first = pd.DataFrame(summarise(np.array([belief] * len(teams))), columns=columns).assign(team=teams, matches=0)
    estimates = [first]
    for number, side in enumerate(("home", "away")):
        of_side = pd.DataFrame(summarise(after[:, number]), columns=columns)
        of_side = of_side.assign(team=matches[f"{side}_team"], urn_red=matches[f"{side}_urn_red"])
        estimates.append(of_side.assign(matches=matches["round"] + 1))
    estimates = pd.concat(estimates).assign(round=lambda rows: (rows["matches"] - 1).clip(lower=0))
    estimates = estimates.merge(true_skill, on=["team", "round"]).rename(columns={"red_balls": "true"})
    return estimates.drop(columns="round").sort_values(["matches", "team"], ignore_index=True)


def true_parameters() -> dict[str, int]:
    """List the parameters that the ten seasons of appendix B.4 are simulated with.

    Returns
    -------
    dict
        The fitted parameters, but with starting beliefs that are as wide as the spread of the real estimates suggests.

    """
    return load_parameters("fitted") | {"first_sd": 6, "promoted_sd": 4}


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
        The shots, with xg.
    s : dict
        The parameters.
    rng : np.random.Generator
        The source of the draws.

    Returns
    -------
    np.ndarray
        The xG of each shot, at most one ball's share of the shot urn away from what it was.

    """
    return (shots["xg"] + rng.triangular(-1, 0, 1, len(shots)) / s["shot_urn_size"]).clip(0, 1).to_numpy()
