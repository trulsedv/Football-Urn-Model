"""Section 8.2 and appendix B.8: how good the model believes that each Premier League team has been.

The inference follows the teams through the training seasons and the validation season with the fitted parameters.
Writes to results/chapter8 the estimate of every team before each of its matches, team_skill.csv, how much it moved
within each season, changes.csv, and the points of the team whose estimate moved the most, changed_most.csv. Uses the
points of two levels of skill from show_signals:

    uv run python -m scripts.team_skill
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from football_urn_model.data import load_seasons
from football_urn_model.fitting import follow_teams, observe
from football_urn_model.inference import summarise
from football_urn_model.simulate import load_parameters
from scripts.shared.book import add_band, save_figure, save_results
from scripts.shared.points import points_from_shots
from scripts.shared.signals_figure import signals_figure


def main() -> None:
    """Estimate the skill of every team, and draw all of them and the one that changed the most."""
    s = load_parameters("fitted")
    matches, shots = load_seasons(range(2014, 2025))
    beliefs, _ = follow_teams(s, observe(matches, shots[~shots["is_own_goal"]]))
    estimates = list_teams(matches, beliefs)
    save_results(estimates, "team_skill", chapter=8)

    changes = changes_within_seasons(estimates)
    save_results(changes, "changes", chapter=8)
    most = changes.iloc[0]
    nearby = estimates["season"].between(most["season"] - 1, most["season"] + 1)
    of_team = estimates[estimates["team"].eq(most["team"]) & nearby]
    save_results(add_points(of_team, estimates, shots, s), "changed_most", chapter=8)

    draw_teams()
    draw_changed_most()


def list_teams(matches: pd.DataFrame, beliefs: np.ndarray) -> pd.DataFrame:
    """List the estimate of both teams before every match.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches from `load_seasons`.
    beliefs : np.ndarray
        The beliefs before each match, by match, team (home, away) and m_s.

    Returns
    -------
    pd.DataFrame
        One row per team and match: team, season, game_id, is_home, goals_ahead, low, middle, high and matches, the
        number of matches before this one for a team that has been in the league since the first season.

    """
    goals_ahead = matches["home_goals"] - matches["away_goals"]
    sides = []
    for number, side in enumerate(("home", "away")):
        of_side = matches[["season", "game_id"]].assign(team=matches[f"{side}_team"], is_home=side == "home")
        of_side["goals_ahead"] = goals_ahead if side == "home" else -goals_ahead
        of_side[["low", "middle", "high"]] = summarise(beliefs[:, number])
        sides.append(of_side)
    estimates = pd.concat(sides).sort_index(kind="stable")  # in the order the matches were played
    in_season = estimates.groupby(["team", "season"]).cumcount()
    estimates["matches"] = 38 * (estimates["season"] - estimates["season"].min()) + in_season
    return estimates.sort_values(["team", "matches"], ignore_index=True)


def changes_within_seasons(estimates: pd.DataFrame) -> pd.DataFrame:
    """Find how far each team's estimate moved within each season, except a team's first season in the league.

    In the first season after a team is new to the model, the estimate mostly moves because the model learns.

    Parameters
    ----------
    estimates : pd.DataFrame
        The result of `list_teams`.

    Returns
    -------
    pd.DataFrame
        One row per team and season, the largest change first: team, season, first and last (the estimates before the
        first and the last match), lowest, highest and change, the distance between these two.

    """
    middle = estimates.groupby(["team", "season"])["middle"]
    changes = middle.agg(first="first", last="last", lowest="min", highest="max").reset_index()
    changes["change"] = changes["highest"] - changes["lowest"]
    was_in_league = changes.groupby("team")["season"].diff().eq(1)
    return changes[was_in_league].sort_values("change", ascending=False, kind="stable")


def add_points(of_team: pd.DataFrame, estimates: pd.DataFrame, shots: pd.DataFrame, s: dict[str, int]) -> pd.DataFrame:
    """Add a team's points in each match, and the points it could expect from the shots and the estimates.

    Parameters
    ----------
    of_team : pd.DataFrame
        The team's rows of `list_teams`.
    estimates : pd.DataFrame
        The rows of all the teams.
    shots : pd.DataFrame
        The shots from `load_seasons`.
    s : dict
        The model parameters.

    Returns
    -------
    pd.DataFrame
        The team's rows with points and shot_points.

    """
    middle = estimates.set_index(["is_home", "game_id"])["middle"]
    game_ids = of_team["game_id"]
    played = pd.DataFrame({"game_id": game_ids})
    played["home_estimate"] = middle[True][game_ids].to_numpy()
    played["away_estimate"] = middle[False][game_ids].to_numpy()

    # An own goal is not a chance that could have ended the other way, so it is a certain goal for the other team.
    own_goal = shots["is_own_goal"]
    shots = shots.assign(
        match_round=(10 * shots["minute"]).clip(upper=s["rounds"]),  # added time counts as the last round
        is_home=shots["is_home"] != own_goal,
        xg=shots["xg"].mask(own_goal, 1),
        is_goal=shots["lead_after"] != shots["lead"],
    )
    of_home, of_away = points_from_shots(played, shots, s).T
    points = 3 * (of_team["goals_ahead"] > 0) + (of_team["goals_ahead"] == 0)
    return of_team.assign(points=points, shot_points=np.where(of_team["is_home"], of_home, of_away))


def draw_teams() -> None:
    """Draw the estimate of every team through the eleven seasons, one panel per team."""
    estimates = pd.read_csv("results/chapter8/team_skill.csv")
    teams = estimates["team"].unique()
    columns = 5
    rows = len(teams) // columns
    figure = make_subplots(
        rows=rows,
        cols=columns,
        subplot_titles=teams,
        shared_xaxes=True,
        shared_yaxes=True,
        vertical_spacing=0.025,
        horizontal_spacing=0.015,
    )
    of_league = estimates.groupby("matches", as_index=False)["middle"].mean()
    for number, team in enumerate(teams):
        place = (number // columns + 1, number % columns + 1)
        average = go.Scatter(x=of_league["matches"], y=of_league["middle"], mode="lines", name="Average of the league")
        average.update(line={"color": "#8a8a8a", "width": 1.5}, showlegend=number == 0)
        figure.add_trace(average, *place)
        of_team = estimates[estimates["team"].eq(team)]
        stay = of_team["season"].diff().gt(1).cumsum()  # a new number when the team comes back to the league
        for stay_number, of_stay in of_team.groupby(stay):
            in_legend = number == 0 and stay_number == 0
            add_band(figure, of_stay, "#b9d4f5", place, name="80% interval" if in_legend else "")
            line = go.Scatter(x=of_stay["matches"], y=of_stay["middle"], mode="lines", name="Estimate")
            line.update(line={"color": "#257de0", "width": 2}, showlegend=in_legend)
            figure.add_trace(line, *place)

    figure.add_vrect(x0=380, x1=418, fillcolor="#ececec", line_width=0, layer="below")  # the validation season
    season_starts = [38 * season for season in range(0, 11, 2)]
    figure.update_xaxes(tickvals=season_starts, ticktext=[2014, 2016, 2018, 2020, 2022, 2024], range=[-4, 420])
    figure.update_xaxes(title_text="Start of season", row=rows)
    figure.update_yaxes(range=[596, 632], dtick=10, tick0=600)
    figure.update_yaxes(title_text="Skill pool", col=1)
    save_figure(figure, "8-team-skill", height=1700)


def draw_changed_most() -> None:
    """Draw the estimate, points and expected points of the team that changed the most, with a season on each side."""
    signals = pd.read_csv("results/chapter8/changed_most.csv")
    points = [
        ("points", "#404040", "Points"),
        ("shot_points", "#c2347a", "Expected points from shots and estimate"),
    ]
    figure = signals_figure(signals, points, [("middle", "#257de0", 4, "Estimate")])
    starts = signals.groupby("season")["matches"].min()
    for start in starts[1:]:
        figure.add_vline(x=start, line={"color": "#8a8a8a", "dash": "dot", "width": 1})
    names = [f"{season}/{(season + 1) % 100}" for season in starts.index]
    figure.update_xaxes(tickvals=starts + 19, ticktext=names)
    figure.update_xaxes(title_text="Season (dots: each match; thin lines: average of five matches)")
    save_figure(figure, "B8-changed-most", height=750)


if __name__ == "__main__":
    main()
