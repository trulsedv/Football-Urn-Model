"""Appendix B.4: one team plays ten seasons, and its points and expected points are compared with its true skill.

Every team's skill is constant through the first season. Through the next nine, the first team's skill rises and falls
twice, and the other teams' skill follows smooth curves. Uses the fitted parameters. Writes the first team's
estimates and points to results/chapter5/signals.csv, its place in every season's league to
results/chapter5/places.csv, and the points that two levels of skill give, points_of_skill.csv:

    uv run python -m scripts.show_signals
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from football_urn_model.simulate import load_parameters
from scripts.shared.book import add_band, markdown_table, save_figure, save_results, write_between_markers
from scripts.shared.league import (
    constant_then_curves,
    even_belief,
    follow_league,
    list_estimates,
    play_schedule,
    round_robin,
)
from scripts.shared.points import points_from_shots, points_of_skill, points_per_team


def main() -> None:
    """Play the seasons, estimate every team's skill, and show the first team's results in the book."""
    s = load_parameters("fitted")
    rng = np.random.default_rng(1)
    teams = [f"Team {number:02d}" for number in range(1, 21)]
    schedule = round_robin(teams, 10)

    true_skill = ten_seasons_of_skill(teams, rng)
    matches, shots = play_schedule(schedule, true_skill, s, rng)
    _, after, _ = follow_league(s, matches, shots)
    estimates = list_estimates(matches, after, true_skill, even_belief(s)).drop(columns="urn_red")

    points = points_per_team(matches, true_skill, s)
    signals = estimates.merge(points, on=["team", "matches"], how="left")  # no points before the first match
    save_results(league_places(signals), "places", chapter=5)

    of_first = signals[signals["team"].eq(teams[0])]
    shot_points = first_team_points_from_shots(matches, shots, estimates, s)
    save_results(of_first.merge(shot_points, on="matches", how="left"), "signals", chapter=5)
    save_results(points_of_two_levels(s), "points_of_skill", chapter=5)

    write_between_markers([places_table()], "docs/book/B-data-and-checks.md", "table B.4")
    draw_signals()


def points_of_two_levels(s: dict[str, int]) -> pd.DataFrame:
    """Compute the points per match that two levels of skill give against an average team, home and away.

    Parameters
    ----------
    s : dict
        The model parameters.

    Returns
    -------
    pd.DataFrame
        One row per level: red_balls and points.

    """
    levels = np.array([593, 633])
    average_team = np.full(2, 613)
    at_home, _ = points_of_skill(levels, average_team, s)
    _, away = points_of_skill(average_team, levels, s)
    return pd.DataFrame({"red_balls": levels, "points": (at_home + away) / 2})


def first_team_points_from_shots(
    matches: pd.DataFrame,
    shots: pd.DataFrame,
    estimates: pd.DataFrame,
    s: dict[str, int],
) -> pd.DataFrame:
    """Compute the points the first team could expect from the shots of its matches and the estimates before them.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches from `play_schedule`.
    shots : pd.DataFrame
        The shots from `play_schedule`.
    estimates : pd.DataFrame
        The result of `list_estimates`.
    s : dict
        The model parameters.

    Returns
    -------
    pd.DataFrame
        One row per match: matches (how many the team has played, this one included) and shot_points.

    """
    is_home = matches["home_team"].eq("Team 01")
    played = matches[is_home | matches["away_team"].eq("Team 01")].copy()
    estimate = estimates.set_index(["team", "matches"])["middle"]
    for side in ("home", "away"):
        before_match = pd.MultiIndex.from_frame(played[[f"{side}_team", "round"]])
        played[f"{side}_estimate"] = estimate[before_match].to_numpy()
    of_home, of_away = points_from_shots(played, shots, s).T
    shot_points = np.where(is_home[played.index], of_home, of_away)
    return pd.DataFrame({"matches": played["round"] + 1, "shot_points": shot_points})


def ten_seasons_of_skill(teams: list[str], rng: np.random.Generator) -> pd.DataFrame:
    """Keep every team's skill constant through the first season, and let it change through the next nine.

    Parameters
    ----------
    teams : list
        The teams.
    rng : np.random.Generator
        The source of the other teams' curves.

    Returns
    -------
    pd.DataFrame
        One row per team and round: team, round, red_balls.

    """
    true_skill = constant_then_curves(teams, 10, rng)
    # The first team goes from the middle almost to the ends of the teams' range, and back again, twice.
    season, changing = 38, 9 * 38  # rounds
    share_of_change = np.arange(1, changing + 1) / changing
    curve = np.round(613 + 7 * np.sin(2 * 2 * np.pi * share_of_change)).astype(int)
    true_skill.loc[true_skill["team"].eq(teams[0]), "red_balls"] = np.concatenate([np.full(season, 613), curve])
    return true_skill


def league_places(signals: pd.DataFrame) -> pd.DataFrame:
    """Find the first team's place in every season, by its points and by its true skill.

    Parameters
    ----------
    signals : pd.DataFrame
        Every team's points and true skill after each match.

    Returns
    -------
    pd.DataFrame
        One row per season: the points, the points the true skill would give on average, and the two places.

    """
    played = signals[signals["matches"] > 0]
    season = ((played["matches"] - 1) // 38 + 1).rename("season")
    by_season = played.groupby([season, "team"])
    totals = by_season.agg(points=("points", "sum"), skill_points=("skill_points", "sum"), true=("true", "mean"))
    places = totals.groupby("season")[["points", "true"]].rank(ascending=False, method="min").astype(int)
    totals[["place_by_points", "place_by_skill"]] = places
    return totals.xs("Team 01", level="team").drop(columns="true").reset_index()


def places_table() -> str:
    """Lay out the team's place in the league in each season of appendix B.4.

    Returns
    -------
    str
        The table as Markdown.

    """
    places = pd.read_csv("results/chapter5/places.csv").round(0).astype(int)
    header = ["Season", "Points", "Points its skill would give", "Place by points", "Place by true skill"]
    rows = places.astype(str).to_numpy().tolist()
    return markdown_table("The team's ten seasons", header, rows)


def draw_signals() -> None:
    """Draw one team's true skill and estimate through ten seasons, with its points and expected points."""
    signals = pd.read_csv("results/chapter5/signals.csv")
    matches = signals["matches"]
    figure = make_subplots(specs=[[{"secondary_y": True}]])
    add_band(figure, signals, "#b9d4f5", (1, 1), name="Estimate, 80% interval")

    points = [
        ("points", "#404040", "Points"),
        ("shot_points", "#c2347a", "Expected points from shots and estimate"),
        ("urn_points", "#1baf7a", "Expected points from match urn"),
    ]
    for column, color, name in points:
        each = go.Scatter(x=matches, y=signals[column], mode="markers", showlegend=False)
        each.marker = {"color": color, "size": 6, "opacity": 0.2}
        average = go.Scatter(x=matches, y=signals[column].rolling(5).mean(), mode="lines", name=name)
        average.line = {"color": color, "width": 1.5}
        figure.add_traces([each, average], secondary_ys=[True, True])
    for column, color, width, name in (("middle", "#257de0", 4, "Estimate"), ("true", "#f47230", 5, "True skill")):
        line = go.Scatter(x=matches, y=signals[column], mode="lines", line={"color": color, "width": width}, name=name)
        figure.add_trace(line)

    for season in range(1, 10):
        figure.add_vline(x=38 * season, line={"color": "#8a8a8a", "dash": "dot", "width": 1})
    middle_of_season = [38 * season + 19 for season in range(10)]
    figure.update_xaxes(tickvals=middle_of_season, ticktext=list(range(1, 11)), range=[-2, 382])
    figure.update_xaxes(title_text="Season (dots: each match; thin lines: average of five matches)")

    # Equal heights mean equal skill: the points are those the red balls give against an average team.
    scale = pd.read_csv("results/chapter5/points_of_skill.csv")
    line = np.polynomial.Polynomial.fit(scale["points"], scale["red_balls"], deg=1)
    red_balls = [line(-0.12), line(3.12)]
    figure.update_yaxes(title_text="Red balls in the skill pool", range=red_balls, secondary_y=False)
    figure.update_yaxes(title_text="Points per match", range=[-0.12, 3.12], dtick=1, secondary_y=True)
    figure.update_yaxes(showgrid=False, secondary_y=True)
    figure.update_layout(legend_traceorder="reversed")
    save_figure(figure, "B4-signals", height=850)


if __name__ == "__main__":
    main()
