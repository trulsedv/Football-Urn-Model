"""Section 8.1: check the copies of Understat's shots before they are used.

Compares the two copies shot by shot, checks that the goals add up to the final scores, and checks that the xG means the
same in every season. The test season, 2025/26, is not opened. Writes results/chapter8/data.csv:

    uv run python -m scripts.check_data
"""

import numpy as np
import pandas as pd

from football_urn_model.data import load_seasons, read_archive, read_xgtables
from scripts.shared.book import markdown_table, save_results, write_between_markers


def main() -> None:
    """Make the checks for each season, and save them."""
    archive = read_archive()
    seasons = range(2014, 2025)
    copies = {season: archive[archive["season"].eq(season)] for season in range(2014, 2024)}
    copies[2024] = read_xgtables(2024)
    # The archive names the place and the kind of the shot differently.
    names = {"X": "x", "Y": "y", "shotType": "shot_type"}
    shots = pd.concat([copy.rename(columns=names) for copy in copies.values()])
    shots = shots[shots["result"].ne("Own Goal")]

    by_season = shots.groupby("season")
    checks = pd.DataFrame({"shots": by_season.size(), "matches_with_right_score": right_scores(seasons)})
    checks["shots_in_both"], checks["equal_shots"] = compare_copies(archive)
    checks["penalty_xg"] = shots[shots["situation"].eq("Penalty")].groupby("season")["xg"].mean()
    checks["relative_xg"], checks["relative_xg_error"] = relative_xg(shots)
    checks["mean_xg"] = by_season["xg"].mean()
    checks["xg_per_goal"] = by_season["xg"].sum() / shots[shots["result"].eq("Goal")].groupby("season").size()
    save_results(checks.reset_index(), "data", chapter=8)
    write_between_markers([data_table()], "docs/book/08-fitting-to-real-data.md", "table 8.1")


def right_scores(seasons: range) -> pd.Series:
    """Count the matches where the goals among the shots, own goals included, add up to the final score.

    Parameters
    ----------
    seasons : range
        The first year of every season.

    Returns
    -------
    pd.Series
        The number of matches by season.

    """
    matches, shots = load_seasons(seasons)
    shots["home_goals"] = shots["lead_after"] > shots["lead"]
    shots["away_goals"] = shots["lead_after"] < shots["lead"]
    goals = shots.groupby("game_id")[["home_goals", "away_goals"]].sum().loc[matches["game_id"]].to_numpy()
    is_right = (goals == matches[["home_goals", "away_goals"]].to_numpy()).all(axis=1)
    return pd.Series(is_right).groupby(matches["season"]).sum()


def compare_copies(archive: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """Compare the archive with xGTables, shot by shot, in the seasons that both have.

    Parameters
    ----------
    archive : pd.DataFrame
        The shots of the archive.

    Returns
    -------
    tuple
        The number of shots in either copy of the matches that both have, and how many of them are equal, by season.

    """
    other = pd.concat([read_xgtables(season) for season in range(2017, 2025)])
    in_both = set(archive["game_id"]) & set(other["game_id"])
    columns = ["season", "game_id", "shot_id", "minute", "is_home", "result", "xg"]
    copies = [copy.loc[copy["game_id"].isin(in_both), columns] for copy in (archive, other)]
    pairs = copies[0].merge(copies[1], on=["season", "game_id", "shot_id"], how="outer", suffixes=("", "_other"))
    is_equal = pd.Series(np.isclose(pairs["xg"], pairs["xg_other"], rtol=0, atol=1e-6))
    for column in ("minute", "is_home", "result"):
        is_equal &= pairs[column] == pairs[f"{column}_other"]
    return pairs.groupby("season").size(), is_equal.groupby(pairs["season"]).sum()


def relative_xg(shots: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """Compare each season's xG with the average xG of the same kinds of shot in all the seasons.

    Shots are of the same kind if they have the same situation and body part, and nearly the same distance and angle.

    Parameters
    ----------
    shots : pd.DataFrame
        The shots, with season, situation, shot_type, x, y and xg.

    Returns
    -------
    tuple
        The sum of the xG divided by what the average would give, by season, and its standard error.

    """
    length, width = 105, 68  # metres
    to_goal_line = length * (1 - shots["x"].astype(float))
    to_middle = width * (shots["y"].astype(float) - 0.5).abs()
    kinds = [
        shots["situation"],
        shots["shot_type"].eq("Head"),
        (np.hypot(to_goal_line, to_middle) // 2).rename("distance"),
        (np.degrees(np.arctan2(to_middle, to_goal_line)) // 15).rename("angle"),
    ]
    expected = shots.groupby(kinds)["xg"].transform("mean")
    expected_sum = expected.groupby(shots["season"]).sum()
    ratio = shots.groupby("season")["xg"].sum() / expected_sum
    leftover = shots["xg"] - expected * shots["season"].map(ratio)
    return ratio, np.sqrt((leftover**2).groupby(shots["season"]).sum()) / expected_sum


def data_table() -> str:
    """Lay out the checks of the data.

    Returns
    -------
    str
        The table as Markdown.

    """
    checks = pd.read_csv("results/chapter8/data.csv")
    rows = []
    for season in checks.to_dict("records"):
        in_both = f"{season['equal_shots']:.0f} of {season['shots_in_both']:.0f}"
        row = [
            f"{season['season']:.0f}/{season['season'] % 100 + 1:02.0f}",
            f"{season['shots']:.0f}",
            "" if np.isnan(season["shots_in_both"]) else in_both,
            f"{season['matches_with_right_score']:.0f} of 380",
            f"{season['penalty_xg']:.3f}",
            f"{season['mean_xg']:.3f}",
            f"{season['relative_xg']:.2f}",
            f"{season['xg_per_goal']:.2f}",
        ]
        rows.append(row)
    header = [
        "Season",
        "Shots",
        "Equal in both copies",
        "Goals add up",
        "xG of a penalty",
        "Average xG",
        "xG against the same shots in all seasons",
        "xG per goal",
    ]
    return markdown_table("The seasons, and the checks of their data", header, rows)


if __name__ == "__main__":
    main()
