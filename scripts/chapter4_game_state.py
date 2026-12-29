"""Split Premier League matches by game state: the home team leads, the score is level or the away team leads.

Each match is cut into segments, a new one starting whenever the game state changes. The nine groups of matches and the
three game states give 27 cells. Writes to results/chapter4 the values of every cell, game_state_real.csv, the
histograms, game_state_histograms.csv, checks of every season, game_state_checks.csv, and the shots in every minute,
game_state_minutes.csv:

    uv run python -m scripts.chapter4_game_state
"""

import numpy as np
import pandas as pd

from scripts.chapter4_formulas import save_column
from scripts.chapter4_premier_league import load_matches


def main() -> None:
    """Cut the matches into segments, and save the values, histograms and checks."""
    matches, shots = load_matches(game_state_seasons())
    shots = add_game_state(matches, shots)
    save_column(check_seasons(matches, shots), "game_state_checks")

    segments, shots = split_by_game_state(matches, shots)
    save_column(describe_cells(segments, shots), "game_state_real")
    save_column(all_histograms(segments, shots), "game_state_histograms")
    save_column(shots["minute"].value_counts().sort_index().reset_index(), "game_state_minutes")


def game_state_seasons() -> tuple[str, ...]:
    """List the seasons used: all with xG from Understat, except 2025/26, which is kept for the final test.

    Returns
    -------
    tuple
        The first year of every season, 2014 to 2024.

    """
    return tuple(str(year) for year in range(2014, 2025))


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
    shots = shots.sort_values(["game_id", "minute", "shot_id"], ignore_index=True)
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
    """List the segments of every match, with their game state and length.

    Understat gives whole minutes, so a goal is placed in the middle of its minute. It does not say when a match ended,
    so the length only covers the first 90 minutes.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches.
    shots : pd.DataFrame
        The result of `add_game_state`.

    Returns
    -------
    pd.DataFrame
        One row per segment: game_id, segment, state, start, end and minutes.

    """
    first = pd.DataFrame({"game_id": matches["game_id"], "segment": 0, "state": 0, "start": 0.0})
    changes = shots[shots["state"] != shots["state_after"]]
    later = pd.DataFrame(
        {
            "game_id": changes["game_id"],
            "segment": changes["segment"] + 1,
            "state": changes["state_after"],
            "start": changes["minute"].astype(float) + 0.5,
        },
    )
    segments = pd.concat([first, later]).sort_values(["game_id", "segment"], ignore_index=True)
    segments["start"] = segments["start"].clip(upper=90)
    segments["end"] = segments.groupby("game_id")["start"].shift(-1).fillna(90)
    segments["minutes"] = segments["end"] - segments["start"]
    return segments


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
    """Count every segment's shots, and the shots it would have if only the minute of the match mattered.

    Shots do not come equally often in every minute, and a lead comes later in a match than a level score. The expected
    shots are the average number of shots, over all matches, in the minutes the segment covers.

    Parameters
    ----------
    segments : pd.DataFrame
        The result of `cut_into_segments`.
    shots : pd.DataFrame
        The result of `add_game_state`, without own goals.

    Returns
    -------
    pd.DataFrame
        The segments, with the columns shots, home_shots, timed_shots (those in the first 90 minutes) and
        expected_shots.

    """
    shots = shots.assign(is_timed=shots["minute"].lt(90))
    counts = shots.groupby(["game_id", "segment"]).agg(
        shots=("is_home", "size"),
        home_shots=("is_home", "sum"),
        timed_shots=("is_timed", "sum"),
    )
    segments = segments.merge(counts, on=["game_id", "segment"], how="left")
    segments = segments.fillna({"shots": 0, "home_shots": 0, "timed_shots": 0})

    per_minute = np.bincount(shots.loc[shots["is_timed"], "minute"].astype(int), minlength=90)
    shots_until = np.append(0, per_minute.cumsum()) / segments["game_id"].nunique()
    minutes = np.arange(91)
    segments["expected_shots"] = np.interp(segments["end"], minutes, shots_until)
    segments["expected_shots"] -= np.interp(segments["start"], minutes, shots_until)
    return segments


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
            ("Shots per minute", "Expected", cell_segments["expected_shots"].sum() / minutes, np.nan),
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


def all_histograms(segments: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """Compute every cell's histogram of each quantity.

    The shots per minute and the home share have one value per segment, and the xG has one per shot. A segment without
    a minute among the first 90 has no shots per minute, and one without shots has no home share. The last range of the
    shots per minute holds everything from 1 and up. The home share has 11 ranges, so that one half is in the middle
    of a range.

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
