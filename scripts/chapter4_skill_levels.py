"""How many skill levels the Premier League needs, from Elo ratings of 2023/24, 2024/25 and 2025/26 (appendix B.1).

Elo has no levels, but two things in it say how fine they must be: the distance from the lowest to the highest team, and
how much a team's strength changes from one match to the next. One red ball should be no more than one such change.
Writes results/chapter4/skill_levels.csv:

    uv run python -m scripts.chapter4_skill_levels
"""

import numpy as np
import pandas as pd

from scripts.chapter4_formulas import save_column
from scripts.chapter4_premier_league import load_matches


def main() -> None:
    """Rate the teams with different amounts of change per match, and save how well each predicts the results."""
    matches, _ = load_matches(("2023", "2024", "2025"))
    matches = matches.sort_values("date")
    rows = [rate_teams(matches, change) for change in range(21)]
    levels = pd.DataFrame(rows)
    save_column(levels, "skill_levels")

    best = levels.loc[levels["log_likelihood"].idxmax()]
    print(levels.round(1).to_string(index=False))
    print(f"Best: {best['change']:.0f} points per match, so at least {best['range'] / best['change']:.0f} levels")


def rate_teams(matches: pd.DataFrame, change: int) -> dict[str, float]:
    """Rate the teams match by match, and score the predictions of the last two seasons.

    Each team has a rating and an uncertainty, in Elo points. The uncertainty grows before every match, since the team's
    strength may have changed, and shrinks after it. A result moves uncertain ratings more (a Kalman filter).

    Parameters
    ----------
    matches : pd.DataFrame
        The matches in the order they were played.
    change : int
        The standard deviation of the change in a team's strength from one match to the next, in Elo points.

    Returns
    -------
    dict
        The change, the log-likelihood of the results, and the mean distance from the lowest to the highest rated team
        at the end of a season.

    """
    ratings, variances = {}, {}
    log_likelihood = 0
    ranges = []
    for number, (_, season) in enumerate(matches.groupby("season")):
        # The first season's teams start equal and very uncertain. Later, new teams are promoted ones, usually weaker.
        new_rating, new_variance = (0, 100**2) if number == 0 else (-130, 60**2)
        teams = season["home_team"].unique()
        ratings = {team: ratings.get(team, new_rating) for team in teams}
        variances = {team: variances.get(team, new_variance) for team in teams}
        results = (1 + np.sign(season["home_goals"] - season["away_goals"])) / 2
        for home, away, result in zip(season["home_team"], season["away_team"], results, strict=True):
            variances[home] += change**2
            variances[away] += change**2
            match_log_likelihood = rate_match(home, away, result, ratings, variances)
            if number > 0:
                log_likelihood += match_log_likelihood
        ranges.append(max(ratings.values()) - min(ratings.values()))
    return {"change": change, "log_likelihood": log_likelihood, "range": np.mean(ranges)}


def rate_match(
    home: str,
    away: str,
    result: float,
    ratings: dict[str, float],
    variances: dict[str, float],
) -> float:
    """Update both teams' ratings after a match, and score the prediction made before it.

    Parameters
    ----------
    home : str
        The home team.
    away : str
        The away team.
    result : float
        1 for a home win, 0.5 for a draw and 0 for an away win.
    ratings : dict
        Team to rating, changed in place.
    variances : dict
        Team to the squared uncertainty of its rating, changed in place.

    Returns
    -------
    float
        The log-likelihood of the result, up to a constant.

    """
    home_advantage = 40  # Elo points
    result_variance = 0.157  # of a result (1, 0.5 or 0) around its expected value

    expected = 1 / (1 + 10 ** (-(ratings[home] + home_advantage - ratings[away]) / 400))
    miss = result - expected
    sensitivity = np.log(10) / 400 * expected * (1 - expected)
    miss_variance = sensitivity**2 * (variances[home] + variances[away]) + result_variance

    ratings[home] += variances[home] * sensitivity * miss / miss_variance
    ratings[away] -= variances[away] * sensitivity * miss / miss_variance
    variances[home] -= (variances[home] * sensitivity) ** 2 / miss_variance
    variances[away] -= (variances[away] * sensitivity) ** 2 / miss_variance
    return -(np.log(miss_variance) + miss**2 / miss_variance) / 2


if __name__ == "__main__":
    main()
