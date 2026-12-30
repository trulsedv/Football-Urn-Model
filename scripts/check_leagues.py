"""Sections 5.10, 5.11 and 6.6: the inference follows twenty teams through two seasons, and predicts the results.

Uses the fitted parameters. In one case the skill changes exactly as the inference assumes. In the other it is constant
through the first season and follows smooth curves through the second. Each case is played 100 times. Writes to
results/chapter5 the estimates in the first league with curves, season.csv, and the share of true skills inside the 80%
interval, coverage.csv. Writes to results/chapter6 how often the results happened against how probable they were,
calibration.csv, and the scores of the predictions, calibration_scores.csv:

    uv run python -m scripts.check_leagues
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from football_urn_model.comparison import log_scores, results
from football_urn_model.prediction import average, match_urn_pairs, result_table
from football_urn_model.simulate import load_parameters
from scripts.shared.book import add_band, markdown_table, save_figure, save_results, write_between_markers
from scripts.shared.league import (
    constant_then_curves,
    even_belief,
    follow_league,
    list_estimates,
    play_schedule,
    round_robin,
    skill_as_assumed,
)


def main() -> None:
    """Play the leagues, and write into the book how good the estimates and the predictions are."""
    with ProcessPoolExecutor(max_workers=10) as pool:
        estimates, predictions = zip(*pool.map(play_league, range(100)), strict=True)
    save_estimates(pd.concat(estimates, ignore_index=True))
    save_predictions(pd.concat(predictions, ignore_index=True))

    write_between_markers([coverage_table()], "docs/book/05-inference.md", "table 5.11")
    write_between_markers([score_sentence()], "docs/book/06-prediction.md", "score 6.6")
    write_between_markers([favourite_sentence()], "docs/book/06-prediction.md", "favourites 6.6")
    draw_season()
    draw_calibration()


def save_estimates(estimates: pd.DataFrame) -> None:
    """Save the first league with curves, and how often the interval holds the true skill.

    Parameters
    ----------
    estimates : pd.DataFrame
        The estimates of every league.

    """
    in_figure = estimates["league"].eq(0) & estimates["skill"].eq("Curves")
    save_results(estimates[in_figure], "season", chapter=5)
    save_results(coverage(estimates), "coverage", chapter=5)


def save_predictions(predictions: pd.DataFrame) -> None:
    """Save how often the results happened against how probable they were, and the scores.

    Parameters
    ----------
    predictions : pd.DataFrame
        The predictions of every league.

    """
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


def coverage_table() -> str:
    """Lay out how often the true skill lies inside the 80% interval.

    Returns
    -------
    str
        The table as Markdown.

    """
    coverage = pd.read_csv("results/chapter5/coverage.csv")
    coverage = coverage.set_index(["skill", "matches"])
    names = {"As assumed": "As the inference assumes", "Curves": "Constant, then curves"}
    measures = {"inside_league": "Against the league average", "inside": "Number of red balls"}
    rows = [
        [measure, name, *(f"{coverage[column][skill, matches]:.0%}" for matches in (1, 10, 38, 48, 76))]
        for column, measure in measures.items()
        for skill, name in names.items()
    ]
    header = [
        "Skill measured as",
        "How skill changes",
        "1 match",
        "10 matches",
        "38 matches",
        "48 matches",
        "76 matches",
    ]
    return markdown_table("Share of true skills inside the 80% interval", header, rows)


def score_sentence() -> str:
    """Say how much worse the predictions are than if the true skills were known.

    Returns
    -------
    str
        One paragraph.

    """
    scores = pd.read_csv("results/chapter6/calibration_scores.csv")
    scores = scores[scores["skill"].eq("As assumed")].set_index("source")["mean"]
    estimated, true = np.exp(scores["Estimated skill"]), np.exp(scores["True skill"])
    return (
        "The predictions are also nearly as sharp as they can be. The probability given to what really happened is "
        f"{estimated:.1%} on average, against {true:.1%} if the true skills had been known. These are geometric means, "
        "which fit probabilities because they punish a prediction that was almost sure and wrong."
    )


def favourite_sentence() -> str:
    """Say how often the most probable results happened.

    Returns
    -------
    str
        Two sentences.

    """
    bins = pd.read_csv("results/chapter6/calibration.csv")
    lowest = 14  # the bins hold 5 percentage points each, so this one starts at 70%
    probable = bins[bins["bin"].ge(lowest)]
    sums = probable[["predicted", "happened"]].mul(probable["matches"], axis=0).assign(matches=probable["matches"])
    totals = sums.groupby(probable["skill"]).sum()
    predicted, happened = totals["predicted"] / totals["matches"], totals["happened"] / totals["matches"]
    assumed, curves = "As assumed", "Curves"
    return (
        f"Results that were predicted with a probability of 70% or more happened in {happened[assumed]:.1%} of the "
        f"cases when skill changed as the inference assumes, and the average prediction was {predicted[assumed]:.1%}. "
        f"When skill followed the curves, they happened in {happened[curves]:.1%}, and the average prediction was "
        f"{predicted[curves]:.1%}."
    )


def draw_season() -> None:
    """Draw every team's true skill, the red balls in its match urns and its estimate through the two seasons."""
    estimates = pd.read_csv("results/chapter5/season.csv")
    teams = estimates["team"].unique()
    figure = season_panels(teams)
    for number, team in enumerate(teams):
        place = (number // 4 + 1, number % 4 + 1)
        of_team = estimates[estimates["team"] == team]
        is_first = number == 0
        add_band(figure, of_team, "#d3e5f9", place, name="80% interval" if is_first else "")
        form = go.Scatter(
            x=of_team["matches"],
            y=of_team["urn_red"],
            mode="markers",
            marker={"color": "#1baf7a", "size": 5, "opacity": 0.3},
            name="Match urn, each match (right axis)",
            showlegend=is_first,
        )
        average_form = go.Scatter(
            x=of_team["matches"],
            y=of_team["urn_red"].rolling(5).mean(),
            mode="lines",
            line={"color": "#1baf7a", "width": 1.5},
            name="Match urn, average of five matches (right axis)",
            showlegend=is_first,
        )
        figure.add_traces([form, average_form], rows=place[0], cols=place[1], secondary_ys=[True, True])
        for column, color, name in (("middle", "#257de0", "Estimate"), ("true", "#f47230", "True skill")):
            line = go.Scatter(
                x=of_team["matches"],
                y=of_team[column],
                mode="lines",
                line={"color": color, "width": 2.5},
                name=name,
                showlegend=is_first,
            )
            figure.add_trace(line, *place)
    line_up_axes(figure)
    save_figure(figure, "5-season", height=1600)


def season_panels(teams: np.ndarray) -> go.Figure:
    """Make one empty panel per team, with the matches of the two seasons along the x-axis.

    Parameters
    ----------
    teams : np.ndarray
        The names of the twenty teams.

    Returns
    -------
    go.Figure
        Five rows of four panels.

    """
    figure = make_subplots(
        rows=5,
        cols=4,
        subplot_titles=teams,
        specs=[[{"secondary_y": True}] * 4] * 5,
        shared_xaxes=True,
        shared_yaxes=True,
        vertical_spacing=0.035,
        horizontal_spacing=0.02,
    )
    between_seasons = {"color": "#8a8a8a", "dash": "dot", "width": 1.5}
    figure.add_vline(x=38, line=between_seasons, exclude_empty_subplots=False)
    figure.update_xaxes(tickvals=[0, 19, 38, 57, 76], range=[-1, 77])
    figure.update_xaxes(title_text="Matches played", row=5)
    figure.update_yaxes(title_text="Skill pool", secondary_y=False, col=1)
    return figure


def line_up_axes(figure: go.Figure) -> None:
    """Show the skill pool on the left axis and the match urn on the right, with equal shares of red at equal heights.

    Parameters
    ----------
    figure : go.Figure
        The panels from `season_panels`.

    """
    s = load_parameters("fitted")
    drawn = s["match_urn_size"] / s["skill_pool_size"]
    lowest, highest = 595, 631  # red balls in the skill pool
    figure.update_yaxes(range=[lowest, highest], secondary_y=False)
    figure.update_yaxes(range=[lowest * drawn, highest * drawn], dtick=10, secondary_y=True)
    figure.update_yaxes(showgrid=False, showticklabels=False, secondary_y=True)
    figure.update_yaxes(title_text="Match urn", showticklabels=True, secondary_y=True, col=4)


def draw_calibration() -> None:
    """Draw how often each result happened against how probable it was predicted, with a panel for each result."""
    bins = pd.read_csv("results/chapter6/calibration.csv")
    bins = bins[bins["skill"].eq("As assumed")]
    outcomes = ["Home win", "Draw", "Away win"]
    figure = make_subplots(cols=3, subplot_titles=outcomes, shared_yaxes=True, horizontal_spacing=0.03)
    for col, outcome in enumerate(outcomes, start=1):
        of_outcome = bins[bins["outcome"].eq(outcome) & bins["matches"].ge(100)]
        honest = go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            line={"color": "#8a8a8a", "dash": "dot", "width": 1.5},
            name="As often as predicted",
            showlegend=col == 1,
        )
        dots = go.Scatter(
            x=of_outcome["predicted"],
            y=of_outcome["happened"],
            error_y={"array": 2 * of_outcome["standard_error"], "thickness": 1.5, "width": 0},
            mode="markers",
            marker={"color": "#257de0", "size": 8},
            name="Simulated matches, with two standard errors to each side",
            showlegend=col == 1,
        )
        figure.add_traces([honest, dots], rows=1, cols=col)
    figure.update_xaxes(title_text="Predicted probability", range=[0, 1], tickformat=".0%")
    figure.update_xaxes(tickvals=[0, 0.2, 0.4, 0.6, 0.8])
    figure.update_yaxes(range=[0, 1], tickformat=".0%")
    figure.update_yaxes(title_text="Share that happened", col=1)
    save_figure(figure, "6-calibration", height=560)


if __name__ == "__main__":
    main()
