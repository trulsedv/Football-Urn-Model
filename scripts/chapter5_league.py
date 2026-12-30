"""Twenty teams play two seasons, and the inference follows their skill from the shots and predicts the results.

Uses the fitted parameters. In one case the skill changes exactly as the inference assumes. In the other it is constant
through the first season and follows smooth curves through the second. Each case is played 100 times. Writes to
results/chapter5 the estimates in the first league with curves, season.csv, and the share of true skills inside the 80%
interval, coverage.csv. Writes to results/chapter6 how often the results happened against how probable they were,
calibration.csv, and the scores of the predictions, calibration_scores.csv:

    uv run python -m scripts.chapter5_league
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from football_urn_model.comparison import log_scores, results
from football_urn_model.prediction import average, match_urn_pairs, result_table
from football_urn_model.simulate import load_parameters
from scripts.book import save_results
from scripts.league import (
    constant_then_curves,
    even_belief,
    follow_league,
    list_estimates,
    play_schedule,
    round_robin,
    skill_as_assumed,
)


def main() -> None:
    """Play the leagues, and save how good the estimates and the predictions are."""
    with ProcessPoolExecutor(max_workers=10) as pool:
        estimates, predictions = zip(*pool.map(play_league, range(100)), strict=True)
    estimates, predictions = pd.concat(estimates, ignore_index=True), pd.concat(predictions, ignore_index=True)
    in_figure = estimates["league"].eq(0) & estimates["skill"].eq("Curves")
    save_results(estimates[in_figure], "season", chapter=5)
    save_results(coverage(estimates), "coverage", chapter=5)

    from_shots = predictions[predictions["source"].eq("Estimated skill")]
    kept = ["skill", "league", "result"]
    outcomes = from_shots.melt(kept, ["Home win", "Draw", "Away win"], "outcome", "probability")
    outcomes["happened"] = outcomes["result"].eq(outcomes["outcome"]).astype(float)
    bins = {skill: in_bins(of_skill) for skill, of_skill in outcomes.groupby("skill")}
    save_results(pd.concat(bins, names=["skill"]).reset_index("skill"), "calibration", chapter=6)
    scores = predictions.groupby(["skill", "source"])["score"].agg(["mean", "sem"]).reset_index()
    save_results(scores, "calibration_scores", chapter=6)


def play_league(league: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Play two seasons with each way for skill to change, estimate the skill and predict the results.

    Parameters
    ----------
    league : int
        The number of the league, which seeds the draws.

    Returns
    -------
    tuple
        The estimates, from `list_estimates`, and the predictions, from `score_results`, with the source of the skills
        (true or estimated). Both have the league and the way the skill changes.

    """
    s = load_parameters("fitted")
    rng = np.random.default_rng(league)
    teams = [f"Team {team:02d}" for team in range(1, 21)]
    schedule = round_robin(teams, 2)
    belief = even_belief(s)
    cases = {
        "As assumed": skill_as_assumed(teams, schedule["round"].max() + 1, belief, s["drift"] / 100_000, rng),
        "Curves": constant_then_curves(teams, 2, rng),
    }
    estimates, predictions = [], []
    for skill, true_skill in cases.items():
        matches, shots = play_schedule(schedule, true_skill, s, rng)
        before, after, tables = follow_league(s, matches, shots)
        estimates.append(list_estimates(matches, after, true_skill, belief).assign(league=league, skill=skill))

        sources = {"Estimated skill": before, "True skill": certain_beliefs(matches, true_skill, len(belief))}
        for source, beliefs in sources.items():
            scored = score_results(matches, average(match_urn_pairs(beliefs, tables), result_table(s, tables)))
            predictions.append(scored.assign(source=source, league=league, skill=skill))
    return pd.concat(estimates), pd.concat(predictions)


def coverage(estimates: pd.DataFrame) -> pd.DataFrame:
    """Find how often the 80% interval holds the true skill, how wide it is, and how large the errors are.

    Parameters
    ----------
    estimates : pd.DataFrame
        The estimates of `play_league`.

    Returns
    -------
    pd.DataFrame
        One row per way for skill to change and number of matches played. inside is for the number of red
        balls, and inside_league for skill against the league average, where the average error of the league is taken
        away from every estimate. That error is shared_error.

    """
    estimates["inside"] = estimates["true"].between(estimates["low"], estimates["high"])
    estimates["error"] = estimates["middle"] - estimates["true"]
    shared = estimates.groupby(["league", "skill", "matches"])["error"].transform("mean")
    estimates["inside_league"] = estimates["true"].between(estimates["low"] - shared, estimates["high"] - shared)
    estimates["shared_error"] = shared.abs()
    estimates["width"] = estimates["high"] - estimates["low"]
    values = ["inside", "inside_league", "width", "error", "shared_error"]
    return estimates.groupby(["skill", "matches"])[values].mean().reset_index()


def certain_beliefs(matches: pd.DataFrame, true_skill: pd.DataFrame, levels: int) -> np.ndarray:
    """Put all the probability on each team's true skill.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches: round, home_team and away_team.
    true_skill : pd.DataFrame
        One row per team and round: team, round, red_balls.
    levels : int
        The number of skill levels, M_s + 1.

    Returns
    -------
    np.ndarray
        The beliefs by match, team (home, away) and m_s.

    """
    red_balls = true_skill.set_index(["team", "round"])["red_balls"]
    skills = [red_balls[pd.MultiIndex.from_frame(matches[[f"{side}_team", "round"]])] for side in ("home", "away")]
    return np.eye(levels)[np.stack(skills, axis=1)]


def score_results(matches: pd.DataFrame, probabilities: np.ndarray) -> pd.DataFrame:
    """Compare the predicted probabilities with the results.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches, with home_goals and away_goals.
    probabilities : np.ndarray
        The probability of a home win, a draw and an away win in each match.

    Returns
    -------
    pd.DataFrame
        One row per match: the three probabilities, the result, and the score, which is the log of the probability given
        to the result.

    """
    names = np.array(["Home win", "Draw", "Away win"])
    scored = pd.DataFrame(probabilities, columns=names)
    return scored.assign(result=names[results(matches)], score=log_scores(probabilities, matches))


def in_bins(outcomes: pd.DataFrame) -> pd.DataFrame:
    """Compare the average prediction with how often the outcome happened, for predictions of about the same size.

    Parameters
    ----------
    outcomes : pd.DataFrame
        One row per match and outcome: league, outcome, probability and happened.

    Returns
    -------
    pd.DataFrame
        One row per outcome and bin of 5 percentage points: matches, predicted, happened and standard_error. The matches
        of a league share their estimates, so the standard error is found from how much the leagues differ.

    """
    outcomes = outcomes.assign(bin=(outcomes["probability"] * 20).astype(int))
    outcomes["gap"] = outcomes["happened"] - outcomes["probability"]
    bins = outcomes.groupby(["outcome", "bin"], sort=False)
    result = bins.agg(matches=("gap", "size"), predicted=("probability", "mean"), happened=("happened", "mean"))
    of_leagues = outcomes.groupby(["outcome", "bin", "league"], sort=False)["gap"].sum()
    squares = (of_leagues**2).groupby(["outcome", "bin"], sort=False).sum()
    result["standard_error"] = np.sqrt(squares) / result["matches"]
    return result.reset_index().sort_values(["outcome", "bin"])


if __name__ == "__main__":
    main()
