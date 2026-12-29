"""Section 7.9: the two models that the urn model is compared with, fixed rates and Elo, and the comparison itself."""

import numpy as np
import pandas as pd


def results(matches: pd.DataFrame) -> np.ndarray:
    """Find the result of each match.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches, with home_goals and away_goals.

    Returns
    -------
    np.ndarray
        0 for a home win, 1 for a draw and 2 for an away win.

    """
    return 1 - np.sign(matches["home_goals"] - matches["away_goals"]).to_numpy()


def log_scores(probabilities: np.ndarray, matches: pd.DataFrame) -> np.ndarray:
    """Score predictions by the log of the probability that they gave to what happened.

    Parameters
    ----------
    probabilities : np.ndarray
        The probability of a home win, a draw and an away win in each match.
    matches : pd.DataFrame
        The matches, with home_goals and away_goals.

    Returns
    -------
    np.ndarray
        The score of each match.

    """
    return np.log(probabilities[np.arange(len(matches)), results(matches)])


def compare(scores: np.ndarray, other_scores: np.ndarray) -> dict[str, float]:
    """Compare two models on the same matches.

    Parameters
    ----------
    scores : np.ndarray
        The score of each match by the first model.
    other_scores : np.ndarray
        The score of each match by the other model.

    Returns
    -------
    dict
        The mean of the differences, their standard deviation, and the accuracy d of the mean.

    """
    differences = scores - other_scores
    spread = differences.std(ddof=1)
    return {"mean": differences.mean(), "spread": spread, "accuracy": spread / np.sqrt(len(differences))}


def fixed_rates(matches: pd.DataFrame, is_training: np.ndarray) -> np.ndarray:
    """Predict every match with the shares of home wins, draws and away wins in the training seasons.

    Parameters
    ----------
    matches : pd.DataFrame
        All matches, with home_goals and away_goals.
    is_training : np.ndarray
        Whether each match belongs to the training seasons.

    Returns
    -------
    np.ndarray
        The probability of a home win, a draw and an away win in each match.

    """
    shares = np.bincount(results(matches[is_training]), minlength=3) / is_training.sum()
    return np.tile(shares, (len(matches), 1))


def elo(matches: pd.DataFrame, settings: dict[str, float]) -> np.ndarray:
    """Predict every match with Elo ratings, which move after each match.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches in the order they were played: season, home_team, away_team, home_goals and away_goals.
    settings : dict
        The settings of `fit_elo`.

    Returns
    -------
    np.ndarray
        The probability of a home win, a draw and an away win in each match, before it is played.

    """
    is_first = matches["season"].eq(matches["season"].min())
    ratings = dict.fromkeys(matches["home_team"], settings["promoted_rating"])
    ratings |= dict.fromkeys(matches.loc[is_first, "home_team"], 0)
    home_score = 1 - results(matches) / 2  # 1 for a home win, a half for a draw
    probabilities = np.zeros((len(matches), 3))
    for number, (home, away) in enumerate(zip(matches["home_team"], matches["away_team"], strict=True)):
        advantage = ratings[home] - ratings[away] + settings["home_advantage"]
        home_strength = 10 ** (advantage / 800)
        weights = np.array([home_strength, settings["draw"], 1 / home_strength])
        probabilities[number] = weights / weights.sum()
        expected = probabilities[number, 0] + probabilities[number, 1] / 2
        change = settings["largest_change"] * (home_score[number] - expected)
        ratings[home] += change
        ratings[away] -= change
    return probabilities


def fit_elo(matches: pd.DataFrame) -> dict[str, float]:
    """Choose the settings of Elo that give the training matches the best average log score.

    Each setting is moved up and down in turn, by steps that are halved when no move helps.

    Parameters
    ----------
    matches : pd.DataFrame
        The training matches, as for `elo`.

    Returns
    -------
    dict
        largest_change, the points a team would win or lose if the result were a complete surprise; home_advantage, in
        points; draw, the weight of a draw between equal teams; and promoted_rating, the first rating of promoted teams,
        when the teams of the first season start at 0.

    """
    settings = {"largest_change": 20.0, "home_advantage": 60.0, "draw": 0.8, "promoted_rating": -50.0}
    steps = {"largest_change": 8.0, "home_advantage": 16.0, "draw": 0.1, "promoted_rating": 32.0}
    best = log_scores(elo(matches, settings), matches).mean()
    for _ in range(6):
        is_moving = True
        while is_moving:
            is_moving = False
            for name, step in steps.items():
                for change in (step, -step):
                    tried = settings | {name: settings[name] + change}
                    score = log_scores(elo(matches, tried), matches).mean()
                    if score > best:
                        settings, best, is_moving = tried, score, True
        steps = {name: step / 2 for name, step in steps.items()}
    return settings
