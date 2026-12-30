"""Do shots with a higher xG come from better teams? The Premier League and the fitted model (section 8.3).

A team's strength is its average points in the other matches of the season. For every shot, the strength of the team
that shoots is compared with that of its opponent. The fitted model is measured in the same way, on seasons that it has
played itself. Writes results/chapter8/xg_evidence.csv:

    uv run python -m scripts.chapter8_xg_evidence
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from football_urn_model.data import load_seasons
from football_urn_model.simulate import load_parameters
from scripts.book import save_results
from scripts.chapter7_league import play_seasons


def main() -> None:
    """Measure the training seasons and a hundred simulated seasons, and save both."""
    matches, shots = load_seasons(range(2014, 2024))
    real = strength_by_xg(add_strength(matches, shots[~shots["is_own_goal"]]))
    leagues = range(10)
    with ProcessPoolExecutor(max_workers=10) as pool:
        simulated = strength_by_xg(pd.concat(pool.map(play_league, leagues), ignore_index=True))
    save_results(pd.concat([real.assign(source="real"), simulated.assign(source="model")]), "xg_evidence", chapter=8)


def play_league(league: int) -> pd.DataFrame:
    """Play ten seasons with the fitted parameters.

    Parameters
    ----------
    league : int
        The number of the league, which seeds the draws.

    Returns
    -------
    pd.DataFrame
        The result of `add_strength`.

    """
    matches, shots = play_seasons(load_parameters("fitted"), 10, seed=200 + league)
    return add_strength(matches, shots).assign(league=league)


def add_strength(matches: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """Find how much stronger the shooting team is than its opponent, for every shot.

    Parameters
    ----------
    matches : pd.DataFrame
        The matches: season, game_id, home_team, away_team, home_goals and away_goals.
    shots : pd.DataFrame
        The shots: game_id, is_home, xg and lead.

    Returns
    -------
    pd.DataFrame
        One row per shot: game_id, xg, and stronger, the difference in points per match in the other matches of the
        season, compared with the average shot at the same venue and in the same game state.

    """
    ahead = np.sign(matches["home_goals"] - matches["away_goals"])
    sides = [
        matches[["season", "game_id"]].assign(team=matches["home_team"], points=ahead.map({1: 3, 0: 1, -1: 0})),
        matches[["season", "game_id"]].assign(team=matches["away_team"], points=ahead.map({-1: 3, 0: 1, 1: 0})),
    ]
    teams = pd.concat(sides, keys=["home", "away"], names=["side", None]).reset_index("side")
    of_team = teams.groupby(["season", "team"])["points"]
    teams["strength"] = (of_team.transform("sum") - teams["points"]) / (of_team.transform("size") - 1)
    strength = teams.pivot_table(index="game_id", columns="side", values="strength")
    home_stronger = shots["game_id"].map(strength["home"] - strength["away"])

    sign = np.where(shots["is_home"], 1, -1)
    measured = shots[["game_id", "is_home", "xg"]].assign(stronger=sign * home_stronger, state=np.sign(shots["lead"]))
    measured["stronger"] -= measured.groupby(["is_home", "state"])["stronger"].transform("mean")
    return measured


def strength_by_xg(shots: pd.DataFrame) -> pd.DataFrame:
    """Average how much stronger the shooting team is over ranges of xG.

    Parameters
    ----------
    shots : pd.DataFrame
        The result of `add_strength`. Several leagues can be put together, with their number in the column league.

    Returns
    -------
    pd.DataFrame
        One row per range: its number of shots, their average xG, the average of stronger, and its standard error, which
        allows for the shots of the same match being alike.

    """
    edges = [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.75, 1.01]
    shots = shots.assign(range=pd.cut(shots["xg"], edges, right=False, labels=edges[:-1]))
    of_range = shots.groupby("range", observed=True)
    table = of_range.agg(shots=("xg", "size"), xg=("xg", "mean"), stronger=("stronger", "mean"))
    shots["away_from_mean"] = shots["stronger"] - of_range["stronger"].transform("mean")
    match = [name for name in ("league", "game_id") if name in shots]
    of_match = shots.groupby(["range", *match], observed=True)["away_from_mean"].sum()
    table["standard_error"] = np.sqrt((of_match**2).groupby("range", observed=True).sum()) / table["shots"]
    return table.rename_axis("low").reset_index()


if __name__ == "__main__":
    main()
