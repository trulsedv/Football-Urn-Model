"""Load Premier League matches from an archive of Understat, while Understat itself is down.

The archive is the worldfootballR_data repository. It has the ten complete seasons 2014/15 to 2023/24, and stops in
January 2025.
"""

from pathlib import Path

import pandas as pd
import pyreadr

from football_urn_model.data import final_points


def load_archive(seasons: range) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the matches and shots of some seasons, with the same columns as `load_season`.

    Parameters
    ----------
    seasons : range
        The first year of every season.

    Returns
    -------
    tuple
        The matches with d = home - away final points and points_sum = their sum, and all shots, own goals included.
        The teams' names are used as their ids.

    """
    archive = read_archive()
    archive = archive[archive["season"].isin(seasons)]
    match_columns = ["season", "game_id", "home_team", "away_team", "home_goals", "away_goals"]
    matches = archive[match_columns].drop_duplicates(ignore_index=True)
    matches["home_team_id"] = matches["home_team"]
    for _, season in matches.groupby("season"):
        points = final_points(season)
        home_points = season["home_team"].map(points)
        away_points = season["away_team"].map(points)
        matches.loc[season.index, "d"] = home_points - away_points
        matches.loc[season.index, "points_sum"] = home_points + away_points
    shots = archive[["season", "game_id", "shot_id", "team_id", "minute", "xg", "result"]]
    return matches, shots


def read_archive() -> pd.DataFrame:
    """Read the archive's shots, and download them the first time.

    Returns
    -------
    pd.DataFrame
        One row per shot or own goal, with the archive's names replaced by those of `load_season`.

    """
    url = "https://raw.githubusercontent.com/JaseZiv/worldfootballR_data/master/data/understat_shots/epl_shot_data.rds"
    path = Path("output/epl_shot_data.rds")
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        pyreadr.download_file(url, str(path))
    archive = pyreadr.read_r(str(path))[None]

    names = {"match_id": "game_id", "id": "shot_id", "xG": "xg"}
    archive = archive.rename(columns=names)
    whole_numbers = ["season", "game_id", "shot_id", "minute", "home_goals", "away_goals"]
    archive[whole_numbers] = archive[whole_numbers].astype(int)
    archive["result"] = archive["result"].replace("OwnGoal", "Own Goal")

    # The archive names the side h_a in some seasons and home_away in others.
    side = archive["h_a"].fillna(archive["home_away"])
    archive["team_id"] = archive["home_team"].where(side == "h", archive["away_team"])
    return archive
