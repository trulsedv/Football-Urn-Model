"""Split matches played by the model by game state, to compare with the Premier League.

In the model, the score does not change how the teams play. The game states still differ, since a team with many red
balls in its match urn both leads more often and has more and better shots. Only a difference from the model's values
is therefore a sign that the score matters. Writes game_state_model.csv and game_state_lead_model.csv to
results/chapter4:

    uv run python -m scripts.chapter4_game_state_model
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from football_urn_model.archive import load_archived_season
from football_urn_model.data import final_points
from football_urn_model.simulate import load_parameters, play_match, starting_red_balls
from scripts.chapter4_formulas import save_column
from scripts.chapter4_game_state import (
    add_game_state,
    describe_cells,
    effects_of_lead,
    game_state_seasons,
    split_by_game_state,
)
from scripts.chapter4_premier_league import load_matches


def main() -> None:
    """Play every Premier League match 10 times with the rough-fit parameters, and save the values of every cell."""
    matches, _ = load_matches(game_state_seasons(), load_archived_season)
    matches = add_red_balls(matches)
    with ProcessPoolExecutor() as pool:
        played = list(pool.map(play_matches, [matches] * 10, range(10)))

    matches = pd.concat([copy for copy, _ in played], ignore_index=True)
    shots = pd.concat([copy_shots for _, copy_shots in played], ignore_index=True)
    segments, shots = split_by_game_state(matches, add_game_state(matches, shots))
    save_column(describe_cells(segments, shots), "game_state_model")
    save_column(effects_of_lead(segments, shots), "game_state_lead_model")


def add_red_balls(matches: pd.DataFrame) -> pd.DataFrame:
    """Give both teams of every match red balls by their final points that season, as in the rough fit.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches of `load_matches`.

    Returns
    -------
    pd.DataFrame
        The matches, with the columns home_red and away_red.

    """
    settings = load_parameters("rough_fit")
    seasons = []
    for _, season in matches.groupby("season"):
        red_balls = starting_red_balls(final_points(season), settings)
        home_red = season["home_team"].map(red_balls)
        away_red = season["away_team"].map(red_balls)
        seasons.append(season.assign(home_red=home_red, away_red=away_red))
    return pd.concat(seasons, ignore_index=True)


def play_matches(matches: pd.DataFrame, copy: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Play every match once, with the rounds spread evenly over 90 minutes.

    A shot is placed at the end of its round, since a round has at most one shot.

    Parameters
    ----------
    matches : pd.DataFrame
        The result of `add_red_balls`.
    copy : int
        The number of this copy of the matches, which also seeds the draws.

    Returns
    -------
    tuple
        The matches with a game_id of their own, and the shots in the format of `load_matches`.

    """
    settings = load_parameters("rough_fit")
    rng = np.random.default_rng(copy)
    matches = matches.assign(game_id=[f"{copy}-{game_id}" for game_id in matches["game_id"]])
    shots = []
    for match in matches.to_dict("records"):
        round_number = 0
        for step, *drawn in play_match(match["home_red"], match["away_red"], settings, rng):
            if step == "tempo":
                round_number = drawn[0]
            if step == "goal":
                is_home, _, xg, is_goal = drawn
                shot = {
                    "game_id": match["game_id"],
                    "shot_id": len(shots),
                    "team_id": match["home_team_id"] if is_home else match["away_team_id"],
                    "minute": min(round_number * 90 // settings["rounds"], 89),
                    "xg": xg,
                    "result": "Goal" if is_goal else "Missed Shot",
                }
                shots.append(shot)
    return matches, pd.DataFrame(shots)


if __name__ == "__main__":
    main()
