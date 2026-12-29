"""What chapter 5's tests share: the first belief about the simulated teams, estimates from beliefs, and saving them."""

from pathlib import Path

import numpy as np
import pandas as pd


def even_belief(s: dict[str, int]) -> np.ndarray:
    """Section 5.8: spread a team's starting belief evenly over the skill the simulated teams can have.

    Parameters
    ----------
    s : dict
        The model parameters. The season simulator's teams are centred between red_min and red_max, and move up to 4/15
        of that range away from their centre.

    Returns
    -------
    np.ndarray
        The probability of each m_s.

    """
    reach = 4 * (s["red_max"] - s["red_min"]) / 15
    skill = np.arange(s["skill_pool_size"] + 1)
    possible = (skill >= s["red_min"] - reach) & (skill <= s["red_max"] + reach)
    return possible / possible.sum()


def summarise(beliefs: np.ndarray) -> np.ndarray:
    """Find the middle of each belief and its 80% interval.

    Parameters
    ----------
    beliefs : np.ndarray
        One belief per row.

    Returns
    -------
    np.ndarray
        For each row the m_s with 10%, 50% and 90% of the probability at or below it.

    """
    cumulative = beliefs.cumsum(axis=1)
    return np.stack([(cumulative < share).sum(axis=1) for share in (0.1, 0.5, 0.9)], axis=1)


def save_results(results: pd.DataFrame, name: str, chapter: int = 5) -> None:
    """Write one of a chapter's result files.

    Parameters
    ----------
    results : pd.DataFrame
        The results.
    name : str
        The file's name in the chapter's folder in results, without .csv.
    chapter : int
        The chapter.

    """
    folder = Path(f"results/chapter{chapter}")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.csv"
    results.to_csv(path, index=False, float_format="%.10g")
    print(f"Wrote {path}")
