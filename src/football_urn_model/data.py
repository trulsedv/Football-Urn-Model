"""Load Premier League matches and shots from copies of Understat, which is down.

The training seasons, 2014/15 to 2023/24, come from the archive worldfootballR_data, and later seasons from xGTables.
"""

import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr


def load_seasons(seasons: range) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the matches and shots of some seasons.

    Parameters
    ----------
    seasons : range
        The first year of every season.

    Returns
    -------
    tuple
        The matches in the order they were played: season, game_id, date, home_team, away_team, home_goals and
        away_goals. The shots in the order they were taken, own goals included: season, game_id, minute, is_home, xg,
        result, is_own_goal, lead (the home team's goals minus the away team's before the shot) and lead_after.

    """
    first_of_xgtables = 2024
    archive = read_archive()
    copies = [archive[archive["season"].isin(seasons) & archive["season"].lt(first_of_xgtables)]]
    copies += [read_xgtables(season) for season in seasons if season >= first_of_xgtables]
    archive = pd.concat([copy for copy in copies if len(copy)], ignore_index=True)
    match_columns = ["season", "game_id", "date", "home_team", "away_team", "home_goals", "away_goals"]
    matches = archive[match_columns].drop_duplicates()
    matches = matches.sort_values(["date", "game_id"], ignore_index=True)
    shots = archive[["season", "game_id", "shot_id", "minute", "is_home", "xg", "result"]]
    return matches, add_lead(shots)


def read_archive() -> pd.DataFrame:
    """Read the archive's shots, and download them the first time.

    Returns
    -------
    pd.DataFrame
        One row per shot or own goal, with this project's column names.

    """
    url = "https://raw.githubusercontent.com/JaseZiv/worldfootballR_data/master/data/understat_shots/epl_shot_data.rds"
    path = Path("output/epl_shot_data.rds")
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        pyreadr.download_file(url, str(path))
    archive = pyreadr.read_r(str(path))[None]

    archive = archive.rename(columns={"match_id": "game_id", "id": "shot_id", "xG": "xg"})
    whole_numbers = ["season", "game_id", "shot_id", "minute", "home_goals", "away_goals"]
    archive[whole_numbers] = archive[whole_numbers].astype(int)
    archive["result"] = archive["result"].replace("OwnGoal", "Own Goal")

    # The archive names the side h_a in some seasons and home_away in others.
    side = archive["h_a"].fillna(archive["home_away"])
    archive["is_home"] = side.eq("h")
    return archive


def read_xgtables(season: int) -> pd.DataFrame:
    """Read the shots of one season from xGTables, and download them the first time.

    Parameters
    ----------
    season : int
        The first year of the season.

    Returns
    -------
    pd.DataFrame
        One row per shot or own goal, with this project's column names.

    """
    tables = []
    for name in ("shots", "fixtures"):
        path = Path(f"output/xgtables/{season}_{name}.csv")
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(f"https://www.xgtables.io/history/epl/{season}/{name}.csv", path)
        tables.append(pd.read_csv(path))
    shots, fixtures = tables

    fixtures[["home_goals", "away_goals"]] = fixtures["score"].str.split("-", expand=True).astype(int)
    fixtures = fixtures.rename(columns={"home": "home_team", "away": "away_team"})
    fixture_columns = ["understat_id", "date", "home_team", "away_team", "home_goals", "away_goals"]
    shots = shots.merge(fixtures[fixture_columns], on="understat_id")
    shots = shots.rename(columns={"understat_id": "game_id", "understat_xg": "xg"})
    shots["result"] = shots["result"].replace("OwnGoal", "Own Goal")
    shots["is_home"] = shots["side"].eq("h")
    return shots


def add_lead(shots: pd.DataFrame) -> pd.DataFrame:
    """Put the shots in order, and find the home team's lead before and after each of them.

    An own goal counts for the other team. The shots are put in order by their id and not by their minute, since added
    time in the first half has the same minutes as the start of the second half.

    Parameters
    ----------
    shots : pd.DataFrame
        The shots, with game_id, shot_id, is_home and result.

    Returns
    -------
    pd.DataFrame
        The shots with the columns is_own_goal, lead and lead_after, and without shot_id.

    """
    shots = shots.sort_values(["game_id", "shot_id"], ignore_index=True)
    shots["is_own_goal"] = shots["result"].eq("Own Goal")
    is_goal = shots["result"].isin(["Goal", "Own Goal"])
    is_for_home = shots["is_home"] != shots["is_own_goal"]
    goal = pd.Series(np.where(is_for_home, 1, -1) * is_goal)
    shots["lead_after"] = goal.groupby(shots["game_id"]).cumsum()
    shots["lead"] = shots["lead_after"] - goal
    return shots.drop(columns="shot_id")


def final_points(matches: pd.DataFrame) -> pd.Series:
    """Compute each team's final points.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches of one season, with home_team, away_team, home_goals and away_goals.

    Returns
    -------
    pd.Series
        Final points per team.

    """
    home_goals, away_goals = matches["home_goals"], matches["away_goals"]
    home_points = 3 * (home_goals > away_goals) + (home_goals == away_goals)
    away_points = 3 * (away_goals > home_goals) + (home_goals == away_goals)
    points_per_venue = [
        home_points.groupby(matches["home_team"]).sum(),
        away_points.groupby(matches["away_team"]).sum(),
    ]
    return pd.concat(points_per_venue).groupby(level=0).sum().rename_axis("team")
