"""Appendix B.2: how the shots in the Premier League change with the game state.

The nine groups of matches and the three game states give 27 cells. Writes to results/chapter4 what each group holds,
groups.csv, the means of every cell, game_state_cells.csv, and the change from a level score to a lead,
game_state_lead.csv:

    uv run python -m scripts.game_state
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from scripts.shared.book import markdown_table, save_figure, save_results, write_between_markers
from scripts.shared.nine_groups import example_matchups, load_matches
from scripts.shared.nine_groups_figure import style


def main() -> None:
    """Cut the matches into segments, and show the means and the changes in the book."""
    matches, shots = load_matches()
    shots = add_game_state(shots)
    segments = cut_into_segments(matches, shots)
    shots = shots[~shots["is_own_goal"]]
    segments = count_shots(segments, shots)
    segments = segments.merge(matches[["game_id", "strength", "home_team_is"]], on="game_id")

    groups = []
    for strength, home_team in example_matchups():
        in_group = matches["strength"].eq(strength) & matches["home_team_is"].eq(home_team)
        groups.append(describe_group(matches[in_group], strength, home_team))
    save_results(pd.DataFrame(groups), "groups", chapter=4)
    cells = describe_cells(segments, shots)
    save_results(cells, "game_state_cells", chapter=4)
    save_results(changes_with_lead(cells), "game_state_lead", chapter=4)

    appendix = "docs/book/B-data-and-checks.md"
    write_between_markers([group_table()], appendix, "table B.2 groups")
    write_between_markers([lead_table()], appendix, "table B.2 lead")
    draw_game_states()


def describe_group(group: pd.DataFrame, strength: str, home_team: str) -> dict[str, str | float]:
    """Describe which matches a group holds.

    Parameters
    ----------
    group : pd.DataFrame
        The matches.
    strength : str
        The teams' combined strength: "Low", "Middle" or "High".
    home_team : str
        The home team against the away team: "Weaker", "Equal" or "Stronger".

    Returns
    -------
    dict
        The number of matches, the range of the summed points and of the difference.

    """
    return {
        "strength": strength,
        "home_team": home_team,
        "matches": len(group),
        "sum_low": group["points_sum"].min(),
        "sum_high": group["points_sum"].max(),
        "difference_low": group["points_difference"].min(),
        "difference_high": group["points_difference"].max(),
    }


def add_game_state(shots: pd.DataFrame) -> pd.DataFrame:
    """Find the game state at every shot, and number the segments of each match from 0.

    The goal that changes the game state belongs to the segment it ends.

    Parameters
    ----------
    shots : pd.DataFrame
        The shots of `load_matches`.

    Returns
    -------
    pd.DataFrame
        The shots with the columns state (1 if the home team leads, 0 if level, -1 if the away team leads), state_after
        and segment.

    """
    shots["state"] = np.sign(shots["lead"])
    shots["state_after"] = np.sign(shots["lead_after"])
    changes_state = shots["state"].ne(shots["state_after"]).astype(int)
    shots["segment"] = changes_state.groupby(shots["game_id"]).cumsum() - changes_state
    return shots


def cut_into_segments(matches: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """List the segments of every match, with their game state and their minutes.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches.
    shots : pd.DataFrame
        The result of `add_game_state`.

    Returns
    -------
    pd.DataFrame
        One row per segment: game_id, segment, state, and the sums of `list_minutes`.

    """
    first = pd.DataFrame({"game_id": matches["game_id"], "segment": 0, "state": 0})
    changes = shots[shots["state"] != shots["state_after"]]
    later = pd.DataFrame(
        {"game_id": changes["game_id"], "segment": changes["segment"] + 1, "state": changes["state_after"]},
    )
    segments = pd.concat([first, later]).sort_values(["game_id", "segment"], ignore_index=True)

    sums = list_minutes(matches, shots).groupby(["game_id", "segment"]).sum()
    sums = sums[["minutes", "timed_shots", "open_shots", "expected_shots"]]
    return segments.merge(sums, on=["game_id", "segment"], how="left").fillna(0)


def list_minutes(matches: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """List the first 90 minutes of every match, with the shots in each and the segment it belongs to.

    Understat gives whole minutes, so a minute belongs to the segment it starts in. It does not say when a match ended,
    so added time is left out.

    There are few shots just after a goal, while play is restarted. The open shots are those outside the two minutes
    after a goal. The expected shots are the open shots if only the minute of the match mattered: the average over all
    matches where that minute is not just after a goal.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches.
    shots : pd.DataFrame
        The result of `add_game_state`.

    Returns
    -------
    pd.DataFrame
        One row per minute, with the columns game_id, segment, minutes (always 1), timed_shots, open_shots and
        expected_shots.

    """
    minutes = matches[["game_id"]].merge(pd.DataFrame({"minute": range(90)}), how="cross")
    counts = shots[~shots["is_own_goal"]].groupby(["game_id", "minute"]).size().rename("timed_shots")
    minutes = minutes.merge(counts, on=["game_id", "minute"], how="left").fillna({"timed_shots": 0})

    goals = shots[shots["result"].isin(["Goal", "Own Goal"])]
    changes_state = goals["state"].ne(goals["state_after"])
    last_goal = pd.DataFrame(
        {
            "game_id": goals["game_id"],
            "minute": goals.groupby("game_id")["minute"].cummax(),
            "segment": goals["segment"] + changes_state,
        },
    )
    last_goal["goal_minute"] = last_goal["minute"]
    minutes = pd.merge_asof(
        minutes.sort_values("minute", kind="stable"),
        last_goal.sort_values("minute", kind="stable"),
        on="minute",
        by="game_id",
        allow_exact_matches=False,
    )
    minutes["segment"] = minutes["segment"].fillna(0).astype(int)
    minutes["minutes"] = 1

    is_open = ~(minutes["minute"] - minutes["goal_minute"]).le(2)
    minutes["open_shots"] = minutes["timed_shots"].where(is_open, 0)
    average = minutes["timed_shots"].where(is_open).groupby(minutes["minute"]).transform("mean")
    minutes["expected_shots"] = average.where(is_open, 0)
    return minutes


def count_shots(segments: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """Count every segment's shots, also those in added time.

    Parameters
    ----------
    segments : pd.DataFrame
        The result of `cut_into_segments`.
    shots : pd.DataFrame
        The result of `add_game_state`, without own goals.

    Returns
    -------
    pd.DataFrame
        The segments, with the columns shots and home_shots.

    """
    counts = shots.groupby(["game_id", "segment"]).agg(shots=("is_home", "size"), home_shots=("is_home", "sum"))
    return segments.merge(counts, on=["game_id", "segment"], how="left").fillna({"shots": 0, "home_shots": 0})


def describe_cells(segments: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """Compute the mean of the four quantities in every cell, with its standard error.

    Parameters
    ----------
    segments : pd.DataFrame
        The result of `count_shots`, with the columns strength and home_team_is.
    shots : pd.DataFrame
        The shots without own goals, with the same two columns.

    Returns
    -------
    pd.DataFrame
        One row per quantity, cell and statistic. The statistic is the mean, except for the shots per minute, which also
        have a row for the shots relative to those expected from the minutes of the match (`list_minutes`).

    """
    cells = ["strength", "home_team_is", "state"]
    shots_of_cell = dict(list(shots.groupby(cells, observed=True)))
    descriptions = []
    for cell, cell_segments in segments.groupby(cells, observed=True):
        cell_shots = shots_of_cell[cell]
        home_xg = cell_shots[cell_shots["is_home"]]
        away_xg = cell_shots[~cell_shots["is_home"]]
        rows = [
            ("Shots per minute", "Mean", *ratio_of_sums(cell_segments, "timed_shots", "minutes")),
            ("Shots per minute", "Relative to expected", *ratio_of_sums(cell_segments, "open_shots", "expected_shots")),
            ("Home share of shots", "Mean", *ratio_of_sums(cell_segments, "home_shots", "shots")),
        ]
        for quantity, xg_shots in {"xG of a home shot": home_xg, "xG of an away shot": away_xg}.items():
            rows.append((quantity, "Mean", *ratio_of_sums(xg_shots.assign(shots=1), "xg", "shots")))
        description = pd.DataFrame(rows, columns=["quantity", "statistic", "value", "standard_error"])
        description[["strength", "home_team", "game_state"]] = cell
        descriptions.append(description)
    columns = ["quantity", "strength", "home_team", "game_state", "statistic", "value", "standard_error"]
    return name_game_states(pd.concat(descriptions)[columns])


def ratio_of_sums(rows: pd.DataFrame, numerator: str, denominator: str) -> tuple[float, float]:
    """Divide one sum by another over a cell, with the standard error.

    The standard error is how much the ratio varies when the cell's matches are drawn again with replacement, 2,000
    times.

    Parameters
    ----------
    rows : pd.DataFrame
        The cell's segments or shots.
    numerator : str
        The column to sum above the line.
    denominator : str
        The column to sum below the line.

    Returns
    -------
    tuple
        The ratio and its standard error.

    """
    per_match = rows.groupby("game_id")[[numerator, denominator]].sum().to_numpy(dtype=float)
    above, below = per_match.sum(axis=0)

    rng = np.random.default_rng(1)
    matches = len(per_match)
    times_drawn = rng.multinomial(matches, np.full(matches, 1 / matches), size=2000)
    redrawn = times_drawn @ per_match
    standard_error = np.std(redrawn[:, 0] / redrawn[:, 1])
    return above / below, standard_error


def changes_with_lead(cells: pd.DataFrame) -> pd.DataFrame:
    """Compute how the shots change from a level score to a lead.

    The change is found in each of the nine groups of matches, and averaged over the three levels of combined strength.
    The change in shots per minute is found from the open shots relative to the expected shots of `list_minutes`.

    Parameters
    ----------
    cells : pd.DataFrame
        The result of `describe_cells`.

    Returns
    -------
    pd.DataFrame
        One row per leading team, with the relative change in shots per minute, and the changes in the leader's share of
        the shots and in the mean xG of its shots.

    """
    values = cells.pivot_table(
        index=["home_team", "strength"],
        columns=["quantity", "statistic", "game_state"],
        values="value",
        observed=True,
    )
    rate = values["Shots per minute", "Relative to expected"]
    home_share = values["Home share of shots", "Mean"]
    home_xg = values["xG of a home shot", "Mean"]
    away_xg = values["xG of an away shot", "Mean"]
    home_leads = pd.DataFrame(
        {
            "rate": rate["Home team leads"] / rate["Level"] - 1,
            "share": home_share["Home team leads"] - home_share["Level"],
            "xg": home_xg["Home team leads"] - home_xg["Level"],
        },
    )
    away_leads = pd.DataFrame(
        {
            "rate": rate["Away team leads"] / rate["Level"] - 1,
            "share": home_share["Level"] - home_share["Away team leads"],
            "xg": away_xg["Away team leads"] - away_xg["Level"],
        },
    )
    changes = pd.concat({"Home": home_leads, "Away": away_leads}, names=["leading_team"])
    return changes.groupby(["leading_team", "home_team"], observed=True, sort=False).mean().reset_index()


def name_game_states(rows: pd.DataFrame) -> pd.DataFrame:
    """Replace the numbers of the game states with names, and sort by quantity.

    Parameters
    ----------
    rows : pd.DataFrame
        The rows, with the game state as 1, 0 or -1.

    Returns
    -------
    pd.DataFrame
        The rows, with the quantities together.

    """
    names = {1: "Home team leads", 0: "Level", -1: "Away team leads"}
    rows = rows.assign(game_state=rows["game_state"].map(names))
    quantities = ["Shots per minute", "Home share of shots", "xG of a home shot", "xG of an away shot"]
    return rows.sort_values("quantity", key=lambda column: column.map(quantities.index), kind="stable")


def group_table() -> str:
    """Lay out which Premier League matches each group holds.

    Returns
    -------
    str
        The table as Markdown.

    """
    groups = pd.read_csv("results/chapter4/groups.csv")
    rows = []
    for group in groups.to_dict("records"):
        summed_points = f"{group['sum_low']:.0f} to {group['sum_high']:.0f}"
        difference = f"{group['difference_low']:.0f} to {group['difference_high']:.0f}"
        rows.append([group["strength"], group["home_team"], str(group["matches"]), summed_points, difference])
    header = ["Combined strength", "Home team", "Matches", "Summed points", "Home minus away points"]
    return markdown_table("The nine groups of Premier League matches", header, rows)


def lead_table() -> str:
    """Lay out how the shots change when a team takes the lead.

    Returns
    -------
    str
        The table as Markdown.

    """
    changes = pd.read_csv("results/chapter4/game_state_lead.csv").set_index(["leading_team", "home_team"])
    order = pd.MultiIndex.from_product([["Home", "Away"], ["Weaker", "Equal", "Stronger"]], names=changes.index.names)
    changes = changes.loc[order].reset_index()
    rows = [
        [
            f"{change['leading_team']} team",
            change["home_team"],
            f"{100 * change['share']:+.0f} points",
            f"{change['xg']:+.3f}",
            f"{change['rate']:+.0%}",
        ]
        for change in changes.to_dict("records")
    ]
    header = [
        "In the lead",
        "Home team is",
        "The leader's share of the shots",
        "xG of the leader's shots",
        "Shots per minute",
    ]
    return markdown_table("What changes from a level score to a lead", header, rows)


def draw_game_states() -> None:
    """Draw the mean of each quantity in the 27 cells, with one panel for each quantity."""
    cells = pd.read_csv("results/chapter4/game_state_cells.csv")
    means = cells[cells["statistic"].eq("Mean")]
    quantities = means["quantity"].unique()
    figure = make_subplots(rows=2, cols=2, subplot_titles=quantities, vertical_spacing=0.16, horizontal_spacing=0.07)
    game_states = {"Home team leads": "#257de0", "Level": "#8a8a8a", "Away team leads": "#f47230"}
    for number, quantity in enumerate(quantities):
        for shift, (game_state, color) in zip((-0.2, 0, 0.2), game_states.items(), strict=True):
            of_state = means[means["quantity"].eq(quantity) & means["game_state"].eq(game_state)]
            dots = go.Scatter(
                x=[position + shift for position in (0, 1, 2, 4, 5, 6, 8, 9, 10)],
                y=of_state["value"],
                error_y={"array": 2 * of_state["standard_error"], "thickness": 1.5, "width": 0},
                mode="markers",
                marker={"color": color, "size": 9},
                name=game_state,
                showlegend=number == 0,
            )
            figure.add_trace(dots, row=number // 2 + 1, col=number % 2 + 1)
    style(figure, height=800)
    save_figure(figure, "B2-game-state", height=800)


if __name__ == "__main__":
    main()
