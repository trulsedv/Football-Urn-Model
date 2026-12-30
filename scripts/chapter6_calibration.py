"""In simulated leagues, how often home wins, draws and away wins happen against how probable they were predicted.

The leagues are those of chapter5_season in which skill changes as the inference assumes. Before each match, the result
is predicted from what the shots of the earlier matches have shown. Writes to results/chapter6 the predictions in bins,
calibration.csv, and the average score of the predictions, calibration_scores.csv:

    uv run python -m scripts.chapter6_calibration
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from football_urn_model.inference import follow_skill, lookup_tables, match_likelihoods
from football_urn_model.prediction import average, match_urn_pairs, result_table
from football_urn_model.simulate import load_parameters
from football_urn_model.simulate_league import play_schedule, round_robin
from scripts.book import save_results
from scripts.chapter5_estimates import even_belief
from scripts.chapter5_season import skill_as_assumed


def main() -> None:
    """Predict the matches of 100 leagues, and compare the predictions with the results."""
    with ProcessPoolExecutor(max_workers=10) as pool:
        predictions = pd.concat(pool.map(predict_league, range(100)), ignore_index=True)

    from_shots = predictions[predictions["source"].eq("Estimated skill")]
    outcomes = from_shots.melt(["league", "result"], ["Home win", "Draw", "Away win"], "outcome", "probability")
    outcomes["happened"] = outcomes["result"].eq(outcomes["outcome"]).astype(float)
    save_results(in_bins(outcomes), "calibration", chapter=6)

    scores = predictions.groupby("source")["score"].agg(["mean", "sem"]).reset_index()
    save_results(scores, "calibration_scores", chapter=6)
    print(scores)


def predict_league(number: int) -> pd.DataFrame:
    """Play a league for two seasons, and predict the result of every match before it is played.

    Parameters
    ----------
    number : int
        The number of the league, which seeds the draws.

    Returns
    -------
    pd.DataFrame
        One row per match and source of the skills (true or estimated): the probability of each result, the result, and
        the score, which is the log of the probability given to it.

    """
    s = load_parameters("rough_fit")
    sigma = 0.002
    rng = np.random.default_rng([2, number])  # other draws than in chapter5_season
    teams = [f"Team {team:02d}" for team in range(1, 21)]
    schedule = round_robin(teams, 2)
    true_skill = skill_as_assumed(teams, schedule["round"].max() + 1, s, sigma, rng)
    matches, shots = play_schedule(schedule, true_skill, s, rng)

    belief = even_belief(s)
    tables = lookup_tables(s, belief[np.newaxis])
    likelihoods = match_likelihoods(s, tables, shots.rename(columns={"game_id": "match"}))
    beliefs = {
        "Estimated skill": follow_skill(matches, likelihoods, tables.match_urns, dict.fromkeys(teams, belief), sigma)[
            0
        ],
        "True skill": certain_beliefs(matches, true_skill, len(belief)),
    }
    of_result = result_table(s, tables)
    predictions = [
        score_results(matches, average(match_urn_pairs(before, tables), of_result)).assign(source=source)
        for source, before in beliefs.items()
    ]
    return pd.concat(predictions).assign(league=number)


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
    result = 1 - np.sign(matches["home_goals"] - matches["away_goals"]).to_numpy()  # its place among the names
    score = np.log(probabilities[np.arange(len(matches)), result])
    return pd.DataFrame(probabilities, columns=names).assign(result=names[result], score=score)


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
