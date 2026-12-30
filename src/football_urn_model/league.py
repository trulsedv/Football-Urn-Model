"""Use the fitted model on real matches: how good the teams are, and how the next matches may end."""

import numpy as np
import pandas as pd

from football_urn_model.fitting import Observations, follow_teams, observe, predict_results
from football_urn_model.inference import summarise
from football_urn_model.simulate import load_parameters


def predict_fixtures(fixtures: pd.DataFrame, matches: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """Predict matches that are not played yet (section 6.4).

    Parameters
    ----------
    fixtures : pd.DataFrame
        The matches to predict, in the order they are played: season, home_team and away_team.
    matches : pd.DataFrame
        The matches that are played, from `load_seasons`.
    shots : pd.DataFrame
        Their shots, from `load_seasons`.

    Returns
    -------
    pd.DataFrame
        The fixtures, with the probabilities home_win, draw and away_win.

    """
    observed = observe_with(fixtures, matches, shots)
    probabilities = predict_results(load_parameters("fitted"), observed)[len(matches) :]
    return fixtures.assign(home_win=probabilities[:, 0], draw=probabilities[:, 1], away_win=probabilities[:, 2])


def rate_teams(matches: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """Estimate the red balls of the teams in the last season (section 5.6), as they are before their next match.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches that are played, from `load_seasons`.
    shots : pd.DataFrame
        Their shots, from `load_seasons`.

    Returns
    -------
    pd.DataFrame
        The teams, best first, with the middle of the estimate and the low and high end of its 80% interval.

    """
    season = matches["season"].max()
    in_season = matches[matches["season"].eq(season)]
    teams = sorted(set(in_season["home_team"]) | set(in_season["away_team"]))
    # One more match for every team gives the belief before it. It is never played, so the opponent does not matter,
    # and each team is set up against itself.
    next_matches = pd.DataFrame({"season": season, "home_team": teams, "away_team": teams})
    observed = observe_with(next_matches, matches, shots)
    beliefs, _ = follow_teams(load_parameters("fitted"), observed)
    of_teams = beliefs[len(matches) :, 0]
    ratings = pd.DataFrame(summarise(of_teams), columns=["low", "middle", "high"], index=teams)
    return ratings.sort_values("middle", ascending=False)


def observe_with(fixtures: pd.DataFrame, matches: pd.DataFrame, shots: pd.DataFrame) -> Observations:
    """Arrange the matches for the inference, with some that are not played yet at the end.

    Parameters
    ----------
    fixtures : pd.DataFrame
        The matches that are not played yet: season, home_team and away_team.
    matches : pd.DataFrame
        The matches that are played, from `load_seasons`.
    shots : pd.DataFrame
        Their shots, from `load_seasons`.

    Returns
    -------
    Observations
        The observations.

    """
    numbered = fixtures.assign(game_id=-1 - np.arange(len(fixtures)))  # real matches have positive numbers
    schedule = pd.concat([matches, numbered], ignore_index=True)
    return observe(schedule, shots[~shots["is_own_goal"]])
