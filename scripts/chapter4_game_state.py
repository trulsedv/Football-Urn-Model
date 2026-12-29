"""Split Premier League matches by game state: the home team leads, the score is level or the away team leads.

Each match is cut into segments, a new one starting whenever the game state changes. The nine groups of matches and the
three game states give 27 cells. Writes to results/chapter4 the values of every cell, game_state_real.csv, what changes
when a team takes the lead, game_state_lead_real.csv, the histograms, game_state_histograms.csv, checks of every
season, game_state_checks.csv, and the shots in every minute, game_state_minutes.csv:

    uv run python -m scripts.chapter4_game_state
"""

import numpy as np
import pandas as pd

from football_urn_model.archive import load_archived_season
from scripts.chapter4_formulas import save_column
from scripts.chapter4_premier_league import load_matches


def main() -> None:
    """Cut the matches into segments, and save the values, histograms and checks."""
    matches, shots = load_matches(game_state_seasons(), load_archived_season)
    shots = add_game_state(matches, shots)
    save_column(check_seasons(matches, shots), "game_state_checks")

    segments, shots = split_by_game_state(matches, shots)
    save_column(describe_cells(segments, shots), "game_state_real")
    save_column(effects_of_lead(segments, shots), "game_state_lead_real")
    save_column(all_histograms(segments, shots), "game_state_histograms")
    save_column(shots["minute"].value_counts().sort_index().reset_index(), "game_state_minutes")


def game_state_seasons() -> tuple[str, ...]:
    """List the seasons used: the complete ones in the archive of Understat.

    Returns
    -------
    tuple
        The first year of every season, 2014 to 2023.

    """
    return tuple(str(year) for year in range(2014, 2024))


