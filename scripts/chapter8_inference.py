"""Test the inference and the predictions once more, now with the fitted parameters (appendix B.6).

Twenty teams play two seasons, 100 times. In one case the skill changes as the inference assumes, and in the other it is
constant through the first season and follows smooth curves through the second, as in section 5.11. Writes to
results/chapter8 the share of true skills inside the 80% interval, coverage.csv, how often the results happened against
how probable they were, simulated_calibration.csv, and the scores of the predictions, simulated_scores.csv:

    uv run python -m scripts.chapter8_inference
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from football_urn_model.fitting import starting_belief
from football_urn_model.inference import follow_skill, lookup_tables, match_likelihoods
from football_urn_model.prediction import average, match_urn_pairs, result_table
from football_urn_model.simulate import load_parameters
from football_urn_model.simulate_league import play_schedule, round_robin
from scripts.book import save_results
from scripts.chapter5_season import add_truth, constant_then_curves, coverage, estimate_skill, skill_as_assumed
from scripts.chapter6_calibration import certain_beliefs, in_bins, score_results
from scripts.chapter7_league import spread_xg


def main() -> None:
    """Play the leagues, and save how good the estimates and the predictions are."""
    with ProcessPoolExecutor(max_workers=10) as pool:
        estimates, predictions = zip(*pool.map(play_league, range(100)), strict=True)
    save_results(coverage(pd.concat(estimates, ignore_index=True)), "coverage", chapter=8)

    predictions = pd.concat(predictions, ignore_index=True)
    from_shots = predictions[predictions["source"].eq("Estimated skill")]
    kept = ["skill", "league", "result"]
    outcomes = from_shots.melt(kept, ["Home win", "Draw", "Away win"], "outcome", "probability")
    outcomes["happened"] = outcomes["result"].eq(outcomes["outcome"]).astype(float)
    bins = {skill: in_bins(of_skill) for skill, of_skill in outcomes.groupby("skill")}
    save_results(pd.concat(bins, names=["skill"]).reset_index("skill"), "simulated_calibration", chapter=8)
    scores = predictions.groupby(["skill", "source"])["score"].agg(["mean", "sem"]).reset_index()
    save_results(scores, "simulated_scores", chapter=8)
    print(scores)


def play_league(number: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Play two seasons with each way for skill to change, estimate the skill and predict the results.

    Parameters
    ----------
    number : int
        The number of the league, which seeds the draws.

    Returns
    -------
    tuple
        The estimates, in the form `coverage` needs, and the predictions, from `score_results`, with the source of the
        skills (true or estimated). Both have the way the skill changes.

    """
    s = load_parameters("fitted")
    rng = np.random.default_rng([3, number])  # other draws than in the scripts of chapters 5 and 6
    teams = [f"Team {team:02d}" for team in range(1, 21)]
    schedule = round_robin(teams, 2)
    rounds = schedule["round"].max() + 1

    # The curves have their centres in a range with the same standard deviation as the starting belief.
    half_range = round(np.sqrt(3) * s["first_sd"])
    skill_range = {"red_min": s["first_mean"] - half_range, "red_max": s["first_mean"] + half_range}
    cases = {
        "As assumed": skill_as_assumed(teams, rounds, starting_belief(s, "first"), s["drift"] / 100_000, rng),
        "Curves": constant_then_curves(teams, rounds // 2, s | skill_range, rng),
    }
    estimates, predictions = [], []
    for skill, true_skill in cases.items():
        matches, shots = play_schedule(schedule, true_skill, s, rng)
        shots = shots.rename(columns={"game_id": "match"}).assign(xg=spread_xg(shots, s, rng))
        of_teams, of_matches = follow_league(s, matches, shots, true_skill)
        estimates.append(of_teams.assign(time=number, skill=skill))
        predictions.append(of_matches.assign(league=number, skill=skill))
    return pd.concat(estimates), pd.concat(predictions)


def follow_league(
    s: dict[str, int],
    matches: pd.DataFrame,
    shots: pd.DataFrame,
    true_skill: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Estimate the skill of the teams in one league, and predict its results.

    Parameters
    ----------
    s : dict
        The parameters.
    matches : pd.DataFrame
        The matches from `play_schedule`.
    shots : pd.DataFrame
        Their shots.
    true_skill : pd.DataFrame
        One row per team and round: team, round, red_balls.

    Returns
    -------
    tuple
        The estimates with the true skill, and the results of `score_results` with the source of the skills.

    """
    belief, sigma = starting_belief(s, "first"), s["drift"] / 100_000
    drift_in_all = sigma * s["skill_pool_size"] * np.sqrt(matches["round"].max() + 1)
    tables = lookup_tables(s, starting_belief(s, "first", drift_in_all)[np.newaxis])
    likelihoods = match_likelihoods(s, tables, shots)
    estimates = add_truth(estimate_skill(matches, likelihoods, tables, belief, sigma), true_skill)

    first_beliefs = dict.fromkeys(matches["home_team"], belief)
    before, _ = follow_skill(matches, likelihoods, tables.match_urns, first_beliefs, sigma)
    beliefs = {"Estimated skill": before, "True skill": certain_beliefs(matches, true_skill, len(belief))}
    of_result = result_table(s, tables)
    probabilities = {
        name: average(match_urn_pairs(of_source, tables), of_result) for name, of_source in beliefs.items()
    }
    scored = [score_results(matches, of_source).assign(source=name) for name, of_source in probabilities.items()]
    return estimates.assign(sigma=sigma), pd.concat(scored)


if __name__ == "__main__":
    main()