def split_by_game_state(matches: pd.DataFrame, shots: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Cut the matches into segments, and give every segment and shot its group of matches.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches, with their group in the columns strength and home_team_is.
    shots : pd.DataFrame
        The result of `add_game_state`.

    Returns
    -------
    tuple
        The segments and the shots without own goals.

    """
    segments = cut_into_segments(matches, shots)
    shots = shots[~shots["is_own_goal"]]
    segments = count_shots(segments, shots)
    groups = matches[["game_id", "strength", "home_team_is"]]
    return segments.merge(groups, on="game_id"), shots.merge(groups, on="game_id")


def add_game_state(matches: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """Find the game state at every shot, and number the segments of each match from 0.

    An own goal counts for the other team. The goal that changes the game state belongs to the segment it ends.
    The shots are put in order by their id and not by their minute, since added time in the first half has the same
    minutes as the start of the second half.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches of `load_matches`.
    shots : pd.DataFrame
        The shots of `load_matches`.

    Returns
    -------
    pd.DataFrame
        The shots in order of time, with the columns is_home, is_own_goal, lead_after (home goals minus away goals),
        state (1 if the home team leads, 0 if level, -1 if the away team leads), state_after and segment.

    """
    shots = shots.merge(matches[["game_id", "home_team_id"]], on="game_id")
    shots = shots.sort_values(["game_id", "shot_id"], ignore_index=True)
    shots["xg"] = shots["xg"].astype(float)
    shots["is_home"] = shots["team_id"].eq(shots["home_team_id"]).astype(bool)
    shots["is_own_goal"] = shots["result"].eq("Own Goal").astype(bool)

    is_goal = shots["result"].isin(["Goal", "Own Goal"])
    is_for_home = shots["is_home"] != shots["is_own_goal"]
    goal = np.where(is_for_home, 1, -1) * is_goal
    shots["lead_after"] = goal.groupby(shots["game_id"]).cumsum()
    shots["state"] = np.sign(shots["lead_after"] - goal)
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
            "minute": goals.groupby("game_id")["minute"].cummax().astype("int64"),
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


def check_seasons(matches: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """Check that the goals among the shots add up to every match's result, and that the seasons are alike.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches.
    shots : pd.DataFrame
        The result of `add_game_state`.

    Returns
    -------
    pd.DataFrame
        One row per season, with its matches, the matches where the goals give another result, the own goals, the shots
        and their mean xG.

    """
    final_lead = shots.groupby("game_id")["lead_after"].last()
    lead_from_shots = matches["game_id"].map(final_lead)
    result = matches["home_goals"] - matches["away_goals"]
    is_wrong = lead_from_shots.ne(result)
    seasons = (
        matches
        .assign(is_wrong=is_wrong)
        .groupby("season")
        .agg(
            matches=("game_id", "size"),
            wrong_results=("is_wrong", "sum"),
        )
    )
    seasons["own_goals"] = shots.groupby("season")["is_own_goal"].sum()
    real_shots = shots[~shots["is_own_goal"]].groupby("season")["xg"]
    seasons["shots"] = real_shots.size()
    seasons["mean_xg"] = real_shots.mean()
    return seasons.reset_index()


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
    """Compute the size of every cell and its values of the four quantities.

    Parameters
    ----------
    segments : pd.DataFrame
        The result of `count_shots`, with the columns strength and home_team_is.
    shots : pd.DataFrame
        The shots without own goals, with the same two columns.

    Returns
    -------
    pd.DataFrame
        One row per quantity, cell and statistic. The means have a standard error.

    """
    cells = ["strength", "home_team_is", "state"]
    shots_of_cell = dict(list(shots.groupby(cells, observed=True)))
    descriptions = []
    for cell, cell_segments in segments.groupby(cells, observed=True):
        cell_shots = shots_of_cell[cell]
        home_xg = cell_shots[cell_shots["is_home"]]
        away_xg = cell_shots[~cell_shots["is_home"]]
        minutes = cell_segments["minutes"].sum()
        rows = [
            ("Size", "Matches", cell_segments["game_id"].nunique(), np.nan),
            ("Size", "Segments", len(cell_segments), np.nan),
            ("Size", "Minutes", minutes, np.nan),
            ("Size", "Shots", len(cell_shots), np.nan),
            ("Shots per minute", "Mean", *ratio_of_sums(cell_segments, "timed_shots", "minutes")),
            ("Home share of shots", "Mean", *ratio_of_sums(cell_segments, "home_shots", "shots")),
        ]
        for quantity, xg_shots in {"xG of a home shot": home_xg, "xG of an away shot": away_xg}.items():
            deviations = xg_shots["xg"] - xg_shots["xg"].mean()
            variance = (deviations**2).mean()
            skewness = (deviations**3).mean() / variance**1.5
            rows += [
                (quantity, "Mean", *ratio_of_sums(xg_shots.assign(shots=1), "xg", "shots")),
                (quantity, "Variance", variance, np.nan),
                (quantity, "Skewness", skewness, np.nan),
            ]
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


def effects_of_lead(segments: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """Compare the shots when a team leads with the shots when the score is level.

    The change from level is found in each of the nine groups of matches, and averaged over the three levels of combined
    strength. For the shots per minute, the open shots are first divided by the expected shots of `list_minutes`. The
    standard error is found as in `ratio_of_sums`, with the same matches drawn for both game states.

    Parameters
    ----------
    segments : pd.DataFrame
        The result of `count_shots`, with the columns strength and home_team_is.
    shots : pd.DataFrame
        The shots without own goals, with the same two columns.

    Returns
    -------
    pd.DataFrame
        One row per leading team, home or away and weaker, equal or stronger, with the change in each quantity.

    """
    xg = shots.assign(
        home_xg=shots["xg"].where(shots["is_home"], 0),
        away_xg=shots["xg"].where(~shots["is_home"], 0),
    )
    sums = pd.concat([segments, xg[["strength", "home_team_is", "game_id", "state", "home_xg", "away_xg"]]])
    sums = sums.pivot_table(
        index=["strength", "home_team_is", "game_id"],
        columns="state",
        values=["open_shots", "expected_shots", "home_shots", "shots", "home_xg", "away_xg"],
        aggfunc="sum",
        fill_value=0,
        observed=True,
    )

    rng = np.random.default_rng(1)
    changes = {}
    for (_, home_team), group in sums.groupby(["strength", "home_team_is"], observed=True):
        matches = len(group)
        times_drawn = rng.multinomial(matches, np.full(matches, 1 / matches), size=2000)
        all_once = np.ones((1, matches))
        drawn = pd.DataFrame(np.vstack([all_once, times_drawn]) @ group.to_numpy(), columns=group.columns)
        for leader, opponent, state in [("home", "away", 1), ("away", "home", -1)]:
            changes.setdefault((leader, home_team), []).append(changes_from_level(drawn, leader, opponent, state))

    opposite = {"Weaker": "Stronger", "Equal": "Equal", "Stronger": "Weaker"}
    rows = []
    for (leader, home_team), of_strengths in changes.items():
        average = sum(of_strengths) / len(of_strengths)
        row = {"leader": leader, "leader_is": home_team if leader == "home" else opposite[home_team]}
        for quantity in average.columns:
            row[quantity] = average[quantity].iloc[0]
            row[f"{quantity}_standard_error"] = average[quantity].iloc[1:].std(ddof=0)
        rows.append(row)
    return pd.DataFrame(rows).sort_values("leader", ascending=False, kind="stable")


def changes_from_level(sums: pd.DataFrame, leader: str, opponent: str, state: int) -> pd.DataFrame:
    """Compute how the quantities change from a level score to a lead.

    Parameters
    ----------
    sums : pd.DataFrame
        Sums over matches, with a column for each count and game state.
    leader : str
        The leading team: "home" or "away".
    opponent : str
        The other team.
    state : int
        The game state in which the leader leads.

    Returns
    -------
    pd.DataFrame
        The relative change in shots per minute, and the changes in the leader's share of the shots and in the mean xG
        of both teams' shots, for each row of sums.

    """
    sums = sums.copy()
    for each_state in (state, 0):
        sums["away_shots", each_state] = sums["shots", each_state] - sums["home_shots", each_state]
        sums["rate", each_state] = sums["open_shots", each_state] / sums["expected_shots", each_state]
        sums["share", each_state] = sums[f"{leader}_shots", each_state] / sums["shots", each_state]
        for name, team in {"leader_xg": leader, "opponent_xg": opponent}.items():
            sums[name, each_state] = sums[f"{team}_xg", each_state] / sums[f"{team}_shots", each_state]
    changes = {name: sums[name, state] - sums[name, 0] for name in ("share", "leader_xg", "opponent_xg")}
    relative_rate = sums["rate", state] / sums["rate", 0] - 1
    return pd.DataFrame({"rate": relative_rate, **changes})


def all_histograms(segments: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """Compute every cell's histogram of each quantity.

    The shots per minute and the home share have one value per segment, and the xG has one per shot. A segment that no
    minute among the first 90 belongs to has no shots per minute, and one without shots has no home share. The last
    range of the shots per minute holds everything from 1 and up. The home share has 11 ranges, so that one half is in
    the middle of a range.

    Parameters
    ----------
    segments : pd.DataFrame
        The result of `count_shots`, with the columns strength and home_team_is.
    shots : pd.DataFrame
        The shots without own goals, with the same two columns.

    Returns
    -------
    pd.DataFrame
        One row per quantity, cell and range: its lowest and highest value, and the number and share of values in it.

    """
    timed = segments[segments["minutes"] > 0]
    with_shots = segments[segments["shots"] > 0]
    rates = timed.assign(value=(timed["timed_shots"] / timed["minutes"]).clip(upper=1.01))
    home_shares = with_shots.assign(value=with_shots["home_shots"] / with_shots["shots"])
    xg = shots.assign(value=shots["xg"])
    twentieths = np.arange(21) / 20
    quantities = {
        "Shots per minute": (rates, np.append(twentieths, 1.05)),
        "Home share of shots": (home_shares, np.linspace(0, 1, 12)),
        "xG of a home shot": (xg[xg["is_home"]], twentieths),
        "xG of an away shot": (xg[~xg["is_home"]], twentieths),
    }
    histograms = []
    for quantity, (values, edges) in quantities.items():
        for cell, in_cell in values.groupby(["strength", "home_team_is", "state"], observed=True):
            counts, _ = np.histogram(in_cell["value"], edges)
            histogram = pd.DataFrame({"low": edges[:-1], "high": edges[1:], "count": counts})
            histogram["share"] = histogram["count"] / len(in_cell)
            names = dict(zip(["strength", "home_team", "game_state"], cell, strict=True))
            histograms.append(histogram.assign(quantity=quantity, **names))
    columns = ["quantity", "strength", "home_team", "game_state", "low", "high", "count", "share"]
    return name_game_states(pd.concat(histograms)[columns])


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
    quantities = ["Size", "Shots per minute", "Home share of shots", "xG of a home shot", "xG of an away shot"]
    return rows.sort_values("quantity", key=lambda column: column.map(quantities.index), kind="stable")


if __name__ == "__main__":
    main()
